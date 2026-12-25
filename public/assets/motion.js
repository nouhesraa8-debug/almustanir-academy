/* حركة غنية — الرئيسية والمتون. تحترم تقليل الحركة والأجهزة الضعيفة. */
(function(){
  var d=document.documentElement;
  var reduce=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var small=window.matchMedia('(max-width:820px)').matches;
  var coarse=window.matchMedia('(hover:none),(pointer:coarse)').matches;
  if(reduce || !window.gsap){ return; }
  window.__rich=1;
  d.classList.add('rich');
  var g=window.gsap;
  if(window.ScrollTrigger) g.registerPlugin(window.ScrollTrigger);

  /* سكرول ناعم على الديسكتوب */
  var lenis=null;
  if(!small && !coarse && window.Lenis){
    lenis=new window.Lenis({duration:1.05,smoothWheel:true,wheelMultiplier:.9,touchMultiplier:1.6});
    function raf(t){ lenis.raf(t); requestAnimationFrame(raf); }
    requestAnimationFrame(raf);
    if(window.ScrollTrigger){ lenis.on('scroll',window.ScrollTrigger.update); }
  }

  /* تقسيم النص إلى كلمات (لا حروف: الحروف العربية متصلة) */
  function words(el){
    if(!el || el.dataset.split) return [];
    var parts=el.textContent.trim().split(/\s+/);
    el.textContent='';
    var spans=parts.map(function(w){
      var s=document.createElement('span');
      s.className='w'; s.textContent=w;
      el.appendChild(s); el.appendChild(document.createTextNode(' '));
      return s;
    });
    el.dataset.split='1';
    return spans;
  }

  g.set('body',{opacity:1});

  /* شريط تقدم السكرول */
  var prog=document.createElement('div'); prog.id='prog'; document.body.appendChild(prog);
  function updProg(){
    var h=document.documentElement.scrollHeight-window.innerHeight;
    var p=h>0? Math.min(1,Math.max(0,window.scrollY/h)):0;
    prog.style.transform='scaleX('+p.toFixed(4)+')';
  }
  window.addEventListener('scroll',updProg,{passive:true}); updProg();


  /* الهيرو */
  var h1=document.querySelector('.hero-copy h1');
  var kick=document.querySelector('.hero .kicker');
  var lede=document.querySelector('.hero .lede');
  var acts=document.querySelector('.hero-actions');
  var em=document.querySelector('.hero-emblem');
  var ws=words(h1);
  var tl=g.timeline({defaults:{ease:'power3.out'}});
  if(kick) tl.from(kick,{y:14,opacity:0,duration:.5},0);
  if(ws.length) tl.from(ws,{y:26,opacity:0,duration:.7,stagger:.045},.1);
  if(lede) tl.from(lede,{y:18,opacity:0,duration:.7},.45);
  if(acts) tl.from(acts.children,{y:14,opacity:0,duration:.55,stagger:.08},.6);
  if(em) tl.from(em,{scale:.94,opacity:0,duration:1.1},.2);

  /* حركة مستمرة خفيفة + بارالاكس */
  var rose=document.querySelector('.hero-emblem .rosette');
  if(rose && !small){ g.to(rose,{rotate:360,duration:120,repeat:-1,ease:'none'}); }
  if(window.ScrollTrigger){
    if(em && !small){
      g.to(em,{yPercent:12,ease:'none',scrollTrigger:{trigger:'.hero',start:'top top',end:'bottom top',scrub:.6}});
    }
    if(lede){
      g.to(lede,{yPercent:-6,ease:'none',scrollTrigger:{trigger:'.hero',start:'top top',end:'bottom top',scrub:.8}});
    }
    /* ظهور الأقسام والكروت */
    /* الأقسام بتظهر بأنيميشن CSS، مفيش إخفاء بالجافاسكريبت */
    /* بارالاكس للصور بسرعات مختلفة */
    g.utils.toArray('.darkband img, .hero-art img, .vfeat img').forEach(function(img){
      g.fromTo(img,{yPercent:-4,scale:1.06},{yPercent:4,scale:1.02,ease:'none',
        scrollTrigger:{trigger:img,start:'top bottom',end:'bottom top',scrub:.7}});
    });
    /* كشف النصوص الطويلة بمسك */
    g.utils.toArray('.darkband p, .lede, .sub').forEach(function(p){
      p.classList.add('mask');
      g.to(p,{clipPath:'inset(0 0 0% 0)',duration:.9,ease:'power3.out',
        scrollTrigger:{trigger:p,start:'top 92%',once:true}});
    });
    /* تغيّر لون الخلفية بين الأقسام */
    g.utils.toArray('.darkband').forEach(function(sec){
      window.ScrollTrigger.create({trigger:sec,start:'top 55%',end:'bottom 45%',
        onEnter:function(){document.body.classList.add('bg-dark');},
        onLeaveBack:function(){document.body.classList.remove('bg-dark');},
        onLeave:function(){document.body.classList.remove('bg-dark');}});
    });
    /* قسم sticky: تبديل البانل مع النزول */
    var pinsec=document.querySelector('.pinsec');
    if(pinsec){
      var panels=[].slice.call(document.querySelectorAll('.pinpanel'));
      var setP=function(i){panels.forEach(function(p,k){p.classList.toggle('on',k===i);});};
      window.ScrollTrigger.create({trigger:pinsec,start:'top top',end:'bottom bottom',
        onUpdate:function(self){
          var i=Math.min(panels.length-1,Math.floor(self.progress*panels.length));
          setP(i);
        }});
      setP(0);
    }
    /* عنوان القسم كلمة كلمة */
    g.utils.toArray('.sect-head h2').forEach(function(h){
      var w2=words(h);
      if(!w2.length) return;
      g.from(w2,{y:20,opacity:0,duration:.6,stagger:.06,ease:'power3.out',
        scrollTrigger:{trigger:h,start:'top 90%',once:true}});
    });
    if(document.querySelector('.matn-head h1')){
      g.from('.matn-head h1',{y:22,opacity:0,duration:.7,ease:'power3.out'});
    }
  }

  /* ضوء يتبع المؤشر + مغناطيسية الأزرار (ديسكتوب فقط) */
  if(!small && !coarse){
    var light=document.createElement('div');
    light.className='cursor-light';
    document.body.appendChild(light);
    var lx=0,ly=0,tx=0,ty=0;
    window.addEventListener('mousemove',function(e){ tx=e.clientX; ty=e.clientY; },{passive:true});
    (function loop(){ lx+=(tx-lx)*.12; ly+=(ty-ly)*.12;
      light.style.transform='translate3d('+lx+'px,'+ly+'px,0)';
      requestAnimationFrame(loop); })();
    document.querySelectorAll('.btn').forEach(function(b){
      b.addEventListener('mousemove',function(e){
        var r=b.getBoundingClientRect();
        var mx=(e.clientX-r.left-r.width/2)/r.width, my=(e.clientY-r.top-r.height/2)/r.height;
        g.to(b,{x:mx*8,y:my*6,duration:.25,ease:'power2.out'});
      });
      b.addEventListener('mouseleave',function(){ g.to(b,{x:0,y:0,duration:.35,ease:'power2.out'}); });
    });
    /* ميل خفيف لكروت الأقسام */
    document.querySelectorAll('.card,.mitem').forEach(function(c){
      c.addEventListener('mousemove',function(e){
        var r=c.getBoundingClientRect();
        var rx=((e.clientY-r.top)/r.height-.5)*-3, ry=((e.clientX-r.left)/r.width-.5)*3;
        g.to(c,{rotateX:rx,rotateY:ry,transformPerspective:700,duration:.3});
      });
      c.addEventListener('mouseleave',function(){ g.to(c,{rotateX:0,rotateY:0,duration:.4}); });
    });
  }
})();

/* ================= هيرو 3D + عدّادات + كشف الكروت ================= */
(function(){
  var d=document.documentElement;
  var reduce=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var small=window.matchMedia('(max-width:820px)').matches;

  /* عدّادات الأرقام */
  if(window.gsap && window.ScrollTrigger && !reduce){
    var ar="٠١٢٣٤٥٦٧٨٩";
    document.querySelectorAll('[data-count]').forEach(function(el){
      var target=parseInt(el.getAttribute('data-count'),10)||0;
      var o={v:0};
      window.gsap.to(o,{v:target,duration:1.4,ease:'power2.out',
        scrollTrigger:{trigger:el,start:'top 92%',once:true},
        onUpdate:function(){ el.textContent=String(Math.round(o.v)).replace(/\d/g,function(c){return ar[+c];}); }});
    });
  }

  /* الشعار: ميل مع المؤشر + تكبير بسيط مع السكرول */
  var badge=document.querySelector('.logo-badge');
  var emb=document.querySelector('.hero-emblem');
  if(badge && window.gsap){
    var rm=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if(!rm && !small){
      window.addEventListener('mousemove',function(e){
        var cx=(e.clientX/window.innerWidth-.5), cy=(e.clientY/window.innerHeight-.5);
        window.gsap.to(badge,{rotateY:cx*6,rotateX:-cy*5,transformPerspective:800,duration:.6,ease:'power2.out'});
      },{passive:true});
    }
    if(!rm && window.ScrollTrigger){
      window.gsap.fromTo(emb,{scale:1},{scale:.92,ease:'none',
        scrollTrigger:{trigger:'.hhero',start:'top top',end:'bottom top',scrub:.6}});
    }
  }
})();




/* ===== ظهور الكروت والأقسام عند النزول: مرة واحدة لكل عنصر ===== */
(function(){
  var d=document.documentElement;
  var reduce=window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if(reduce || !('IntersectionObserver' in window)) return;
  var els=[].slice.call(document.querySelectorAll(
    '.cards > *, .mgrid > *, .overcards > *, .cat, .block, .sect-head, .acc, .about-fig'));
  if(!els.length) return;
  d.classList.add('rv');
  els.forEach(function(e){ e.classList.add('rv-i'); });
  var fired=false;
  var io=new IntersectionObserver(function(entries){
    fired=true;
    entries.forEach(function(en){
      if(!en.isIntersecting) return;
      var el=en.target, i=els.indexOf(el);
      el.style.transitionDelay=(Math.min(i,5)*70)+'ms';
      el.classList.add('rv-in');
      io.unobserve(el);
    });
  },{threshold:0.15, rootMargin:'0px 0px -4% 0px'});
  els.forEach(function(e){ io.observe(e); });
  // لو الـobserver ما اشتغلتش أصلًا (متصفح قديم/خطأ)، نكشف الكل بدل ما يفضل مخفي
  setTimeout(function(){ if(!fired){ els.forEach(function(e){ e.classList.add('rv-in'); }); } },1600);
})();


/* ===== ضغطة اللمس: استجابة واضحة على الموبايل (نمط مباشر) ===== */
(function(){
  var sel='.card,.mitem,.brow,.lrow,.shrow,.vcard,.btn';
  function press(el){
    el.style.transition='transform .09s ease, box-shadow .09s ease';
    el.style.transform=(el.classList.contains('btn')?'scale(.95)':'scale(.97)');
    el.style.boxShadow='0 2px 8px rgba(8,48,31,.16)';
  }
  function release(el){
    el.style.transform=''; el.style.boxShadow='';
    setTimeout(function(){ el.style.transition=''; },180);
  }
  document.addEventListener('touchstart',function(e){
    var el=e.target.closest?e.target.closest(sel):null;
    if(el) press(el);
  },{passive:true});
  document.addEventListener('touchend',function(e){
    var el=e.target.closest?e.target.closest(sel):null;
    if(el) setTimeout(function(){release(el);},110);
  },{passive:true});
  document.addEventListener('touchcancel',function(e){
    var el=e.target.closest?e.target.closest(sel):null;
    if(el) release(el);
  },{passive:true});
})();


/* ===== مؤشر متحرك بين تابي الهيرو ===== */
(function(){
  var box=document.getElementById('heroTabs');
  if(!box) return;
  var ind=box.querySelector('.tab-ind');
  var tabs=[].slice.call(box.querySelectorAll('.tab-btn'));
  if(!ind||tabs.length<2) return;
  function place(el,animate){
    var br=box.getBoundingClientRect(), r=el.getBoundingClientRect();
    var left=r.left-br.left+box.scrollLeft, w=r.width;
    if(!animate) ind.style.transition='none';
    ind.style.width=w+'px';
    ind.style.transform='translateX('+left+'px)';
    if(!animate){ void ind.offsetWidth; ind.style.transition=''; }
    ind.style.opacity='1';
    tabs.forEach(function(t){ t.classList.toggle('is-on', t===el); });
  }
  var first=tabs[0];
  requestAnimationFrame(function(){ box.classList.add('ready'); place(first,false); setTimeout(function(){ place(first,false); },60); });
  tabs.forEach(function(t){
    t.addEventListener('mouseenter',function(){ place(t,true); });
    t.addEventListener('focus',function(){ place(t,true); });
    t.addEventListener('touchstart',function(){ place(t,true); },{passive:true});
  });
  box.addEventListener('mouseleave',function(){ place(first,true); });
  window.addEventListener('resize',function(){ place(box.querySelector('.tab-btn.is-on')||first,false); });
})();
