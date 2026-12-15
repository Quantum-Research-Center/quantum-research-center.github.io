/* Small book-native simulations. Every display is derived from the state. */
(() => {
 const clean=n=>Math.abs(n)<1e-10?0:n;
 const fmt=n=>clean(n).toFixed(3);
 const percent=p=>(100*p).toFixed(2)+'%';
 // Set text containing TeX, then typeset it once MathJax has started.
 const math=(el,text)=>{if(/<[a-z][\s\S]*>/i.test(text)){el.innerHTML=text}else{el.textContent=text}const mj=window.MathJax;if(mj?.startup?.promise&&mj.typesetPromise)mj.startup.promise=mj.startup.promise.then(()=>{mj.typesetClear([el]);return mj.typesetPromise([el])}).catch(()=>{})};
 const NS='http://www.w3.org/2000/svg',DEG=Math.PI/180;
 const mathCache=new Map();
 function typesetSvg(svg){
  const mj=window.MathJax;
  if(!mj?.tex2svgPromise)return;
  const ready=mj.startup?.promise?mj.startup.promise:Promise.resolve();
  ready.then(async ()=>{
   for(const l of [...svg.querySelectorAll('text[data-tex]')]){
    const tex=l.dataset.tex;
    if(!tex||!l.parentNode)continue;
    try{
     let eq;
     if(mathCache.has(tex)){eq=mathCache.get(tex).cloneNode(true)}
     else{const r=await mj.tex2svgPromise(tex,{display:false});eq=r.querySelector('svg');if(eq)mathCache.set(tex,eq.cloneNode(true))}
     if(!eq||!l.parentNode)continue;
     const [,,width]=eq.getAttribute('viewBox').split(/\s+/).map(Number);
     const style=getComputedStyle(l),limit=Number(l.dataset.maxWidth),fontSize=parseFloat(style.fontSize||'14');
     const scale=Math.min(fontSize/1000,limit?limit/width:Infinity);
     const x=Number(l.getAttribute('x')||0),y=Number(l.getAttribute('y')||0),anchor=l.getAttribute('text-anchor');
     const offset=anchor==='middle'?width*scale/2:anchor==='end'?width*scale:0;
     const g=document.createElementNS(NS,'g'),cls=l.getAttribute('class'),st=l.getAttribute('style');
     g.setAttribute('class',cls?`${cls} diagram-math`:'diagram-math');
     if(st)g.setAttribute('style',st);
     g.style.color=style.fill||'currentColor';
     g.setAttribute('transform',`translate(${x-offset} ${y}) scale(${scale})`);
     g.setAttribute('role','img');g.setAttribute('aria-label',l.textContent||tex);g.dataset.tex=tex;
     const title=document.createElementNS(NS,'title');title.textContent=l.textContent||tex;
     g.append(title,...eq.childNodes);
     l.replaceWith(g);
    }catch(_){}
   }
  });
 }
 function svgMath(wrap,tex,attrs,fallback){
  if(!wrap)return;
  wrap.innerHTML='';
  const t=document.createElementNS(NS,'text');
  for(const k in attrs)t.setAttribute(k,attrs[k]);
  t.setAttribute('data-tex',tex);
  t.textContent=fallback||tex;
  wrap.append(t);
  const svg=wrap.closest('svg');
  if(svg)typesetSvg(svg);
 }
 function chart(lab,labels){const box=lab.querySelector('[data-bars]');labels.forEach(label=>{const row=document.createElement('div');row.className='lab-bar-row';const name=document.createElement('span');math(name,`\\(\\ket{${label}}\\)`);const track=document.createElement('div');track.className='lab-track';const fill=document.createElement('div');fill.className='lab-fill';track.append(fill);const out=document.createElement('output');row.append(name,track,out);box.append(row)});return values=>{[...box.children].forEach((row,i)=>{const a=clean(values[i]);row.querySelector('.lab-fill').style.width=percent(a*a);row.querySelector('.lab-fill').classList.toggle('negative',a<0);row.querySelector('output').textContent=percent(a*a);row.setAttribute('aria-label',`${labels[i]}: amplitude ${fmt(a)}, probability ${percent(a*a)}`)})}}
 document.querySelectorAll('[data-lab="gates"]').forEach(lab=>{let v=[1,0],history=[];const bars=chart(lab,['0','1']);function draw(){bars(v);math(lab.querySelector('[data-state]'),`State: \\(${fmt(v[0])}\\ket0 ${v[1]<0?'-':'+'} ${fmt(Math.abs(v[1]))}\\ket1\\)`);lab.querySelector('[data-status]').textContent=history.length?'Operations, in order: '+history.join(' → '):'Choose a gate to change the state.';lab.dataset.amplitudes=JSON.stringify(v)}lab.querySelectorAll('[data-gate]').forEach(b=>b.onclick=()=>{const [a,c]=v,g=b.dataset.gate;v=g==='H'?[(a+c)/Math.SQRT2,(a-c)/Math.SQRT2]:g==='X'?[c,a]:[a,-c];history.push(g);draw()});lab.querySelector('[data-reset]').onclick=()=>{v=[1,0];history=[];draw()};draw()});
 document.querySelectorAll('[data-lab="bell"]').forEach(lab=>{let step=0;const bars=chart(lab,['00','01','10','11']),next=lab.querySelector('[data-next]');function draw(){const v=step===0?[1,0,0,0]:step===1?[1/Math.SQRT2,0,1/Math.SQRT2,0]:[1/Math.SQRT2,0,0,1/Math.SQRT2];bars(v);math(lab.querySelector('[data-state]'),['State: \\(\\ket{00}\\)','State: \\((\\ket{00}+\\ket{10})/\\sqrt2\\)','State: \\((\\ket{00}+\\ket{11})/\\sqrt2\\)'][step]);math(lab.querySelector('[data-status]'),['Both qubits start in \\(\\ket{00}\\).','The first qubit is in a superposition; the second is still \\(\\ket0\\). This state is a product.','CNOT changes the \\(\\ket{10}\\) component into \\(\\ket{11}\\). This pure state is entangled; a \\(Z\\)-basis measurement gives \\(00\\) or \\(11\\) with equal probability.'][step]);next.textContent=['Apply H to the first qubit','Apply CNOT','Bell state prepared'][step];next.disabled=step===2;lab.dataset.amplitudes=JSON.stringify(v)}next.onclick=()=>{step=Math.min(2,step+1);draw()};lab.querySelector('[data-reset]').onclick=()=>{step=0;draw()};draw()});
 document.querySelectorAll('[data-lab="grover"]').forEach(lab=>{let k=0,timer=null;const n=lab.querySelector('[data-size]'),slider=lab.querySelector('[data-slider]'),play=lab.querySelector('[data-play]');function pause(){clearInterval(timer);timer=null;play.textContent='Play';play.setAttribute('aria-pressed','false')}function draw(){const theta=Math.asin(1/Math.sqrt(Number(n.value))),angle=(2*k+1)*theta,p=Math.sin(angle)**2;slider.value=k;lab.querySelector('[data-iteration]').value=k;math(lab.querySelector('[data-repetitions]'),`\\((D\\,O_f)^{${k}}\\)`);math(lab.querySelector('[data-state]'),`Probability of finding the marked item: \\(P = \\sin^2((2k+1)\\theta) = ${percent(p)}\\).`);math(lab.querySelector('[data-status]'),`Iteration \\(k = ${k}\\). The marked amplitude is \\(\\sin((2k+1)\\theta) = ${fmt(Math.sin(angle))}\\); its squared magnitude gives the success probability.`);lab.dataset.probability=p;lab.querySelector('[data-next]').disabled=k===30;if(k===30)pause()}lab.querySelector('[data-next]').onclick=()=>{pause();k=Math.min(30,k+1);draw()};play.onclick=()=>{if(timer){pause();return}if(k===30)k=0;play.textContent='Pause';play.setAttribute('aria-pressed','true');timer=setInterval(()=>{k=Math.min(30,k+1);draw()},matchMedia('(prefers-reduced-motion: reduce)').matches?1800:900)};slider.oninput=()=>{pause();k=Number(slider.value);draw()};n.onchange=lab.querySelector('[data-reset]').onclick=()=>{pause();k=0;draw()};lab.closest('.book-section')?.addEventListener('slideleave',pause);document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()});draw()});
 document.querySelectorAll('[data-lab="phase"]').forEach(lab=>{
  let stage=0,timer=null;
  const select=lab.querySelector('[data-function]'),next=lab.querySelector('[data-next]'),play=lab.querySelector('[data-play]');
  const pulseX=[75,205,365,495,605];
  function pause(){clearInterval(timer);timer=null;if(play){play.textContent='Play';play.setAttribute('aria-pressed','false')}}
  function draw(){
    const f=select.value.split(',').map(Number),signs=stage<2?[1,1]:f.map(v=>v?-1:1),out=[(signs[0]+signs[1])/2,(signs[0]-signs[1])/2],balanced=f[0]!==f[1];
    signs.forEach((s,i)=>{
      const p=lab.querySelector(`[data-path="${i}"]`),sg=lab.querySelector(`[data-sign="${i}"]`);
      if(p)p.classList.toggle('negative',s<0);
      svgMath(sg,`${s<0?'-':'+'}1/\\sqrt{2}`,{x:i===0?302:615,y:182},(s<0?'−':'+')+'1/√2');
    });
    lab.querySelectorAll('[data-gate-stage]').forEach(g=>g.classList.toggle('active',Number(g.dataset.gateStage)===stage));
    const pt=lab.querySelector('[data-pulse-top]'),pb=lab.querySelector('[data-pulse-bot]'),arc=lab.querySelector('[data-kickback-arc]'),outBadge=lab.querySelector('[data-outcome]');
    if(pt){pt.setAttribute('cx',pulseX[stage]);pt.classList.toggle('neg',stage>=2&&balanced)}
    if(pb){pb.setAttribute('cx',stage<=2?pulseX[stage]:365);pb.style.opacity=stage<=2?'1':'0.45'}
    if(arc)arc.classList.toggle('active',stage===2&&(f[0]===1||f[1]===1));
    svgMath(outBadge,stage===4?(balanced?'1\\text{ (balanced)}':'0\\text{ (constant)}'):'\\text{—}',{x:660,y:60,'text-anchor':'start','font-weight':'600'},stage===4?(balanced?'1 (balanced)':'0 (constant)'):'—');
    const stateTexts=[
      'Initial state: \\(\\ket{0}\\ket{1}\\).',
      'After \\(H\\otimes H\\): \\(\\ket{+}\\ket{-}\\). Both input branches carry \\(+1/\\sqrt2\\).',
      `After \\(U_f\\): \\((${signs[0]<0?'-':'+'}\\ket0 ${signs[1]<0?'-':'+'}\\ket1)/\\sqrt2\\otimes\\ket{-}\\). Target stays unentangled.`,
      `After final \\(H\\): input becomes \\(${f[0]?'-':''}\\ket{${balanced?1:0}}\\).`,
      `Measured bit: \\(${balanced?1:0}\\) (${balanced?'balanced':'constant'}). Probabilities: \\(p(0)=${percent(out[0]**2)}\\), \\(p(1)=${percent(out[1]**2)}\\).`
    ];
    const statusTexts=[
      'Choose a function \\(f\\), then step through or play the circuit.',
      'Preparation: \\(H\\otimes H\\) opens both input paths and places the target in \\(\\ket{-}\\).',
      'Query \\(U_f\\): phase kickback attaches \\((-1)^{f(x)}\\) to each input branch without entangling the target.',
      'Interference: the final \\(H\\) recombines the two branches onto \\(\\ket{0}\\) (equal signs) or \\(\\ket{1}\\) (opposite signs).',
      'Readout complete in 1 quantum query (classical determinism requires 2).'
    ];
    math(lab.querySelector('[data-state]'),stateTexts[stage]);
    math(lab.querySelector('[data-status]'),statusTexts[stage]);
    math(next,['Prepare \\(H\\otimes H\\)','Query \\(U_f\\)','Apply final \\(H\\)','Measure \\(M\\)','Done'][stage]);
    next.disabled=stage===4;
    lab.dataset.result=stage>=3?String(out[1]**2):'';
    if(stage===4)pause();
  }
  next.onclick=()=>{pause();stage=Math.min(4,stage+1);draw()};
  if(play)play.onclick=()=>{if(timer){pause();return}if(stage===4)stage=0;play.textContent='Pause';play.setAttribute('aria-pressed','true');draw();timer=setInterval(()=>{stage=Math.min(4,stage+1);draw()},matchMedia('(prefers-reduced-motion: reduce)').matches?1800:950)};
  select.onchange=lab.querySelector('[data-reset]').onclick=()=>{pause();stage=0;draw()};
  lab.closest('.book-section')?.addEventListener('slideleave',pause);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()});
  draw();
});
 document.querySelectorAll('[data-lab="kickback"]').forEach(lab=>{
  let stage=0,timer=null;
  const inp=lab.querySelector('[data-input]'),fn=lab.querySelector('[data-function]'),next=lab.querySelector('[data-next]'),play=lab.querySelector('[data-play]');
  const pulseX=[90,270,450];
  function pause(){clearInterval(timer);timer=null;if(play){play.textContent='Play';play.setAttribute('aria-pressed','false')}}
  function draw(){
    const x=inp.value,f=fn.value.split(',').map(Number),kicked=(x==='0'&&f[0]===1)||(x==='1'&&f[1]===1)||(x==='+'&&(f[0]===1||f[1]===1));
    lab.querySelectorAll('[data-gate-stage]').forEach(g=>g.classList.toggle('active',Number(g.dataset.gateStage)===stage));
    const pt=lab.querySelector('[data-pulse-top]'),pb=lab.querySelector('[data-pulse-bot]'),arc=lab.querySelector('[data-kickback-arc]'),inLbl=lab.querySelector('[data-in-lbl]'),outLbl=lab.querySelector('[data-out-lbl]');
    if(pt){pt.setAttribute('cx',pulseX[stage]);pt.classList.toggle('neg',stage>=1&&kicked)}
    if(pb)pb.setAttribute('cx',pulseX[stage]);
    if(arc)arc.classList.toggle('active',stage===1&&kicked);
    const texIn=x==='+'?'\\ket{+}':`\\ket{${x}}`;
    let texOut=texIn;
    if(x==='0')texOut=(f[0]?'-':'')+'\\ket{0}';
    else if(x==='1')texOut=(f[1]?'-':'')+'\\ket{1}';
    else texOut=`\\frac{${f[0]?'-':''}\\ket{0}${f[1]?'-':'+'}\\ket{1}}{\\sqrt2}`;
    let outTxt=x==='+'?'|+⟩':`|${x}⟩`;
    if(stage>=1){
      if(x==='0')outTxt=(f[0]?'-':'')+'|0⟩';
      else if(x==='1')outTxt=(f[1]?'-':'')+'|1⟩';
      else outTxt=`(${f[0]?'-':'+'}|0⟩ ${f[1]?'-':'+'}|1⟩)/√2`;
    }
    svgMath(inLbl,texIn,{x:63,y:60,'text-anchor':'end'},x==='+'?'|+⟩':`|${x}⟩`);
    svgMath(outLbl,stage>=1?texOut:'\\cdots',{x:475,y:60,'text-anchor':'start','data-max-width':'115'},stage>=1?outTxt:'…');
    math(lab.querySelector('[data-state]'),stage===0?`Input state: \\(${texIn}\\otimes\\ket{-}\\).`:`After \\(U_f\\): \\(${texOut}\\otimes\\ket{-}\\).`);
    math(lab.querySelector('[data-status]'),[
      'Target starts in the \\(X\\)-eigenstate \\(\\ket{-}\\). Step or play to query \\(U_f\\).',
      kicked?'Inside \\(U_f\\): because \\(X\\ket{-}=-\\ket{-}\\), the bit flip kicks a \\(-1\\) eigenvalue onto the input wire.':'Inside \\(U_f\\): \\(f(x)=0\\) leaves \\(\\ket{-}\\) untouched, so the phase factor is \\(+1\\).',
      'After \\(U_f\\): the target exits unchanged in \\(\\ket{-}\\) with zero entanglement.'
    ][stage]);
    math(next,['Apply \\(U_f\\)','Complete','Done'][stage]);
    next.disabled=stage===2;
    if(stage===2)pause();
  }
  next.onclick=()=>{pause();stage=Math.min(2,stage+1);draw()};
  if(play)play.onclick=()=>{if(timer){pause();return}if(stage===2)stage=0;play.textContent='Pause';play.setAttribute('aria-pressed','true');draw();timer=setInterval(()=>{stage=Math.min(2,stage+1);draw()},matchMedia('(prefers-reduced-motion: reduce)').matches?1800:950)};
  inp.onchange=fn.onchange=lab.querySelector('[data-reset]').onclick=()=>{pause();stage=0;draw()};
  lab.closest('.book-section')?.addEventListener('slideleave',pause);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()});
  draw();
});
 document.querySelectorAll('[data-lab="reflection"]').forEach(lab=>{
  const preset=lab.querySelector('[data-preset]'),slider=lab.querySelector('[data-angle]'),angOut=lab.querySelector('[data-angle-val]'),next=lab.querySelector('[data-next]'),play=lab.querySelector('[data-play]'),reset=lab.querySelector('[data-reset]');
  const proj=lab.querySelector('[data-proj]'),perp=lab.querySelector('[data-perp]'),ghostVec=lab.querySelector('[data-ghost-vec]'),liveVec=lab.querySelector('[data-live-vec]'),liveTip=lab.querySelector('[data-live-tip]'),arc=lab.querySelector('[data-arc]');
  const lblCurr=lab.querySelector('[data-lbl-curr]'),lblTheta=lab.querySelector('[data-lbl-theta]'),meanLine=lab.querySelector('[data-mean-line]'),lblMean=lab.querySelector('[data-lbl-mean]');
  const mirH=lab.querySelector('[data-mirror-h]'),mirR0=lab.querySelector('[data-mirror-r0]'),mirD=lab.querySelector('[data-mirror-d]');
  const ox=110,oy=140,R=95,baseY=155,scaleY=88;
  let stage=0,pos=0,timer=null,stopAnim=null;
  const h2=a=>[(a[0]+a[1]+a[2]+a[3])/2,(a[0]-a[1]+a[2]-a[3])/2,(a[0]+a[1]-a[2]-a[3])/2,(a[0]-a[1]-a[2]+a[3])/2];
  const r0=a=>[a[0],-a[1],-a[2],-a[3]];
  function initAmps(deg){
   if(preset.value==='marked')return [0.5,-0.5,0.5,0.5];
   const rad=deg*DEG,c=Math.cos(rad),s=Math.sin(rad);
   const a0=0.5*c+(Math.sqrt(3)/2)*s,other=0.5*c-(1/(2*Math.sqrt(3)))*s;
   return [a0,other,other,other];
  }
  function stageAmps(deg,p){
   const s0=initAmps(deg),s1=h2(s0),s2=r0(s1),s3=h2(s2),seq=[s0,s1,s2,s3];
   const idx=Math.min(2,Math.floor(p)),fracP=p-idx;
   return seq[idx].map((v,i)=>v+fracP*(seq[idx+1][i]-v));
  }
  function planeCoords(deg,p){
   const angles=[deg,60-deg,60+deg,-deg];
   const idx=Math.min(2,Math.floor(p)),fracP=p-idx;
   const curDeg=angles[idx]+fracP*(angles[idx+1]-angles[idx]);
   return {curDeg,rad:curDeg*DEG};
  }
  function pause(){clearInterval(timer);timer=null;if(play){play.textContent='Play';play.setAttribute('aria-pressed','false')}}
  function draw(p=pos){
   const deg=preset.value==='00'?60:preset.value==='marked'?60:Number(slider.value);
   if(preset.value!=='custom')slider.value=deg;
   angOut.textContent=`${deg}°`;
   const curStage=Math.round(p);
   lab.querySelectorAll('[data-stage-pill]').forEach(el=>el.classList.toggle('active',Number(el.dataset.stagePill)===curStage));
   const rad0=deg*DEG,{curDeg,rad:curRad}=planeCoords(deg,p);
   const gx=ox+R*Math.cos(rad0),gy=oy-R*Math.sin(rad0);
   const cx=ox+R*Math.cos(curRad),cy=oy-R*Math.sin(curRad);
   ghostVec.setAttribute('x2',gx);ghostVec.setAttribute('y2',gy);
   liveVec.setAttribute('x2',cx);liveVec.setAttribute('y2',cy);
   liveTip.setAttribute('cx',cx);liveTip.setAttribute('cy',cy);
   proj.setAttribute('x2',cx);
   perp.setAttribute('x1',cx);perp.setAttribute('x2',cx);perp.setAttribute('y2',cy);
   if(mirH){mirH.setAttribute('stroke',(curStage===1||curStage===3)?'#246593':'#c4d1dc');mirH.setAttribute('stroke-width',(curStage===1||curStage===3)?'2.6':'1.2')}
   if(mirR0){mirR0.setAttribute('stroke',curStage===2?'#b27142':'#c4d1dc');mirR0.setAttribute('stroke-width',curStage===2?'2.6':'1.2')}
   if(mirD){mirD.setAttribute('stroke',curStage===3?'#246593':'#377e80');mirD.setAttribute('stroke-width',curStage===3?'3':'2')}
   const ar=34,ax1=ox+ar,ay1=oy,ax2=ox+ar*Math.cos(curRad),ay2=oy-ar*Math.sin(curRad),sweep=curRad>=0?0:1;
   arc.setAttribute('d',Math.abs(curRad)<0.03?'':`M${ax1} ${ay1} A${ar} ${ar} 0 0 ${sweep} ${ax2} ${ay2}`);
   const vecTex=curStage===0?'\\ket{\\psi}':curStage===1?'H^{\\otimes 2}\\ket{\\psi}':curStage===2?'R_0 H^{\\otimes 2}\\ket{\\psi}':'D\\ket{\\psi}';
   svgMath(lblCurr,vecTex,{x:cx+8,y:cy+(curRad>=0?-6:16),'text-anchor':'start'},'|ψ⟩');
   svgMath(lblTheta,`${Math.round(curDeg)}^\\circ`,{x:ox+42,y:oy+(curRad>=0?-10:18),'text-anchor':'start'},`${Math.round(curDeg)}°`);
   const s0=initAmps(deg),curAmps=stageAmps(deg,p),mu=(s0[0]+s0[1]+s0[2]+s0[3])/4,muY=baseY-mu*scaleY;
   meanLine.setAttribute('y1',muY);meanLine.setAttribute('y2',muY);
   const inZeroBasis=p>=0.5&&p<2.5;
   meanLine.style.opacity=inZeroBasis?'0.28':'1';
   svgMath(lblMean,inZeroBasis?'0':`\\mu=${fmt(mu)}`,{x:645,y:(inZeroBasis?baseY:muY)-8,'text-anchor':'end'},inZeroBasis?'0':`μ=${fmt(mu)}`);
   for(let i=0;i<4;i++){
    const g=lab.querySelector(`[data-bar-ghost="${i}"]`),r=lab.querySelector(`[data-bar="${i}"]`),iv=s0[i],cv=curAmps[i];
    g.setAttribute('y',iv>=0?baseY-Math.abs(iv)*scaleY:baseY);g.setAttribute('height',Math.abs(iv)*scaleY);
    r.setAttribute('y',cv>=0?baseY-Math.abs(cv)*scaleY:baseY);r.setAttribute('height',Math.abs(cv)*scaleY);
    r.setAttribute('fill',cv<0?'#b27142':'#377e80');
   }
   const aStr=curAmps.map(fmt).join(',\\;');
   math(lab.querySelector('[data-state]'),[
    `Initial: \\(${fmt(Math.cos(rad0))}\\ket{s} ${Math.sin(rad0)<0?'-':'+'} ${fmt(Math.abs(Math.sin(rad0)))}\\ket{s_\\perp}\\), amplitudes \\((${aStr})\\), mean \\(\\mu = ${fmt(mu)}\\).`,
    `After \\(H^{\\otimes 2}\\): angle \\(${deg}^\\circ\\mapsto ${60-deg}^\\circ\\); \\(\\ket{00}\\) now holds \\(\\braket{s}{\\psi}=${fmt(curAmps[0])}\\). Amplitudes: \\((${aStr})\\).`,
    `After \\(R_0\\): angle \\(${60-deg}^\\circ\\mapsto ${60+deg}^\\circ\\); \\(\\ket{00}\\) stays \\(${fmt(curAmps[0])}\\) while \\(\\ket{01},\\ket{10},\\ket{11}\\) negate. Amplitudes: \\((${aStr})\\).`,
    `After \\(H^{\\otimes 2}\\): \\(D\\ket{\\psi} = ${fmt(Math.cos(curRad))}\\ket{s} ${Math.sin(curRad)<0?'-':'+'} ${fmt(Math.abs(Math.sin(curRad)))}\\ket{s_\\perp}\\) (\\(-${deg}^\\circ\\)), amplitudes \\((${aStr})\\).`
   ][curStage]);
   math(lab.querySelector('[data-status]'),[
    'Axes \\(\\ket{s}\\) and \\(\\ket{s_\\perp}\\) stay fixed. Step or play to watch \\(H^{\\otimes 2}\\), \\(R_0\\), and \\(H^{\\otimes 2}\\) compose as three reflections.',
    'Operation 1 (\\(H^{\\otimes 2}\\)): fixes the \\(30^\\circ\\) bisector \\(\\ket{s}+\\ket{00}\\) and flips \\(\\ket{00}-\\ket{s}\\), reflecting \\(\\theta\\mapsto 60^\\circ-\\theta\\) (swapping \\(\\ket{00}\\) and \\(\\ket{s}\\)).',
    'Operation 2 (\\(R_0\\)): reflects across the \\(60^\\circ\\) (\\(\\ket{00}\\)) direction (\\(\\alpha\\mapsto 120^\\circ-\\alpha\\)), keeping \\(\\ket{00}\\) and negating \\(\\ket{01},\\ket{10},\\ket{11}\\).',
    'Operation 1 again (\\(H^{\\otimes 2}\\)): reflects across the \\(30^\\circ\\) bisector (\\(60^\\circ+\\theta\\mapsto -\\theta\\)), landing at \\(D\\ket{\\psi}\\) and \\(a_x\\mapsto 2\\mu-a_x\\).'
   ][curStage]);
   math(next,['1. Apply \\(H^{\\otimes 2}\\)','2. Apply \\(R_0\\)','3. Apply \\(H^{\\otimes 2}\\)','Done'][curStage]);
   next.disabled=curStage===3;
   if(curStage===3)pause();
  }
  function goTo(target){
   if(stopAnim){stopAnim();stopAnim=null}
   const from=pos;
   stage=target;
   stopAnim=tween(550,u=>{pos=from+(target-from)*u;draw(pos)},()=>{pos=target;stopAnim=null;draw(pos)});
  }
  next.onclick=()=>{pause();if(stage<3)goTo(stage+1)};
  if(play)play.onclick=()=>{
   if(timer){pause();return}
   if(stage===3){stage=0;pos=0;draw(0)}
   play.textContent='Pause';play.setAttribute('aria-pressed','true');
   goTo(stage+1);
   timer=setInterval(()=>{if(stage<3)goTo(stage+1);else pause()},still()?1800:1100);
  };
  preset.onchange=slider.oninput=reset.onclick=e=>{
   pause();if(stopAnim){stopAnim();stopAnim=null}
   if(e.target===slider)preset.value='custom';
   stage=0;pos=0;draw(0);
  };
  lab.closest('.book-section')?.addEventListener('slideleave',pause);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()});
  draw(0);
 });
 document.querySelectorAll('[data-lab="gate-reflections"]').forEach(lab=>{
  const gateSel=lab.querySelector('[data-gate]'),slider=lab.querySelector('[data-angle]'),angOut=lab.querySelector('[data-angle-val]'),btn=lab.querySelector('[data-reflect]'),reset=lab.querySelector('[data-reset]');
  const mirLine=lab.querySelector('[data-mirror]'),perp=lab.querySelector('[data-perp]'),ghostVec=lab.querySelector('[data-ghost-vec]'),liveVec=lab.querySelector('[data-live-vec]'),liveTip=lab.querySelector('[data-live-tip]');
  const lblVert=lab.querySelector('[data-lbl-vert]'),lblMir=lab.querySelector('[data-lbl-mir]'),lblCurr=lab.querySelector('[data-lbl-curr]');
  const infoOp=lab.querySelector('[data-info-op]'),infoVec=lab.querySelector('[data-info-vec]'),infoRule=lab.querySelector('[data-info-rule]');
  const ox=165,oy=140,R=95;
  const gates={
   Z:{mir:0,vert:'\\ket{1}',op:'Z = 2\\ketbra{0}{0}-I',vec:'\\ket{u_+}=\\ket{0}',rule:'\\theta \\;\\longmapsto\\; -\\theta'},
   X:{mir:45,vert:'\\ket{1}',op:'X = 2\\ketbra{+}{+}-I',vec:'\\ket{u_+}=\\ket{+}=\\tfrac{\\ket{0}+\\ket{1}}{\\sqrt{2}}',rule:'\\theta \\;\\longmapsto\\; 90^\\circ - \\theta'},
   Y:{mir:45,vert:'i\\ket{1}',op:'Y = 2\\ketbra{+i}{+i}-I',vec:'\\ket{u_+}=\\ket{+i}=\\tfrac{\\ket{0}+i\\ket{1}}{\\sqrt{2}}',rule:'\\theta \\;\\longmapsto\\; 90^\\circ - \\theta'},
   H:{mir:22.5,vert:'\\ket{1}',op:'H = 2\\ketbra{u_H}{u_H}-I',vec:'\\ket{u_H}=\\cos\\tfrac{\\pi}{8}\\ket{0}+\\sin\\tfrac{\\pi}{8}\\ket{1}',rule:'\\theta \\;\\longmapsto\\; 45^\\circ - \\theta'}
  };
  let reflected=false,t=0,stopAnim=null;
  function draw(progress=t){
   const g=gateSel.value,cfg=gates[g],deg=Number(slider.value),mirRad=cfg.mir*DEG;
   angOut.textContent=`${deg}°`;
   const targetDeg=2*cfg.mir-deg,curDeg=deg+progress*(targetDeg-deg),curRad=curDeg*DEG,rad0=deg*DEG;
   const mx=102*Math.cos(mirRad),my=102*Math.sin(mirRad);
   mirLine.setAttribute('x1',ox-mx);mirLine.setAttribute('y1',oy+my);mirLine.setAttribute('x2',ox+mx);mirLine.setAttribute('y2',oy-my);
   const gx=ox+R*Math.cos(rad0),gy=oy-R*Math.sin(rad0),cx=ox+R*Math.cos(curRad),cy=oy-R*Math.sin(curRad);
   ghostVec.setAttribute('x2',gx);ghostVec.setAttribute('y2',gy);
   liveVec.setAttribute('x2',cx);liveVec.setAttribute('y2',cy);
   liveTip.setAttribute('cx',cx);liveTip.setAttribute('cy',cy);
   const px=ox+R*Math.cos(rad0-mirRad)*Math.cos(mirRad),py=oy-R*Math.cos(rad0-mirRad)*Math.sin(mirRad);
   perp.setAttribute('x1',px);perp.setAttribute('y1',py);perp.setAttribute('x2',cx);perp.setAttribute('y2',cy);
   svgMath(lblVert,cfg.vert,{x:165,y:24,'text-anchor':'middle'},'|1⟩');
   svgMath(lblMir,'\\ket{u_+}',{x:ox+mx+6,y:oy-my+4,'text-anchor':'start'},'|u+⟩');
   svgMath(lblCurr,progress>0.5?`${g}\\ket{\\psi}`:'\\ket{\\psi}',{x:cx+(cx>=ox?8:-8),y:cy+(cy<=oy?-6:16),'text-anchor':cx>=ox?'start':'end'},progress>0.5?`${g}|ψ⟩`:'|ψ⟩');
   svgMath(infoOp,cfg.op,{x:345,y:75,'text-anchor':'start'},cfg.op);
   svgMath(infoVec,cfg.vec,{x:345,y:118,'text-anchor':'start','data-max-width':'280'},cfg.vec);
   svgMath(infoRule,cfg.rule,{x:345,y:160,'text-anchor':'start'},cfg.rule);
   math(lab.querySelector('[data-state]'),progress<0.5?`Initial \\(\\ket{\\psi}\\) at \\(\\theta=${deg}^\\circ\\); \\(${g}\\) reflects across \\(\\ket{u_+}\\) at \\(${cfg.mir}^\\circ\\).`:`Reflected state \\(${g}\\ket{\\psi}\\) at \\(${targetDeg}^\\circ = 2(${cfg.mir}^\\circ)-(${deg}^\\circ)\\).`);
   math(lab.querySelector('[data-status]'),`\\(\\ket{u_+} \\propto (I+${g})\\ket{0}\\) is fixed by \\(${g}\\), while the direction perpendicular to \\(\\ket{u_+}\\) reverses sign.`);
   math(btn,reflected?`Reflect back (\\(${g}\\))`:`Apply \\(${g}\\)`);
  }
  btn.onclick=()=>{
   if(stopAnim){stopAnim();stopAnim=null}
   const from=t,to=reflected?0:1;
   reflected=!reflected;
   stopAnim=tween(550,u=>{t=from+(to-from)*u;draw(t)},()=>{t=to;stopAnim=null;draw(t)});
  };
  gateSel.onchange=slider.oninput=reset.onclick=()=>{if(stopAnim){stopAnim();stopAnim=null}reflected=false;t=0;draw(0)};
  draw(0);
 });
 document.querySelectorAll('[data-lab="cphase"]').forEach(lab=>{
  let stage=0,timer=null;
  const phiSel=lab.querySelector('[data-phi]'),inpSel=lab.querySelector('[data-input]'),next=lab.querySelector('[data-next]'),play=lab.querySelector('[data-play]'),reset=lab.querySelector('[data-reset]');
  const pulseX=[85,160,265,350,425,555];
  const phis={
   pi:{half:'S',halfNeg:'S^\\dagger',label:'\\pi',halfTex:'\\pi/2'},
   pi2:{half:'T',halfNeg:'T^\\dagger',label:'\\pi/2',halfTex:'\\pi/4'},
   pi4:{half:'R_{\\pi/8}',halfNeg:'R_{-\\pi/8}',label:'\\pi/4',halfTex:'\\pi/8'},
   '-pi2':{half:'T^\\dagger',halfNeg:'T',label:'-\\pi/2',halfTex:'-\\pi/4'}
  };
  function pause(){clearInterval(timer);timer=null;if(play){play.textContent='Play';play.setAttribute('aria-pressed','false')}}
  function draw(){
   const cfg=phis[phiSel.value],[a,b]=inpSel.value.split(',').map(Number),par=a^b;
   const w2=stage>=2&&stage<4?par:b;
   const angNum=stage===0?0:stage===1?0.5*(a+b):stage<3?0.5*(a+b):0.5*(a+b-par);
   svgMath(lab.querySelector('[data-in-a]'),`\\ket{${a}}`,{x:58,y:55,'text-anchor':'end'},`|${a}⟩`);
   svgMath(lab.querySelector('[data-in-b]'),`\\ket{${b}}`,{x:58,y:125,'text-anchor':'end'},`|${b}⟩`);
   svgMath(lab.querySelector('[data-g1a]'),cfg.half,{x:160,y:55,'text-anchor':'middle'},'R');
   svgMath(lab.querySelector('[data-g1b]'),cfg.half,{x:160,y:125,'text-anchor':'middle'},'R');
   svgMath(lab.querySelector('[data-g3]'),cfg.halfNeg,{x:350,y:125,'text-anchor':'middle'},'R†');
   lab.querySelectorAll('[data-gate-stage]').forEach(g=>g.classList.toggle('active',Number(g.dataset.gateStage)===stage));
   const pt=lab.querySelector('[data-pulse-top]'),pb=lab.querySelector('[data-pulse-bot]');
   if(pt)pt.setAttribute('cx',pulseX[stage]);
   if(pb){pb.setAttribute('cx',pulseX[stage]);pb.classList.toggle('neg',w2!==b)}
   const netOut=a&&b?(phiSel.value==='pi'?'-':`e^{i${cfg.label}}`):'';
   svgMath(lab.querySelector('[data-out-a]'),stage===5?`${netOut}\\ket{${a}}`:'\\cdots',{x:585,y:55,'text-anchor':'start'},`|${a}⟩`);
   svgMath(lab.querySelector('[data-out-b]'),stage>=4?`\\ket{${b}}`:(stage>=2?`\\ket{${par}}`:'\\cdots'),{x:585,y:125,'text-anchor':'start'},`|${w2}⟩`);
   const angStr=angNum===0?'0':angNum===1?cfg.label:angNum===0.5?cfg.halfTex:`(${angNum})(${cfg.label})`;
   math(lab.querySelector('[data-state]'),`Input: \\(\\ket{${a}}\\ket{${b}}\\), wire 2 holds \\(\\ket{${w2}}\\), accumulated phase \\(\\Theta = ${angStr}\\).`);
   math(lab.querySelector('[data-status]'),[
    'Step or play to trace the phase contributions on each wire.',
    `Stage 1: \\(${cfg.half}\\otimes ${cfg.half}\\) adds \\(\\tfrac{${cfg.label}}{2}(${a}+${b})\\).`,
    `Stage 2: first CNOT flips wire 2 to \\(a\\oplus b = ${a}\\oplus ${b} = ${par}\\).`,
    `Stage 3: \\(${cfg.halfNeg}\\) on wire 2 subtracts \\(\\tfrac{${cfg.label}}{2}(a\\oplus b) = ${par===0?'0':cfg.halfTex}\\).`,
    `Stage 4: second CNOT restores wire 2 back to \\(\\ket{${b}}\\).`,
    `Done: total phase is \\(\\Theta = (${cfg.label})(${a}\\cdot ${b}) = ${a&&b?cfg.label:'0'}\\).`
   ][stage]);
   math(next,[`1. Apply \\(${cfg.half}\\otimes ${cfg.half}\\)`,'2. Apply CNOT','3. Apply \\('+cfg.halfNeg+'\\)','4. Restore CNOT','Complete','Done'][stage]);
   next.disabled=stage===5;
   if(stage===5)pause();
  }
  next.onclick=()=>{pause();stage=Math.min(5,stage+1);draw()};
  if(play)play.onclick=()=>{if(timer){pause();return}if(stage===5)stage=0;play.textContent='Pause';play.setAttribute('aria-pressed','true');draw();timer=setInterval(()=>{stage=Math.min(5,stage+1);draw()},still()?1800:950)};
  phiSel.onchange=inpSel.onchange=reset.onclick=()=>{pause();stage=0;draw()};
  lab.closest('.book-section')?.addEventListener('slideleave',pause);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()});
  draw();
 });
 document.querySelectorAll('[data-lab="cu-decomp"]').forEach(lab=>{
  let stage=0,timer=null;
  const uSel=lab.querySelector('[data-u]'),cSel=lab.querySelector('[data-ctrl]'),tSel=lab.querySelector('[data-tgt]');
  const next=lab.querySelector('[data-next]'),play=lab.querySelector('[data-play]'),reset=lab.querySelector('[data-reset]');
  const pulseX=[85,160,270,390,510,565];
  const cfgs={
   X:{w:'H',wd:'H',ra:'I',rb:'Z',a:'0',b:'\\pi',u0:'\\ket{1}',u1:'\\ket{0}',wt0:'\\ket{+}',wt1:'\\ket{-}',rwt0:'\\ket{-}',rwt1:'\\ket{+}'},
   Y:{w:'SH',wd:'HS^\\dagger',ra:'I',rb:'Z',a:'0',b:'\\pi',u0:'i\\ket{1}',u1:'-i\\ket{0}',wt0:'\\ket{-i}',wt1:'\\ket{+i}',rwt0:'\\ket{+i}',rwt1:'\\ket{-i}'},
   iZ:{w:'I',wd:'I',ra:'S',rb:'Z',a:'\\pi/2',b:'-\\pi/2',u0:'i\\ket{0}',u1:'-i\\ket{1}',wt0:'\\ket{0}',wt1:'\\ket{1}',rwt0:'\\ket{0}',rwt1:'-\\ket{1}'},
   H:{w:'R_y(\\tfrac{\\pi}{4})',wd:'R_y(-\\tfrac{\\pi}{4})',ra:'I',rb:'Z',a:'0',b:'\\pi',u0:'\\ket{+}',u1:'\\ket{-}',wt0:'W^\\dagger\\ket{0}',wt1:'W^\\dagger\\ket{1}',rwt0:'ZW^\\dagger\\ket{0}',rwt1:'ZW^\\dagger\\ket{1}'}
  };
  function pause(){clearInterval(timer);timer=null;if(play){play.textContent='Play';play.setAttribute('aria-pressed','false')}}
  function draw(){
   const u=uSel.value,c=cSel.value,t=tSel.value,cfg=cfgs[u];
   svgMath(lab.querySelector('[data-in-c]'),c==='+'?'\\ket{+}':`\\ket{${c}}`,{x:58,y:55,'text-anchor':'end'},`|${c}⟩`);
   svgMath(lab.querySelector('[data-in-t]'),`\\ket{${t}}`,{x:58,y:125,'text-anchor':'end'},`|${t}⟩`);
   svgMath(lab.querySelector('[data-g1]'),cfg.wd,{x:160,y:125,'text-anchor':'middle','data-max-width':'62'},'W†');
   svgMath(lab.querySelector('[data-g2]'),cfg.ra,{x:270,y:55,'text-anchor':'middle'},'Rα');
   svgMath(lab.querySelector('[data-g3]'),cfg.rb,{x:390,y:125,'text-anchor':'middle'},'R');
   svgMath(lab.querySelector('[data-g4]'),cfg.w,{x:510,y:125,'text-anchor':'middle','data-max-width':'62'},'W');
   lab.querySelectorAll('[data-gate-stage]').forEach(g=>g.classList.toggle('active',Number(g.dataset.gateStage)===stage));
   const pt=lab.querySelector('[data-pulse-top]'),pb=lab.querySelector('[data-pulse-bot]');
   if(pt)pt.setAttribute('cx',pulseX[stage]);
   if(pb)pb.setAttribute('cx',pulseX[stage]);
   const wt=t==='0'?cfg.wt0:cfg.wt1,rwt=t==='0'?cfg.rwt0:cfg.rwt1,ut=t==='0'?cfg.u0:cfg.u1;
   const eia=u==='iZ'?'i':'';
   let outC='\\cdots',outT='\\cdots';
   if(stage===4){
    outC=c==='+'?'\\text{entangled}':`\\ket{${c}}`;
    outT=c==='0'?`\\ket{${t}}`:c==='1'?ut:'\\text{entangled}';
   }
   svgMath(lab.querySelector('[data-out-c]'),outC,{x:585,y:55,'text-anchor':'start','data-max-width':'85'},'…');
   svgMath(lab.querySelector('[data-out-t]'),outT,{x:585,y:125,'text-anchor':'start','data-max-width':'85'},'…');
   let stateTex='';
   if(c==='0'){
    stateTex=[
     `Input: \\(\\ket{0}\\ket{${t}}\\).`,
     `After \\(I\\otimes W^\\dagger\\): \\(\\ket{0}(${wt})\\).`,
     `After \\(R_\\alpha\\otimes I\\): \\(\\ket{0}(${wt})\\) (control is \\(0\\), so \\(R_\\alpha\\) acts trivially).`,
     `After \\(\\text{controlled-}R_{\\beta-\\alpha}\\): \\(\\ket{0}(${wt})\\) (control is \\(0\\)).`,
     `After \\(I\\otimes W\\): \\(\\ket{0}\\ket{${t}}\\) (\\(W\\) undoes \\(W^\\dagger\\)).`
    ][stage];
   }else if(c==='1'){
    stateTex=[
     `Input: \\(\\ket{1}\\ket{${t}}\\).`,
     `After \\(I\\otimes W^\\dagger\\): \\(\\ket{1}(${wt})\\).`,
     `After \\(R_\\alpha\\otimes I\\): \\(${eia}\\ket{1}(${wt})\\) (adds \\(e^{i(${cfg.a})}\\)).`,
     `After \\(\\text{controlled-}R_{\\beta-\\alpha}\\): \\(${eia}\\ket{1}(${rwt})\\).`,
     `After \\(I\\otimes W\\): \\(\\ket{1}(${ut}) = \\ket{1}${u}\\ket{${t}}\\).`
    ][stage];
   }else{
    stateTex=[
     `Input: \\(\\ket{+}\\ket{${t}} = \\tfrac{1}{\\sqrt{2}}(\\ket{0}+\\ket{1})\\ket{${t}}\\).`,
     `After \\(I\\otimes W^\\dagger\\): \\(\\tfrac{1}{\\sqrt{2}}(\\ket{0}+\\ket{1})(${wt})\\).`,
     `After \\(R_\\alpha\\otimes I\\): \\(\\tfrac{1}{\\sqrt{2}}(\\ket{0}+${eia}\\ket{1})(${wt})\\).`,
     `After \\(\\text{controlled-}R_{\\beta-\\alpha}\\): \\(\\tfrac{1}{\\sqrt{2}}\\bigl(\\ket{0}(${wt})+${eia}\\ket{1}(${rwt})\\bigr)\\).`,
     `After \\(I\\otimes W\\): \\(\\tfrac{1}{\\sqrt{2}}\\bigl(\\ket{0}\\ket{${t}}+\\ket{1}(${ut})\\bigr)\\).`
    ][stage];
   }
   math(lab.querySelector('[data-state]'),stateTex);
   math(lab.querySelector('[data-status]'),[
    'Step or play to trace \\(I\\otimes W^\\dagger\\), \\(R_\\alpha\\otimes I\\), \\(\\text{controlled-}R_{\\beta-\\alpha}\\), and \\(I\\otimes W\\).',
    `Stage 1: \\(W^\\dagger = ${cfg.wd}\\) maps the eigenstates of \\(${u}\\) into the computational basis.`,
    `Stage 2: \\(R_\\alpha = ${cfg.ra}\\) supplies the \\(e^{i(${cfg.a})}\\) phase on the \\(\\ket{1}\\) control branch.`,
    `Stage 3: \\(\\text{controlled-}R_{\\beta-\\alpha} = \\text{controlled-}${cfg.rb}\\) applies the relative phase \\(e^{i(${cfg.b}-(${cfg.a}))}\\) when control is \\(1\\).`,
    `Stage 4: \\(W = ${cfg.w}\\) rotates back from the eigenbasis, completing \\(\\text{controlled-}${u}\\).`
   ][stage]);
   math(next,['1. Apply \\(I\\otimes W^\\dagger\\)','2. Apply \\(R_\\alpha\\otimes I\\)','3. Apply \\(\\text{controlled-}R_{\\beta-\\alpha}\\)','4. Apply \\(I\\otimes W\\)','Done'][stage]);
   next.disabled=stage===4;
   if(stage===4)pause();
  }
  next.onclick=()=>{pause();stage=Math.min(4,stage+1);draw()};
  if(play)play.onclick=()=>{if(timer){pause();return}if(stage===4)stage=0;play.textContent='Pause';play.setAttribute('aria-pressed','true');draw();timer=setInterval(()=>{stage=Math.min(4,stage+1);draw()},still()?1800:950)};
  uSel.onchange=cSel.onchange=tSel.onchange=reset.onclick=()=>{pause();stage=0;draw()};
  lab.closest('.book-section')?.addEventListener('slideleave',pause);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()});
  draw();
 });
 document.querySelectorAll('[data-lab="refl-3d"]').forEach(lab=>{
  const svg=lab.querySelector('svg'),scene=lab.querySelector('[data-scene]');
  const modeSel=lab.querySelector('[data-mode]'),yawInp=lab.querySelector('[data-yaw]'),pitchInp=lab.querySelector('[data-pitch]');
  const reflBtn=lab.querySelector('[data-reflect]'),resetBtn=lab.querySelector('[data-reset]');
  const pos=name=>lab.querySelector(`[data-pos="${name}"]`);
  const cx=310,cy=172,sc=105;
  let yaw=32,pitch=24,reflT=0,reflected=false,stopAnim=null,dragging=false,lx=0,ly=0;
  function proj(x,y,z){
   const cyw=Math.cos(yaw*DEG),syw=Math.sin(yaw*DEG),cpt=Math.cos(pitch*DEG),spt=Math.sin(pitch*DEG);
   const x1=x*cyw-y*syw,y1=x*syw+y*cyw;
   const y2=y1*cpt-z*spt,z2=y1*spt+z*cpt;
   const k=4.5/(4.5-y2*0.35);
   return [cx+x1*sc*k,cy-z2*sc*k];
  }
  function seg(p1,p2,attrs={}){
   const [x1,y1]=proj(...p1),[x2,y2]=proj(...p2);
   return node(scene,'line',{x1,y1,x2,y2,...attrs});
  }
  function poly(pts,attrs={}){
   const d=pts.map(p=>proj(...p).join(',')).join(' ');
   return node(scene,'polygon',{points:d,...attrs});
  }
  function tip(p,color){
   const [x,y]=proj(...p);
   node(scene,'circle',{cx:x,cy:y,r:4.5,fill:color});
  }
  function place(name,p,dx=8,dy=-6,show=true){
   const g=pos(name);
   if(!g)return;
   g.style.display=show?'':'none';
   if(!show)return;
   const [x,y]=proj(...p);
   g.setAttribute('transform',`translate(${x+dx} ${y+dy})`);
  }
  function updateState(){
   const isPlane=modeSel.value==='plane';
   math(lab.querySelector('[data-state]'),isPlane?'2D mirror plane \\(W_+\\): \\(U = P_+ - P_-\\) keeps \\(P_+\\ket{\\psi}\\) inside \\(W_+\\) and flips \\(P_-\\ket{\\psi}\\).':'1D mirror ray \\(\\ket{u_+}\\): \\(U = 2\\ketbra{u_+}{u_+}-I\\) fixes only the ray \\(\\ket{u_+}\\) and negates everything perpendicular.');
  }
  function draw(){
   scene.replaceChildren();
   const isPlane=modeSel.value==='plane';
   svg.dataset.yaw=String(Math.round(yaw));
   svg.dataset.pitch=String(Math.round(pitch));
   // Mirror subspace W+ (plane z=0 when d=2, or ray along (0.85,0.35,0) when d=1)
   if(isPlane){
    poly([[-1.1,-1.1,0],[1.1,-1.1,0],[1.1,1.1,0],[-1.1,1.1,0]],{fill:'#e7f2f8','fill-opacity':'0.68',stroke:'#377e80','stroke-width':'1.5'});
    seg([-1.1,0,0],[1.1,0,0],{stroke:'#9bb2ab','stroke-dasharray':'3 3','stroke-width':'1'});
    seg([0,-1.1,0],[0,1.1,0],{stroke:'#9bb2ab','stroke-dasharray':'3 3','stroke-width':'1'});
   }else{
    seg([-1.15,-0.47,0],[1.15,0.47,0],{stroke:'#377e80','stroke-width':'2.8'});
   }
   seg([0,0,-1.1],[0,0,1.15],{stroke:'#8daba1','stroke-dasharray':'3 3','stroke-width':'1.3'});
   // State vector |psi> = (0.68, 0.28, 0.78) and its mirror projection P+|psi> = (0.68, 0.28, 0)
   const px=0.68,py=0.28,pz=0.78;
   const pPlus=[px,py,0],pMinus=[0,0,pz],mpMinus=[0,0,-pz],curMinus=[0,0,pz*(1-2*reflT)],psi=[px,py,pz],uPsi=[px,py,-pz],cur=[px,py,pz*(1-2*reflT)],sumV=[2*px,2*py,0];
   // Invariant plane W = span{|psi>, U|psi>}
   poly([[0,0,-1.0],[1.22,0.50,-1.0],[1.22,0.50,1.0],[0,0,1.0]],{fill:'#246593','fill-opacity':'0.10',stroke:'#246593','stroke-opacity':'0.35','stroke-dasharray':'4 3','stroke-width':'1.2'});
   // Orthogonal projection boxes for P+|psi> + P-|psi> and P+|psi> - P-|psi>
   seg(pMinus,psi,{stroke:'#b27142','stroke-dasharray':'3 3','stroke-opacity':'0.6','stroke-width':'1.2'});
   seg(curMinus,cur,{stroke:'#b27142','stroke-dasharray':'3 3','stroke-opacity':'0.6','stroke-width':'1.2'});
   // Parallelogram for (I+U)|psi>
   seg(psi,sumV,{stroke:'#9ab0b8','stroke-dasharray':'4 3','stroke-width':'1.3'});
   seg(uPsi,sumV,{stroke:'#9ab0b8','stroke-dasharray':'4 3','stroke-width':'1.3'});
   seg(psi,uPsi,{stroke:'#b27142','stroke-dasharray':'3 3','stroke-width':'1.4'});
   // Vectors
   seg([0,0,0],sumV,{stroke:'#174f59','stroke-width':'2.2','stroke-dasharray':'5 3'});
   seg([0,0,0],pPlus,{stroke:'#377e80','stroke-width':'2.8'});
   seg([0,0,0],pMinus,{stroke:'#b27142','stroke-dasharray':'4 3','stroke-width':'1.8'});
   tip(pMinus,'#b27142');
   seg([0,0,0],curMinus,{stroke:'#b27142','stroke-width':'2.6'});
   tip(curMinus,'#b27142');
   seg([0,0,0],psi,{stroke:'#7c919b','stroke-dasharray':'4 3','stroke-width':'2'});
   tip(psi,'#7c919b');
   seg([0,0,0],cur,{stroke:'#246593','stroke-width':'3'});
   tip(cur,'#246593');
   place('wplus',isPlane?[0.95,-0.95,0]:[1.05,0.43,0],6,4,true);
   place('wplane',[1.05,0.43,0.92],6,-4,true);
   place('psi',psi,8,-6,true);
   place('upsi',cur,8,14,reflT>0.15);
   place('pplus',pPlus,-12,18,true);
   place('pminus',pMinus,-8,4,true);
   place('mpminus',mpMinus,-8,6,reflT>0.5);
   place('sum',sumV,8,4,true);
  }
  const startDrag=(x,y)=>{dragging=true;lx=x;ly=y;svg.style.cursor='grabbing'};
  const moveDrag=(x,y)=>{if(!dragging)return;yaw=Math.max(-180,Math.min(180,yaw+(x-lx)*0.65));pitch=Math.max(-80,Math.min(80,pitch+(y-ly)*0.55));lx=x;ly=y;yawInp.value=Math.round(yaw);pitchInp.value=Math.round(pitch);draw()};
  const endDrag=()=>{if(!dragging)return;dragging=false;svg.style.cursor='grab'};
  svg.addEventListener('pointerdown',e=>{e.preventDefault();startDrag(e.clientX,e.clientY)});
  svg.addEventListener('mousedown',e=>{if(!dragging){e.preventDefault();startDrag(e.clientX,e.clientY)}});
  svg.addEventListener('touchstart',e=>{if(e.touches[0]){e.preventDefault();startDrag(e.touches[0].clientX,e.touches[0].clientY)}},{passive:false});
  document.addEventListener('pointermove',e=>moveDrag(e.clientX,e.clientY));
  document.addEventListener('mousemove',e=>moveDrag(e.clientX,e.clientY));
  document.addEventListener('touchmove',e=>{if(dragging&&e.touches[0]){e.preventDefault();moveDrag(e.touches[0].clientX,e.touches[0].clientY)}},{passive:false});
  document.addEventListener('pointerup',endDrag);
  document.addEventListener('pointercancel',endDrag);
  document.addEventListener('mouseup',endDrag);
  document.addEventListener('touchend',endDrag);
  yawInp.oninput=()=>{yaw=Number(yawInp.value);draw()};
  pitchInp.oninput=()=>{pitch=Number(pitchInp.value);draw()};
  modeSel.onchange=()=>{updateState();draw()};
  reflBtn.onclick=()=>{
   if(stopAnim){stopAnim();stopAnim=null}
   const from=reflT,to=reflected?0:1;
   reflected=!reflected;
   math(reflBtn,reflected?'Reflect back (\\(\\ket{\\psi}\\))':'Reflect (\\(U\\ket{\\psi}\\))');
   stopAnim=tween(600,u=>{reflT=from+(to-from)*u;draw()},()=>{reflT=to;stopAnim=null;draw()});
  };
  resetBtn.onclick=()=>{if(stopAnim){stopAnim();stopAnim=null}yaw=32;pitch=24;yawInp.value=32;pitchInp.value=24;reflT=0;reflected=false;math(reflBtn,'Reflect (\\(U\\ket{\\psi}\\))');updateState();draw()};
  typesetSvg(svg);
  updateState();
  draw();
 });
 document.querySelectorAll('[data-lab="ccu"]').forEach(lab=>{
  let stage=0,timer=null;
  const uSel=lab.querySelector('[data-u]'),abSel=lab.querySelector('[data-ab]'),next=lab.querySelector('[data-next]'),play=lab.querySelector('[data-play]'),reset=lab.querySelector('[data-reset]');
  const pulseX=[85,180,250,340,430,500,590];
  const uCfg={Z:{u:'Z',v:'S',vd:'S^\\dagger'},X:{u:'X',v:'\\sqrt{X}',vd:'\\sqrt{X}^\\dagger'},S:{u:'S',v:'T',vd:'T^\\dagger'}};
  function pause(){clearInterval(timer);timer=null;if(play){play.textContent='Play';play.setAttribute('aria-pressed','false')}}
  function draw(){
   const cfg=uCfg[uSel.value],[a,b]=abSel.value.split(',').map(Number),par=a^b;
   const w2=stage>=2&&stage<4?par:b;
   let exp=0;
   if(stage>=1&&b===1)exp+=1;
   if(stage>=3&&par===1)exp-=1;
   if(stage>=5&&a===1)exp+=1;
   const opTex=exp===0?'I':exp===1?cfg.v:exp===-1?cfg.vd:cfg.u;
   svgMath(lab.querySelector('[data-lbl-a]'),`\\ket{${a}}`,{x:58,y:50,'text-anchor':'end'},`|${a}⟩`);
   svgMath(lab.querySelector('[data-lbl-b]'),`\\ket{${b}}`,{x:58,y:110,'text-anchor':'end'},`|${b}⟩`);
   svgMath(lab.querySelector('[data-gv1]'),cfg.v,{x:180,y:170,'text-anchor':'middle'},'V');
   svgMath(lab.querySelector('[data-gv2]'),cfg.vd,{x:340,y:170,'text-anchor':'middle'},'V†');
   svgMath(lab.querySelector('[data-gv3]'),cfg.v,{x:500,y:170,'text-anchor':'middle'},'V');
   lab.querySelectorAll('[data-gate-stage]').forEach(g=>g.classList.toggle('active',Number(g.dataset.gateStage)===stage));
   [lab.querySelector('[data-p1]'),lab.querySelector('[data-p2]'),lab.querySelector('[data-p3]')].forEach(p=>{if(p)p.setAttribute('cx',pulseX[stage])});
   svgMath(lab.querySelector('[data-out-t]'),opTex==='I'?'\\ket{t}':`${opTex}\\ket{t}`,{x:620,y:170,'text-anchor':'start'},`${opTex}|t⟩`);
   math(lab.querySelector('[data-state]'),`Controls \\((a,b)=(${a},${b})\\), wire 2 holds \\(\\ket{${w2}}\\); target operation so far: \\(${opTex}\\).`);
   math(lab.querySelector('[data-status]'),[
    'Step or play to watch \\(V^{b-(a\\oplus b)+a}\\) evaluate to \\(U^{ab}\\).',
    b?`Stage 1: \\(b=1\\), so controlled-\\(${cfg.v}\\) applies \\(${cfg.v}\\).`:`Stage 1: \\(b=0\\), so controlled-\\(${cfg.v}\\) does nothing.`,
    `Stage 2: CNOT from \\(a\\) sets wire 2 to \\(a\\oplus b = ${par}\\).`,
    par?`Stage 3: wire 2 is \\(1\\), so controlled-\\(${cfg.vd}\\) applies \\(${cfg.vd}\\).`:`Stage 3: wire 2 is \\(0\\), so controlled-\\(${cfg.vd}\\) does nothing.`,
    `Stage 4: second CNOT restores wire 2 to \\(b=${b}\\).`,
    a?`Stage 5: \\(a=1\\) applies \\(${cfg.v}\\); net action is \\(${opTex} = ${cfg.u}^{${a&b}}\\).`:`Stage 5: \\(a=0\\) does nothing; net action is \\(${opTex} = ${cfg.u}^{${a&b}}\\).`
   ][stage]);
   math(next,[`1. Controlled-\\(${cfg.v}\\) from \\(b\\)`,'2. Parity CNOT',`3. Controlled-\\(${cfg.vd}\\)`,'4. Restore CNOT',`5. Controlled-\\(${cfg.v}\\) from \\(a\\)`,'Complete','Done'][stage]);
   next.disabled=stage===6;
   if(stage===6)pause();
  }
  next.onclick=()=>{pause();stage=Math.min(6,stage+1);draw()};
  if(play)play.onclick=()=>{if(timer){pause();return}if(stage===6)stage=0;play.textContent='Pause';play.setAttribute('aria-pressed','true');draw();timer=setInterval(()=>{stage=Math.min(6,stage+1);draw()},still()?1800:900)};
  uSel.onchange=abSel.onchange=reset.onclick=()=>{pause();stage=0;draw()};
  lab.closest('.book-section')?.addEventListener('slideleave',pause);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()});
  draw();
 });
 function initMathQuiz(lab,makeProblem){
  const promptEl=lab.querySelector('[data-prompt]'),optsEl=lab.querySelector('[data-options]'),statusEl=lab.querySelector('[data-status]'),rndBtn=lab.querySelector('[data-random]'),hintBtn=lab.querySelector('[data-hint]'),scoreEl=lab.querySelector('[data-score]');
  const letters=['A','B','C','D'];
  let solved=0,streak=0,cur=null;
  function updateScore(){if(scoreEl)scoreEl.textContent=`Solved: ${solved} · Streak: ${streak}`}
  function load(){
   cur=makeProblem();
   math(promptEl,cur.q);
   optsEl.innerHTML='';
   statusEl.className='quiz-feedback';
   math(statusEl,'Select an answer or request a hint.');
   if(hintBtn)hintBtn.disabled=!cur.hint;
   cur.choices.forEach((ch,idx)=>{
    const b=document.createElement('button');
    b.type='button';
    const badge=document.createElement('span');badge.className='quiz-letter';badge.textContent=letters[idx];
    const body=document.createElement('span');
    math(body,ch);
    b.append(badge,body);
    b.onclick=()=>{
     const ok=ch===cur.correct;
     optsEl.querySelectorAll('button').forEach((x,j)=>{
      x.disabled=true;
      if(cur.choices[j]===cur.correct)x.classList.add('quiz-right');
     });
     if(!ok)b.classList.add('quiz-wrong');
     if(ok){solved+=1;streak+=1}else{streak=0}
     updateScore();
     if(hintBtn)hintBtn.disabled=true;
     statusEl.className='quiz-feedback '+(ok?'ok':'err');
     math(statusEl,(ok?'<strong>Correct.</strong> ':'<strong>Not quite.</strong> ')+cur.explain);
    };
    optsEl.append(b);
   });
  }
  if(hintBtn)hintBtn.onclick=()=>{if(cur?.hint)math(statusEl,'<strong>Hint:</strong> '+cur.hint)};
  rndBtn.onclick=load;
  updateScore();
  load();
 }
 document.querySelectorAll('[data-lab="ctrl-quiz"]').forEach(lab=>{
  const pick=arr=>arr[Math.floor(Math.random()*arr.length)];
  const shuffle=arr=>{const c=[...arr];for(let i=c.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[c[i],c[j]]=[c[j],c[i]]}return c};
  initMathQuiz(lab,()=>{
   const kind=Math.floor(Math.random()*4);
   if(kind===0){
    const phis=[{t:'\\pi',h:'\\pi/2',g:'S, S, S^\\dagger'},{t:'\\pi/2',h:'\\pi/4',g:'T, T, T^\\dagger'},{t:'\\pi/4',h:'\\pi/8',g:'R_{\\pi/8}, R_{\\pi/8}, R_{-\\pi/8}'}];
    const p=pick(phis),a=pick([0,1]),b=pick([0,1]),ans=a&&b?`\\(${p.t}\\)`:'\\(0\\)';
    const wrongs=a&&b?['\\(0\\)',`\\(${p.h}\\)`,`\\(-${p.h}\\)`]:[`\\(${p.t}\\)`,`\\(${p.h}\\)`,`\\(-${p.h}\\)`];
    return {
     q:`In the controlled-\\(R_{${p.t}}\\) decomposition (\\(${p.g}\\) with two CNOTs), what total phase angle \\(\\Theta\\) accumulates on input \\(\\ket{${a}${b}}\\)?`,
     hint:'Use \\(\\Theta = \\tfrac{\\phi}{2}(a + b - (a\\oplus b))\\).',
     correct:ans,
     choices:shuffle([ans,...wrongs]),
     explain:`\\(\\Theta = \\tfrac{${p.t}}{2}(${a}+${b}-(${a}\\oplus ${b})) = (${p.t})(${a}\\cdot ${b}) = ${a&&b?p.t:'0'}\\).`
    };
   }
   if(kind===1){
    const cases=[
     {u:'X',w:'H',a:'0',b:'\\pi',bad:['Z','S','T'],exp:'\\(X = H Z H = H\\operatorname{diag}(1,e^{i\\pi})H^\\dagger\\), so \\(W=H\\), \\(\\alpha=0\\), \\(\\beta=\\pi\\).'},
     {u:'Y',w:'SH',a:'0',b:'\\pi',bad:['H','S','T'],exp:'\\(Y = (SH) Z (SH)^\\dagger\\) because \\(SH\\ket{0}=\\ket{+i}\\) and \\(SH\\ket{1}=\\ket{-i}\\).'},
     {u:'Z',w:'I',a:'0',b:'\\pi',bad:['H','X','S'],exp:'\\(Z\\) is already diagonal in the computational basis, so \\(W=I\\).'}
    ];
    const c=pick(cases);
    return {
     q:`To build controlled-\\(${c.u}\\) via \\((I\\otimes W)(\\text{controlled-}R_{\\beta-\\alpha})(R_\\alpha\\otimes I)(I\\otimes W^\\dagger)\\), which basis-change gate \\(W\\) diagonalizes \\(${c.u}\\)?`,
     hint:`Which unitary maps \\(\\ket{0},\\ket{1}\\) to the eigenstates of \\(${c.u}\\)?`,
     correct:`\\(${c.w}\\)`,
     choices:shuffle([`\\(${c.w}\\)`,...c.bad.map(x=>`\\(${x}\\)`)]),
     explain:c.exp
    };
   }
   if(kind===2){
    const gammas=[{g:'\\pi',r:'Z'},{g:'\\pi/2',r:'S'},{g:'\\pi/4',r:'T'},{g:'-\\pi/2',r:'S^\\dagger'}];
    const c=pick(gammas),others=gammas.filter(x=>x.r!==c.r).map(x=>`\\(${x.r}\\)`);
    return {
     q:`Suppose \\(U\\) is replaced by \\(e^{i${c.g}}U\\) before forming controlled-\\(U\\). Which gate must be added to the control wire to account for this global phase?`,
     hint:'When the control is \\(\\ket{1}\\), the factor \\(e^{i\\gamma}\\) acts only on that branch.',
     correct:`\\(${c.r}\\)`,
     choices:shuffle([`\\(${c.r}\\)`,...others]),
     explain:`Replacing \\(U\\) by \\(e^{i\\gamma}U\\) multiplies the \\(\\ket{1}\\) control branch by \\(e^{i\\gamma}\\), which is \\(R_{${c.g}} = ${c.r}\\) on the control wire.`
    };
   }
   const us=[{u:'Z',v:'S',vd:'S^\\dagger'},{u:'X',v:'\\sqrt{X}',vd:'\\sqrt{X}^\\dagger'},{u:'S',v:'T',vd:'T^\\dagger'}];
   const uc=pick(us),a=pick([0,1]),b=pick([0,1]);
   const fired=a===0&&b===0?'I (none fire)':a===0&&b===1?`${uc.v}\\text{ and }${uc.vd}\\text{ (cancel to }I\\text{)}`:a===1&&b===0?`${uc.vd}\\text{ and }${uc.v}\\text{ (cancel to }I\\text{)}`:`${uc.v}\\text{ and }${uc.v}\\text{ (giving }${uc.u}\\text{)}`;
   const allOpts=[
    'I (none fire)',
    `${uc.v}\\text{ and }${uc.vd}\\text{ (cancel to }I\\text{)}`,
    `${uc.vd}\\text{ and }${uc.v}\\text{ (cancel to }I\\text{)}`,
    `${uc.v}\\text{ and }${uc.v}\\text{ (giving }${uc.u}\\text{)}`
   ];
   return {
    q:`In the two-control \\(V\\)–\\(V^\\dagger\\) circuit for \\(CC${uc.u}\\) (with \\(V=${uc.v}\\)), which target gates execute when \\((a,b)=(${a},${b})\\)?`,
    hint:`Compute \\(a\\oplus b = ${a^b}\\) to see whether the middle controlled-\\(${uc.vd}\\) fires.`,
    correct:`\\(${fired}\\)`,
    choices:shuffle(allOpts.map(x=>`\\(${x}\\)`)),
    explain:`With \\((a,b)=(${a},${b})\\), \\(a\\oplus b=${a^b}\\), so \\(V^{b-(a\\oplus b)+a} = ${uc.v}^{${b}-${a^b}+${a}} = ${uc.u}^{${a&b}}\\).`
   };
  });
 });
 document.querySelectorAll('[data-lab="proj-quiz"]').forEach(lab=>{
  const pick=arr=>arr[Math.floor(Math.random()*arr.length)];
  const shuffle=arr=>{const c=[...arr];for(let i=c.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[c[i],c[j]]=[c[j],c[i]]}return c};
  initMathQuiz(lab,()=>{
   const bank=[
    {q:'For \\(U = \\ketbra{+}{+} - \\ketbra{-}{-}\\), what is \\(\\tfrac{I+U}{2}\\ket{0}\\)?',h:'Notice \\(\\tfrac{I+U}{2} = \\ketbra{+}{+}\\), or compute \\(U\\ket{0}=\\ket{1}\\) inside \\(\\tfrac{\\ket{0}+U\\ket{0}}{2}\\).',a:'\\(\\tfrac{1}{2}(\\ket{0}+\\ket{1})\\)',w:['\\(\\ket{+}\\)','\\(\\tfrac{1}{2}(\\ket{0}-\\ket{1})\\)','\\(0\\)'],e:'\\(\\tfrac{I+U}{2} = \\ketbra{+}{+}\\), so \\(\\tfrac{I+U}{2}\\ket{0} = \\braket{+}{0}\\ket{+} = \\tfrac{1}{\\sqrt{2}}\\ket{+} = \\tfrac{1}{2}(\\ket{0}+\\ket{1})\\).'},
    {q:'For \\(U = \\ketbra{0}{1} + \\ketbra{1}{0}\\), what is \\(\\tfrac{I-U}{2}\\ket{0}\\)?',h:'Apply \\(U\\ket{0} = \\ket{1}\\) inside \\(\\tfrac{\\ket{0}-U\\ket{0}}{2}\\).',a:'\\(\\tfrac{1}{2}(\\ket{0}-\\ket{1})\\)',w:['\\(\\ket{-}\\)','\\(\\tfrac{1}{2}(\\ket{0}+\\ket{1})\\)','\\(0\\)'],e:'\\((\\ketbra{0}{1}+\\ketbra{1}{0})\\ket{0}=\\ket{1}\\), so \\(\\tfrac{I-U}{2}\\ket{0} = \\tfrac{\\ket{0}-\\ket{1}}{2} = \\tfrac{1}{\\sqrt{2}}\\ket{-}\\).'},
    {q:'For \\(U = \\ketbra{+}{+} - \\ketbra{-}{-}\\), what is \\(\\tfrac{I-U}{2}\\ket{+}\\)?',h:'Since \\(\\tfrac{I-U}{2} = \\ketbra{-}{-}\\), compute \\(\\braket{-}{+}\\).',a:'\\(0\\)',w:['\\(\\ket{+}\\)','\\(\\ket{-}\\)','\\(\\tfrac{1}{2}\\ket{-}\\)'],e:'\\(\\tfrac{I-U}{2} = \\ketbra{-}{-}\\) and \\(\\braket{-}{+}=0\\), so \\(\\tfrac{I-U}{2}\\ket{+}=0\\).'},
    {q:'For \\(U = \\ketbra{0}{0} - \\ketbra{1}{1}\\), what is \\(\\tfrac{I+U}{2}\\ket{+}\\)?',h:'\\(\\tfrac{I+U}{2} = \\ketbra{0}{0}\\) projects onto \\(\\ket{0}\\).',a:'\\(\\tfrac{1}{\\sqrt{2}}\\ket{0}\\)',w:['\\(\\ket{0}\\)','\\(\\tfrac{1}{\\sqrt{2}}\\ket{1}\\)','\\(\\ket{+}\\)'],e:'\\(\\tfrac{I+U}{2} = \\ketbra{0}{0}\\), so \\(\\tfrac{I+U}{2}\\ket{+} = \\braket{0}{+}\\ket{0} = \\tfrac{1}{\\sqrt{2}}\\ket{0}\\).'},
    {q:'For \\(U = \\ketbra{0}{0} - \\ketbra{1}{1}\\), what is \\(\\tfrac{I-U}{2}\\bigl(\\tfrac{3}{5}\\ket{0}+\\tfrac{4}{5}\\ket{1}\\bigr)\\)?',h:'\\(\\tfrac{I-U}{2} = \\ketbra{1}{1}\\) keeps only the \\(\\ket{1}\\) component.',a:'\\(\\tfrac{4}{5}\\ket{1}\\)',w:['\\(\\tfrac{3}{5}\\ket{0}\\)','\\(\\ket{1}\\)','\\(-\\tfrac{4}{5}\\ket{1}\\)'],e:'\\(\\tfrac{I-U}{2} = \\ketbra{1}{1}\\) keeps only the \\(\\ket{1}\\) component: \\(\\tfrac{4}{5}\\ket{1}\\).'},
    {q:'For \\(U = \\ketbra{+}{0} + \\ketbra{-}{1}\\), what is \\(\\tfrac{I+U}{2}\\ket{0}\\)?',h:'Compute \\(U\\ket{0} = \\ket{+}\\) and substitute into \\(\\tfrac{\\ket{0}+U\\ket{0}}{2}\\).',a:'\\(\\tfrac{1}{2}(\\ket{0}+\\ket{+})\\)',w:['\\(\\ket{+}\\)','\\(\\tfrac{1}{2}(\\ket{0}-\\ket{+})\\)','\\(\\tfrac{1}{\\sqrt{2}}\\ket{+}\\)'],e:'\\(U\\ket{0}=\\ket{+}\\), so \\(\\tfrac{I+U}{2}\\ket{0} = \\tfrac{\\ket{0}+\\ket{+}}{2}\\), pointing along the \\(+1\\) eigenstate of \\(U\\).'},
    {q:'For \\(U = \\ketbra{+i}{+i} - \\ketbra{-i}{-i}\\) (where \\(\\ket{\\pm i}=\\tfrac{\\ket{0}\\pm i\\ket{1}}{\\sqrt{2}}\\)), what is \\(\\tfrac{I+U}{2}\\ket{0}\\)?',h:'\\(\\tfrac{I+U}{2} = \\ketbra{+i}{+i}\\), so compute \\(\\braket{+i}{0}\\ket{+i}\\).',a:'\\(\\tfrac{1}{2}(\\ket{0}+i\\ket{1})\\)',w:['\\(\\ket{+i}\\)','\\(\\tfrac{1}{2}(\\ket{0}-i\\ket{1})\\)','\\(\\tfrac{1}{\\sqrt{2}}\\ket{0}\\)'],e:'\\(\\tfrac{I+U}{2}\\ket{0} = \\ketbra{+i}{+i}\\ket{0} = \\tfrac{1}{\\sqrt{2}}\\ket{+i} = \\tfrac{1}{2}(\\ket{0}+i\\ket{1})\\).'},
    {q:'On two qubits, let \\(U = 2\\ketbra{s}{s} - I\\) where \\(\\ket{s} = \\tfrac{1}{2}\\sum_{x}\\ket{x}\\). What is \\(\\tfrac{I+U}{2}\\ket{00}\\)?',h:'Simplify \\(\\tfrac{I+U}{2} = \\ketbra{s}{s}\\) and compute \\(\\braket{s}{00}\\).',a:'\\(\\tfrac{1}{2}\\ket{s}\\)',w:['\\(\\ket{s}\\)','\\(\\tfrac{1}{4}\\ket{s}\\)','\\(\\tfrac{1}{2}\\ket{00}\\)'],e:'\\(\\tfrac{I+U}{2} = \\ketbra{s}{s}\\), so \\(\\tfrac{I+U}{2}\\ket{00} = \\braket{s}{00}\\ket{s} = \\tfrac{1}{2}\\ket{s}\\).'},
    {q:'On two qubits, let \\(U = 2\\ketbra{s}{s} - I\\) where \\(\\ket{s} = \\tfrac{1}{2}\\sum_{x}\\ket{x}\\). What is \\(\\tfrac{I-U}{2}\\ket{00}\\)?',h:'Simplify \\(\\tfrac{I-U}{2} = I - \\ketbra{s}{s}\\) and subtract \\(\\braket{s}{00}\\ket{s}\\) from \\(\\ket{00}\\).',a:'\\(\\ket{00}-\\tfrac{1}{2}\\ket{s}\\)',w:['\\(\\tfrac{1}{2}\\ket{s}-\\ket{00}\\)','\\(\\ket{00}-\\ket{s}\\)','\\(0\\)'],e:'\\(\\tfrac{I-U}{2} = I-\\ketbra{s}{s}\\), so \\(\\tfrac{I-U}{2}\\ket{00} = \\ket{00} - \\braket{s}{00}\\ket{s} = \\ket{00}-\\tfrac{1}{2}\\ket{s}\\).'},
    {q:'On two qubits, let \\(U = 2\\ketbra{s}{s} - I\\) where \\(\\ket{s} = \\tfrac{1}{2}\\sum_{x}\\ket{x}\\). What is \\(\\tfrac{I+U}{2}\\bigl(\\tfrac{\\ket{00}-\\ket{01}}{\\sqrt{2}}\\bigr)\\)?',h:'Since \\(\\tfrac{I+U}{2} = \\ketbra{s}{s}\\), check the inner product \\(\\braket{s}{\\psi}\\).',a:'\\(0\\)',w:['\\(\\tfrac{1}{\\sqrt{2}}\\ket{s}\\)','\\(\\tfrac{1}{2}\\ket{s}\\)','\\(\\tfrac{\\ket{00}-\\ket{01}}{2}\\)'],e:'\\(\\braket{s}{\\psi} = \\tfrac{1}{2\\sqrt{2}}(1-1) = 0\\), so the state is orthogonal to \\(\\ket{s}\\) and \\(\\tfrac{I+U}{2}\\ket{\\psi}=0\\).'},
    {q:'For the two-qubit reflection \\(U = \\ketbra{0}{0}\\otimes I - \\ketbra{1}{1}\\otimes I\\), what is \\(\\tfrac{I+U}{2}\\bigl(\\tfrac{\\ket{00}+\\ket{10}+\\ket{11}}{\\sqrt{3}}\\bigr)\\)?',h:'Simplify \\(\\tfrac{I+U}{2} = \\ketbra{0}{0}\\otimes I\\), which keeps terms whose first qubit is \\(0\\).',a:'\\(\\tfrac{1}{\\sqrt{3}}\\ket{00}\\)',w:['\\(\\ket{00}\\)','\\(\\tfrac{\\ket{10}+\\ket{11}}{\\sqrt{3}}\\)','\\(\\tfrac{\\ket{00}+\\ket{10}}{\\sqrt{3}}\\)'],e:'\\(\\tfrac{I+U}{2} = \\ketbra{0}{0}\\otimes I\\) keeps every term whose first qubit is \\(0\\), yielding \\(\\tfrac{1}{\\sqrt{3}}\\ket{00}\\).'}
   ];
   const p=pick(bank);
   return {q:p.q,hint:p.h,correct:p.a,choices:shuffle([p.a,...p.w]),explain:p.e};
  });
 });
 document.querySelectorAll('[data-lab="parity-quiz"]').forEach(lab=>{
  const pick=arr=>arr[Math.floor(Math.random()*arr.length)];
  const shuffle=arr=>{const c=[...arr];for(let i=c.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[c[i],c[j]]=[c[j],c[i]]}return c};
  initMathQuiz(lab,()=>{
   const kind=Math.floor(Math.random()*4);
   if(kind===0){
    const ca=Math.random()<0.5,cb=Math.random()<0.5;
    if(!ca&&!cb){
     return {
      q:'To implement \\(e^{i\\phi\\,ab}\\ket{a}\\ket{b}\\) with CNOTs and single-qubit phase gates, how should you rewrite \\(ab\\)?',
      hint:'Use \\(a\\oplus b = a + b - 2ab\\) and solve for \\(ab\\).',
      correct:'\\(\\tfrac{1}{2}\\bigl(a + b - (a\\oplus b)\\bigr)\\)',
      choices:shuffle(['\\(\\tfrac{1}{2}\\bigl(a + b - (a\\oplus b)\\bigr)\\)','\\(\\tfrac{1}{2}\\bigl(a + b + (a\\oplus b)\\bigr)\\)','\\(a + b - (a\\oplus b)\\)','\\(\\tfrac{1}{2}\\bigl(a - b + (a\\oplus b)\\bigr)\\)']),
      explain:'From \\(a\\oplus b = a + b - 2ab\\), solving for \\(ab\\) gives \\(\\tfrac{1}{2}(a + b - (a\\oplus b))\\).'
     };
    }
    if(ca&&!cb){
     return {
      q:'To implement a \\(0\\)-controlled phase \\(e^{i\\phi\\,(1-a)b}\\ket{a}\\ket{b}\\), how should you rewrite \\((1-a)b\\) using bits and XOR parities?',
      hint:'Expand \\((1-a)b = b - ab\\) and substitute \\(ab = \\tfrac{1}{2}(a+b-(a\\oplus b))\\).',
      correct:'\\(\\tfrac{1}{2}\\bigl(b - a + (a\\oplus b)\\bigr)\\)',
      choices:shuffle(['\\(\\tfrac{1}{2}\\bigl(b - a + (a\\oplus b)\\bigr)\\)','\\(\\tfrac{1}{2}\\bigl(a - b + (a\\oplus b)\\bigr)\\)','\\(\\tfrac{1}{2}\\bigl(b - a - (a\\oplus b)\\bigr)\\)','\\(\\tfrac{1}{2}\\bigl(a + b - (a\\oplus b)\\bigr)\\)']),
      explain:'\\((1-a)b = b - \\tfrac{1}{2}(a+b-(a\\oplus b)) = \\tfrac{1}{2}(b - a + (a\\oplus b))\\), which equals \\(1\\) only at \\((0,1)\\).'
     };
    }
    if(!ca&&cb){
     return {
      q:'To implement the phase \\(e^{i\\phi\\,a(1-b)}\\ket{a}\\ket{b}\\), how should you rewrite \\(a(1-b)\\) using bits and XOR parities?',
      hint:'Expand \\(a(1-b) = a - ab\\) and substitute \\(ab = \\tfrac{1}{2}(a+b-(a\\oplus b))\\).',
      correct:'\\(\\tfrac{1}{2}\\bigl(a - b + (a\\oplus b)\\bigr)\\)',
      choices:shuffle(['\\(\\tfrac{1}{2}\\bigl(a - b + (a\\oplus b)\\bigr)\\)','\\(\\tfrac{1}{2}\\bigl(b - a + (a\\oplus b)\\bigr)\\)','\\(\\tfrac{1}{2}\\bigl(a - b - (a\\oplus b)\\bigr)\\)','\\(\\tfrac{1}{2}\\bigl(a + b + (a\\oplus b)\\bigr)\\)']),
      explain:'\\(a(1-b) = a - \\tfrac{1}{2}(a+b-(a\\oplus b)) = \\tfrac{1}{2}(a - b + (a\\oplus b))\\), which equals \\(1\\) only at \\((1,0)\\).'
     };
    }
    return {
     q:'To implement the phase \\(e^{i\\phi\\,(1-a)(1-b)}\\ket{a}\\ket{b}\\) (marking \\(\\ket{00}\\)), how should you rewrite \\((1-a)(1-b)\\)?',
     hint:'Expand \\((1-a)(1-b) = 1 - a - b + ab\\) and substitute \\(ab = \\tfrac{1}{2}(a+b-(a\\oplus b))\\).',
     correct:'\\(1 - \\tfrac{1}{2}\\bigl(a + b + (a\\oplus b)\\bigr)\\)',
     choices:shuffle(['\\(1 - \\tfrac{1}{2}\\bigl(a + b + (a\\oplus b)\\bigr)\\)','\\(1 - \\tfrac{1}{2}\\bigl(a + b - (a\\oplus b)\\bigr)\\)','\\(1 + \\tfrac{1}{2}\\bigl(a + b - (a\\oplus b)\\bigr)\\)','\\(\\tfrac{1}{2}\\bigl(a + b + (a\\oplus b)\\bigr)\\)']),
     explain:'\\(1 - a - b + \\tfrac{1}{2}(a+b-(a\\oplus b)) = 1 - \\tfrac{1}{2}(a + b + (a\\oplus b))\\), which equals \\(1\\) at \\((0,0)\\) and \\(0\\) elsewhere.'
    };
   }
   if(kind===1){
    const sub=pick([
     {
      q:'To implement the OR-phase \\(e^{i\\phi\\,(a + b - ab)}\\ket{a}\\ket{b}\\), how should you rewrite \\(a + b - ab\\) using bits and XOR parities?',
      h:'Substitute \\(ab = \\tfrac{1}{2}(a + b - (a\\oplus b))\\) into \\(a + b - ab\\).',
      a:'\\(\\tfrac{1}{2}\\bigl(a + b + (a\\oplus b)\\bigr)\\)',
      w:['\\(\\tfrac{1}{2}\\bigl(a + b - (a\\oplus b)\\bigr)\\)','\\(a + b - (a\\oplus b)\\)','\\(1 - \\tfrac{1}{2}\\bigl(a + b + (a\\oplus b)\\bigr)\\)'],
      e:'\\(a + b - \\tfrac{1}{2}(a+b-(a\\oplus b)) = \\tfrac{1}{2}(a + b + (a\\oplus b))\\), which is \\(0\\) at \\((0,0)\\) and \\(1\\) otherwise.'
     },
     {
      q:'To implement the NAND-phase \\(e^{i\\phi\\,(1 - ab)}\\ket{a}\\ket{b}\\), how should you rewrite \\(1 - ab\\) using bits and XOR parities?',
      h:'Subtract \\(ab = \\tfrac{1}{2}(a + b - (a\\oplus b))\\) from \\(1\\).',
      a:'\\(1 - \\tfrac{1}{2}\\bigl(a + b - (a\\oplus b)\\bigr)\\)',
      w:['\\(1 - \\tfrac{1}{2}\\bigl(a + b + (a\\oplus b)\\bigr)\\)','\\(1 + \\tfrac{1}{2}\\bigl(a + b - (a\\oplus b)\\bigr)\\)','\\(\\tfrac{1}{2}\\bigl(a + b - (a\\oplus b)\\bigr)\\)'],
      e:'\\(1 - ab = 1 - \\tfrac{1}{2}(a + b - (a\\oplus b))\\); the constant \\(1\\) is a global phase \\(e^{i\\phi}\\) and the remaining terms use \\(R_{-\\phi/2}\\) and \\(R_{\\phi/2}\\).'
     },
     {
      q:'To implement the equality (XNOR) phase \\(e^{i\\phi\\,(1 - a - b + 2ab)}\\ket{a}\\ket{b}\\), how should you rewrite \\(1 - a - b + 2ab\\)?',
      h:'Recognize \\(a + b - 2ab = a\\oplus b\\).',
      a:'\\(1 - (a\\oplus b)\\)',
      w:['\\(1 + (a\\oplus b)\\)','\\(\\tfrac{1}{2}\\bigl(1 - (a\\oplus b)\\bigr)\\)','\\(1 - a - b + (a\\oplus b)\\)'],
      e:'Since \\(a\\oplus b = a + b - 2ab\\), we have \\(1 - a - b + 2ab = 1 - (a\\oplus b)\\), which is \\(1\\) when \\(a=b\\) and \\(0\\) when \\(a\\neq b\\).'
     }
    ]);
    return {q:sub.q,hint:sub.h,correct:sub.a,choices:shuffle([sub.a,...sub.w]),explain:sub.e};
   }
   if(kind===2){
    const vars=pick([['a','b','c'],['b','a','c'],['c','a','b']]);
    const [x,y,z]=vars;
    const ans=`\\(\\begin{aligned}&\\tfrac{1}{2}\\bigl(${x} + (${y}\\oplus ${z}) \\\\&\\quad - (a\\oplus b\\oplus c)\\bigr)\\end{aligned}\\)`;
    return {
     q:`To implement the three-qubit phase \\(e^{i\\phi\\,${x}(${y}\\oplus ${z})}\\ket{a}\\ket{b}\\ket{c}\\), how should you rewrite \\(${x}(${y}\\oplus ${z})\\)?`,
     hint:`Apply \\(uv = \\tfrac{1}{2}(u + v - (u\\oplus v))\\) with \\(u=${x}\\) and \\(v=${y}\\oplus ${z}\\).`,
     correct:ans,
     choices:shuffle([
      ans,
      `\\(\\begin{aligned}&\\tfrac{1}{2}\\bigl(${x} + (${y}\\oplus ${z}) \\\\&\\quad + (a\\oplus b\\oplus c)\\bigr)\\end{aligned}\\)`,
      `\\(\\begin{aligned}&\\tfrac{1}{2}\\bigl(${x} - (${y}\\oplus ${z}) \\\\&\\quad + (a\\oplus b\\oplus c)\\bigr)\\end{aligned}\\)`,
      `\\(\\begin{aligned}&${x} + (${y}\\oplus ${z}) \\\\&\\quad - (a\\oplus b\\oplus c)\\end{aligned}\\)`
     ]),
     explain:`Setting \\(u=${x}\\) and \\(v=${y}\\oplus ${z}\\) in \\(uv=\\tfrac{1}{2}(u+v-(u\\oplus v))\\) gives \\(\\tfrac{1}{2}(${x}+(${y}\\oplus ${z})-(a\\oplus b\\oplus c))\\).`
    };
   }
   const three=pick([
    {
     q:'To implement the doubly controlled phase \\(e^{i\\phi\\,abc}\\ket{a}\\ket{b}\\ket{c}\\), how should you rewrite \\(abc\\) using bits and parities?',
     h:'Evaluate on \\((1,1,1)\\) and \\((1,1,0)\\), or use \\(4abc = a+b+c-(a\\oplus b)-(a\\oplus c)-(b\\oplus c)+(a\\oplus b\\oplus c)\\).',
     a:'\\(\\begin{aligned}&\\tfrac{1}{4}\\bigl(a+b+c-(a\\oplus b) \\\\&\\quad -(a\\oplus c)-(b\\oplus c)+(a\\oplus b\\oplus c)\\bigr)\\end{aligned}\\)',
     w:[
      '\\(\\begin{aligned}&\\tfrac{1}{4}\\bigl(a+b+c-(a\\oplus b) \\\\&\\quad -(a\\oplus c)-(b\\oplus c)-(a\\oplus b\\oplus c)\\bigr)\\end{aligned}\\)',
      '\\(\\begin{aligned}&\\tfrac{1}{2}\\bigl(a+b+c-(a\\oplus b) \\\\&\\quad -(a\\oplus c)-(b\\oplus c)+(a\\oplus b\\oplus c)\\bigr)\\end{aligned}\\)',
      '\\(\\begin{aligned}&\\tfrac{1}{4}\\bigl(a+b+c+(a\\oplus b) \\\\&\\quad +(a\\oplus c)+(b\\oplus c)-(a\\oplus b\\oplus c)\\bigr)\\end{aligned}\\)'
     ],
     e:'\\(abc = \\tfrac{1}{4}(a+b+c-(a\\oplus b)-(a\\oplus c)-(b\\oplus c)+(a\\oplus b\\oplus c))\\) equals \\(1\\) at \\(111\\) and \\(0\\) on all other seven inputs.'
    },
    {
     q:'To implement the symmetric phase \\(e^{i\\phi\\,(ab+bc+ac)}\\ket{a}\\ket{b}\\ket{c}\\), how should you rewrite \\(ab+bc+ac\\)?',
     h:'Apply \\(xy = \\tfrac{1}{2}(x+y-(x\\oplus y))\\) to each pair and add them.',
     a:'\\(\\begin{aligned}&a + b + c \\\\&\\quad - \\tfrac{1}{2}\\bigl((a\\oplus b)+(a\\oplus c)+(b\\oplus c)\\bigr)\\end{aligned}\\)',
     w:[
      '\\(\\begin{aligned}&a + b + c \\\\&\\quad + \\tfrac{1}{2}\\bigl((a\\oplus b)+(a\\oplus c)+(b\\oplus c)\\bigr)\\end{aligned}\\)',
      '\\(\\begin{aligned}&\\tfrac{1}{2}\\bigl(a + b + c \\\\&\\quad - (a\\oplus b)-(a\\oplus c)-(b\\oplus c)\\bigr)\\end{aligned}\\)',
      '\\(\\begin{aligned}&2(a + b + c) \\\\&\\quad - \\tfrac{1}{2}\\bigl((a\\oplus b)+(a\\oplus c)+(b\\oplus c)\\bigr)\\end{aligned}\\)'
     ],
     e:'Adding \\(\\tfrac{1}{2}(a+b-(a\\oplus b))\\), \\(\\tfrac{1}{2}(a+c-(a\\oplus c))\\), and \\(\\tfrac{1}{2}(b+c-(b\\oplus c))\\) yields \\(a+b+c-\\tfrac{1}{2}((a\\oplus b)+(a\\oplus c)+(b\\oplus c))\\).'
    }
   ]);
   return {q:three.q,hint:three.h,correct:three.a,choices:shuffle([three.a,...three.w]),explain:three.e};
  });
 });
 document.querySelectorAll('[data-lab="eigen-quiz"]').forEach(lab=>{
  const pick=arr=>arr[Math.floor(Math.random()*arr.length)];
  const shuffle=arr=>{const c=[...arr];for(let i=c.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[c[i],c[j]]=[c[j],c[i]]}return c};
  initMathQuiz(lab,()=>{
   const bank=[
    {
     mat:'\\tfrac{1}{\\sqrt{2}}\\begin{pmatrix}1 & -i\\\\ -i & 1\\end{pmatrix}',
     l0:'e^{-i\\pi/4}',l1:'e^{i\\pi/4}',
     v0:'\\tfrac{1}{\\sqrt{2}}(\\ket{0}+\\ket{1})',v1:'\\tfrac{1}{\\sqrt{2}}(\\ket{0}-\\ket{1})',
     other:['\\tfrac{1}{\\sqrt{2}}(\\ket{0}+i\\ket{1})','\\ket{0}'],
     hint:'Write \\(U = \\cos(\\tfrac{\\pi}{4})I - i\\sin(\\tfrac{\\pi}{4})X\\), so its eigenvectors are those of \\(X\\).'
    },
    {
     mat:'\\tfrac{1}{2}\\begin{pmatrix}1 & -i\\sqrt{3}\\\\ -i\\sqrt{3} & 1\\end{pmatrix}',
     l0:'e^{-i\\pi/3}',l1:'e^{i\\pi/3}',
     v0:'\\tfrac{1}{\\sqrt{2}}(\\ket{0}+\\ket{1})',v1:'\\tfrac{1}{\\sqrt{2}}(\\ket{0}-\\ket{1})',
     other:['\\tfrac{1}{2}(\\ket{0}+\\sqrt{3}\\ket{1})','\\tfrac{1}{\\sqrt{2}}(\\ket{0}-i\\ket{1})'],
     hint:'Write \\(U = \\cos(\\tfrac{\\pi}{3})I - i\\sin(\\tfrac{\\pi}{3})X\\), so its eigenvectors are \\(\\ket{\\pm}\\).'
    },
    {
     mat:'\\tfrac{1}{\\sqrt{2}}\\begin{pmatrix}1 & -1\\\\ 1 & 1\\end{pmatrix}',
     l0:'e^{-i\\pi/4}',l1:'e^{i\\pi/4}',
     v0:'\\tfrac{1}{\\sqrt{2}}(\\ket{0}+i\\ket{1})',v1:'\\tfrac{1}{\\sqrt{2}}(\\ket{0}-i\\ket{1})',
     other:['\\tfrac{1}{\\sqrt{2}}(\\ket{0}+\\ket{1})','\\tfrac{1}{\\sqrt{2}}(\\ket{0}-\\ket{1})'],
     hint:'Write \\(U = \\cos(\\tfrac{\\pi}{4})I - i\\sin(\\tfrac{\\pi}{4})Y\\), so its eigenvectors are the \\(\\pm 1\\) eigenstates of \\(Y\\).'
    },
    {
     mat:'\\tfrac{1}{2}\\begin{pmatrix}1 & -\\sqrt{3}\\\\ \\sqrt{3} & 1\\end{pmatrix}',
     l0:'e^{-i\\pi/3}',l1:'e^{i\\pi/3}',
     v0:'\\tfrac{1}{\\sqrt{2}}(\\ket{0}+i\\ket{1})',v1:'\\tfrac{1}{\\sqrt{2}}(\\ket{0}-i\\ket{1})',
     other:['\\tfrac{\\sqrt{3}}{2}\\ket{0}+\\tfrac{1}{2}\\ket{1}','\\tfrac{1}{2}\\ket{0}-\\tfrac{\\sqrt{3}}{2}\\ket{1}'],
     hint:'Write \\(U = \\cos(\\tfrac{\\pi}{3})I - i\\sin(\\tfrac{\\pi}{3})Y\\), so its eigenvectors are \\(\\ket{\\pm i}\\).'
    },
    {
     mat:'\\begin{pmatrix}0 & e^{-i\\pi/4}\\\\ e^{i\\pi/4} & 0\\end{pmatrix}',
     l0:'+1',l1:'-1',
     v0:'\\tfrac{1}{\\sqrt{2}}(\\ket{0}+e^{i\\pi/4}\\ket{1})',v1:'\\tfrac{1}{\\sqrt{2}}(\\ket{0}-e^{i\\pi/4}\\ket{1})',
     other:['\\tfrac{1}{\\sqrt{2}}(\\ket{0}+e^{-i\\pi/4}\\ket{1})','\\tfrac{1}{\\sqrt{2}}(\\ket{0}+i\\ket{1})'],
     hint:'This is a reflection \\(\\hat{n}\\cdot\\vec{\\sigma}\\) with \\(\\hat{n}=(\\cos\\tfrac{\\pi}{4},\\sin\\tfrac{\\pi}{4},0)\\); apply \\(I\\pm U\\) to \\(\\ket{0}\\).'
    },
    {
     mat:'\\tfrac{1}{\\sqrt{2}}\\begin{pmatrix}1 & -i e^{-i\\pi/4}\\\\ -i e^{i\\pi/4} & 1\\end{pmatrix}',
     l0:'e^{-i\\pi/4}',l1:'e^{i\\pi/4}',
     v0:'\\tfrac{1}{\\sqrt{2}}(\\ket{0}+e^{i\\pi/4}\\ket{1})',v1:'\\tfrac{1}{\\sqrt{2}}(\\ket{0}-e^{i\\pi/4}\\ket{1})',
     other:['\\tfrac{1}{\\sqrt{2}}(\\ket{0}+e^{-i\\pi/4}\\ket{1})','\\tfrac{1}{\\sqrt{2}}(\\ket{0}+\\ket{1})'],
     hint:'Factor out \\(\\cos(\\tfrac{\\pi}{4})I - i\\sin(\\tfrac{\\pi}{4})(\\hat{n}\\cdot\\vec{\\sigma})\\) with \\(\\hat{n}=(\\tfrac{1}{\\sqrt{2}},\\tfrac{1}{\\sqrt{2}},0)\\).'
    },
    {
     mat:'\\tfrac{1}{2}\\begin{pmatrix}1 & \\sqrt{3}\\\\ \\sqrt{3} & -1\\end{pmatrix}',
     l0:'+1',l1:'-1',
     v0:'\\tfrac{\\sqrt{3}}{2}\\ket{0}+\\tfrac{1}{2}\\ket{1}',v1:'-\\tfrac{1}{2}\\ket{0}+\\tfrac{\\sqrt{3}}{2}\\ket{1}',
     other:['\\tfrac{1}{2}\\ket{0}+\\tfrac{\\sqrt{3}}{2}\\ket{1}','\\tfrac{1}{\\sqrt{2}}(\\ket{0}+\\ket{1})'],
     hint:'Since \\(U = \\tfrac{1}{2}Z + \\tfrac{\\sqrt{3}}{2}X\\), apply \\(I\\pm U\\) to \\(\\ket{0}\\) (or \\(\\ket{1}\\)) and normalize.'
    },
    {
     mat:'\\tfrac{1}{2}\\begin{pmatrix}-1 & \\sqrt{3}\\\\ \\sqrt{3} & 1\\end{pmatrix}',
     l0:'+1',l1:'-1',
     v0:'\\tfrac{1}{2}\\ket{0}+\\tfrac{\\sqrt{3}}{2}\\ket{1}',v1:'-\\tfrac{\\sqrt{3}}{2}\\ket{0}+\\tfrac{1}{2}\\ket{1}',
     other:['\\tfrac{\\sqrt{3}}{2}\\ket{0}+\\tfrac{1}{2}\\ket{1}','\\tfrac{1}{\\sqrt{2}}(\\ket{0}-\\ket{1})'],
     hint:'Since \\(U = -\\tfrac{1}{2}Z + \\tfrac{\\sqrt{3}}{2}X\\), apply \\(I\\pm U\\) to \\(\\ket{1}\\) (or \\(\\ket{0}\\)) and normalize.'
    },
    {
     mat:'\\tfrac{1}{\\sqrt{2}}\\begin{pmatrix}1 - \\tfrac{i}{2} & -\\tfrac{i\\sqrt{3}}{2}\\\\ -\\tfrac{i\\sqrt{3}}{2} & 1 + \\tfrac{i}{2}\\end{pmatrix}',
     l0:'e^{-i\\pi/4}',l1:'e^{i\\pi/4}',
     v0:'\\tfrac{\\sqrt{3}}{2}\\ket{0}+\\tfrac{1}{2}\\ket{1}',v1:'-\\tfrac{1}{2}\\ket{0}+\\tfrac{\\sqrt{3}}{2}\\ket{1}',
     other:['\\tfrac{1}{2}\\ket{0}+\\tfrac{\\sqrt{3}}{2}\\ket{1}','\\tfrac{1}{\\sqrt{2}}(\\ket{0}+i\\ket{1})'],
     hint:'Write \\(U = \\tfrac{1}{\\sqrt{2}}I - \\tfrac{i}{\\sqrt{2}}(\\tfrac{\\sqrt{3}}{2}X + \\tfrac{1}{2}Z)\\), so \\(\\hat{n}=(\\tfrac{\\sqrt{3}}{2},0,\\tfrac{1}{2})\\).'
    },
    {
     mat:'\\tfrac{1}{\\sqrt{2}}\\begin{pmatrix}1 & 1\\\\ 1 & -1\\end{pmatrix}',
     l0:'+1',l1:'-1',
     v0:'\\cos(\\tfrac{\\pi}{8})\\ket{0}+\\sin(\\tfrac{\\pi}{8})\\ket{1}',v1:'-\\sin(\\tfrac{\\pi}{8})\\ket{0}+\\cos(\\tfrac{\\pi}{8})\\ket{1}',
     other:['\\tfrac{1}{\\sqrt{2}}(\\ket{0}+\\ket{1})','\\tfrac{1}{\\sqrt{2}}(\\ket{0}-\\ket{1})'],
     hint:'This is \\(H = \\tfrac{X+Z}{\\sqrt{2}}\\); normalize \\((I\\pm H)\\ket{0}\\) using \\(\\cos(\\tfrac{\\pi}{8})\\) and \\(\\sin(\\tfrac{\\pi}{8})\\).'
    }
   ];
   const item=pick(bank),wantFirst=Math.random()<0.5;
   const targetLam=wantFirst?item.l0:item.l1;
   const correctVec=wantFirst?item.v0:item.v1;
   const wrongVec=wantFirst?item.v1:item.v0;
   return {
    q:`Which normalized vector is an eigenvector of \\(U = ${item.mat}\\) with eigenvalue \\(${targetLam}\\)?`,
    hint:item.hint,
    correct:`\\(${correctVec}\\)`,
    choices:shuffle([`\\(${correctVec}\\)`,`\\(${wrongVec}\\)`,...item.other.map(x=>`\\(${x}\\)`)]),
    explain:`Multiplying \\(U\\) by \\(${correctVec}\\) yields \\(${targetLam}(${correctVec})\\), while \\(${wrongVec}\\) has eigenvalue \\(${wantFirst?item.l1:item.l0}\\).`
   };
  });
 });
 document.querySelectorAll('[data-lab="cu-apply-quiz"]').forEach(lab=>{
  const pick=arr=>arr[Math.floor(Math.random()*arr.length)];
  const shuffle=arr=>{const c=[...arr];for(let i=c.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[c[i],c[j]]=[c[j],c[i]]}return c};
  const gates={
   X:{tex:'X',act:{'0':{p:'',k:'\\ket{1}'},'1':{p:'',k:'\\ket{0}'},'+':{p:'',k:'\\ket{+}'},'-':{p:'-',k:'\\ket{-}'}}},
   Z:{tex:'Z',act:{'0':{p:'',k:'\\ket{0}'},'1':{p:'-',k:'\\ket{1}'},'+':{p:'',k:'\\ket{-}'},'-':{p:'',k:'\\ket{+}'}}},
   H:{tex:'H',act:{'0':{p:'',k:'\\ket{+}'},'1':{p:'',k:'\\ket{-}'},'+':{p:'',k:'\\ket{0}'},'-':{p:'',k:'\\ket{1}'}}},
   S:{tex:'S',act:{'0':{p:'',k:'\\ket{0}'},'1':{p:'i',k:'\\ket{1}'}}},
   iZ:{tex:'iZ',act:{'0':{p:'i',k:'\\ket{0}'},'1':{p:'-i',k:'\\ket{1}'},'+':{p:'i',k:'\\ket{-}'}}},
   iX:{tex:'iX',act:{'0':{p:'i',k:'\\ket{1}'},'1':{p:'i',k:'\\ket{0}'},'+':{p:'i',k:'\\ket{+}'}}},
   mZ:{tex:'-Z',act:{'0':{p:'-',k:'\\ket{0}'},'1':{p:'',k:'\\ket{1}'},'+':{p:'-',k:'\\ket{-}'}}}
  };
  const fmtTerm=(p,k)=>{
   if(!p)return k;
   if(p==='-')return `-${k}`;
   return `${p}${k}`;
  };
  initMathQuiz(lab,()=>{
   const gKey=pick(Object.keys(gates));
   const g=gates[gKey];
   const tKeys=Object.keys(g.act);
   const t=pick(tKeys);
   const tKet=`\\ket{${t}}`;
   const uRes=g.act[t];
   const mode=Math.random()<0.45?'basis':'super';
   if(mode==='basis'){
    const c=pick(['0','1']);
    const ans=c==='0'?`\\ket{0}${tKet}`:`${uRes.p==='-'?'-':uRes.p}\\ket{1}${uRes.k}`;
    const pool=[
     `\\ket{0}${tKet}`,
     `\\ket{1}${tKet}`,
     `${uRes.p==='-'?'-':uRes.p}\\ket{1}${uRes.k}`,
     `${uRes.p==='-'?'':'-'}\\ket{1}${uRes.k}`,
     `\\ket{0}${uRes.k}`,
     `${uRes.p==='i'?'-i':'i'}\\ket{1}${uRes.k}`
    ];
    const distractors=[];
    for(const cand of pool){
     if(cand!==ans&&!distractors.includes(cand))distractors.push(cand);
     if(distractors.length===3)break;
    }
    return {
     q:`Apply \\(\\text{controlled-}(${g.tex})\\) to the state \\(\\ket{${c}}${tKet}\\).`,
     hint:c==='0'?'When the control qubit is \\(\\ket{0}\\), the target is left unchanged.':'When the control qubit is \\(\\ket{1}\\), apply \\('+g.tex+'\\) (including any phase factor) to the target.',
     correct:`\\(${ans}\\)`,
     choices:shuffle([ans,...distractors]).map(x=>`\\(${x}\\)`),
     explain:c==='0'?`Since the control is \\(\\ket{0}\\), \\(CU(\\ket{0}${tKet}) = \\ket{0}${tKet}\\).`:`Since the control is \\(\\ket{1}\\), \\(CU(\\ket{1}${tKet}) = \\ket{1}(${g.tex}${tKet}) = ${ans}\\).`
    };
   }
   const c=pick(['+','-']);
   const cKet=`\\ket{${c}}`;
   const uKet=fmtTerm(uRes.p,uRes.k);
   const ans=`\\tfrac{1}{\\sqrt{2}}\\bigl(\\ket{0}${tKet} ${c==='+'?(uRes.p==='-'?`- \\ket{1}${uRes.k}`:uRes.p?`+ ${uRes.p}\\ket{1}${uRes.k}`:`+ \\ket{1}${uRes.k}`):(uRes.p==='-'?`+ \\ket{1}${uRes.k}`:uRes.p==='i'?`- i\\ket{1}${uRes.k}`:uRes.p==='-i'?`+ i\\ket{1}${uRes.k}`:`- \\ket{1}${uRes.k}`)}\\bigr)`;
   const flippedC=c==='+'?'-':'+';
   const altFlip=`\\tfrac{1}{\\sqrt{2}}\\bigl(\\ket{0}${tKet} ${flippedC==='+'?(uRes.p==='-'?`- \\ket{1}${uRes.k}`:uRes.p?`+ ${uRes.p}\\ket{1}${uRes.k}`:`+ \\ket{1}${uRes.k}`):(uRes.p==='-'?`+ \\ket{1}${uRes.k}`:uRes.p==='i'?`- i\\ket{1}${uRes.k}`:uRes.p==='-i'?`+ i\\ket{1}${uRes.k}`:`- \\ket{1}${uRes.k}`)}\\bigr)`;
   const noOp=`\\tfrac{1}{\\sqrt{2}}\\bigl(\\ket{0}${tKet} ${c} \\ket{1}${tKet}\\bigr)`;
   const bothApplied=`\\tfrac{1}{\\sqrt{2}}\\bigl(\\ket{0}${uRes.k} ${c} \\ket{1}${uRes.k}\\bigr)`;
   const wrongSign=`\\tfrac{1}{\\sqrt{2}}\\bigl(\\ket{0}${uRes.k} ${flippedC} \\ket{1}${tKet}\\bigr)`;
   const distractors=[];
   for(const cand of [altFlip,noOp,bothApplied,wrongSign]){
    if(cand!==ans&&!distractors.includes(cand))distractors.push(cand);
    if(distractors.length===3)break;
   }
   return {
    q:`Apply \\(\\text{controlled-}(${g.tex})\\) to \\(${cKet}${tKet}\\), where \\(${cKet}=\\tfrac{1}{\\sqrt{2}}(\\ket{0}${c}\\ket{1})\\).`,
    hint:`Expand \\(${cKet}${tKet} = \\tfrac{1}{\\sqrt{2}}(\\ket{0}${tKet} ${c} \\ket{1}${tKet})\\) and apply \\(${g.tex}\\) only to the \\(\\ket{1}\\) branch.`,
    correct:`\\(${ans}\\)`,
    choices:shuffle([ans,...distractors]).map(x=>`\\(${x}\\)`),
    explain:`By linearity, \\(\\ket{0}${tKet}\\) is unchanged while \\(\\ket{1}${tKet}\\mapsto\\ket{1}(${g.tex}${tKet}) = \\ket{1}(${uKet})\\).`
   };
  });
 });
 document.querySelectorAll('[data-lab="gray-quiz"]').forEach(lab=>{
  const pick=arr=>arr[Math.floor(Math.random()*arr.length)];
  const shuffle=arr=>{const c=[...arr];for(let i=c.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[c[i],c[j]]=[c[j],c[i]]}return c};
  const flipBit=(s,i)=>s.slice(0,i)+(s[i]==='0'?'1':'0')+s.slice(i+1);
  const hamming=(x,y)=>{let d=0;for(let i=0;i<x.length;i++)if(x[i]!==y[i])d++;return d};
  const isValid=(seq,a,b)=>{
   if(seq[0]!==a||seq[seq.length-1]!==b)return false;
   for(let i=1;i<seq.length;i++)if(hamming(seq[i-1],seq[i])!==1)return false;
   return true;
  };
  const fmtSeq=seq=>`\\(${seq.join(' \\to ')}\\)`;
  initMathQuiz(lab,()=>{
   const n=pick([3,4]);
   const m=n===3?pick([2,3]):pick([3,4]);
   let a='';
   for(let i=0;i<n;i++)a+=Math.random()<0.5?'0':'1';
   const diffIdx=shuffle([...Array(n).keys()]).slice(0,m);
   let b=a;
   for(const i of diffIdx)b=flipBit(b,i);
   const path=[a];
   let cur=a;
   for(const i of diffIdx){cur=flipBit(cur,i);path.push(cur);}
   const distractors=[];
   const tryAdd=seq=>{
    if(isValid(seq,a,b))return;
    const s=fmtSeq(seq);
    if(s!==fmtSeq(path)&&!distractors.includes(s))distractors.push(s);
   };
   // 1. Skip an intermediate step (creates a 2-bit jump)
   if(path.length>=3){
    const skipIdx=1+Math.floor(Math.random()*(path.length-2));
    tryAdd(path.filter((_,idx)=>idx!==skipIdx));
   }
   // 2. Flip two bits at once on the first step, then fix
   if(diffIdx.length>=2){
    const jump=[a,flipBit(flipBit(a,diffIdx[0]),diffIdx[1]),...path.slice(2)];
    tryAdd(jump);
   }
   // 3. Swap two intermediate states (breaks single-bit adjacency)
   if(path.length>=4){
    const sw=[...path];
    [sw[1],sw[2]]=[sw[2],sw[1]];
    tryAdd(sw);
   }
   // 4. Flip a wrong bit in the middle
   const nonDiff=[...Array(n).keys()].filter(i=>!diffIdx.includes(i));
   if(nonDiff.length){
    const bad=[a,flipBit(a,nonDiff[0]),...path.slice(2)];
    tryAdd(bad);
   }
   // 5. Fallback: corrupt end or flip two bits at step 1
   while(distractors.length<3){
    const alt=[...path];
    const k=1+Math.floor(Math.random()*(alt.length-1));
    alt[k]=flipBit(alt[k],diffIdx[0]);
    tryAdd(alt);
    if(distractors.length<3)tryAdd([a,b]);
   }
   const correct=fmtSeq(path);
   return {
    q:`Find a valid Gray code connecting \\(a = ${a}\\) to \\(b = ${b}\\) (differing in ${m} bits), where each step flips exactly one bit.`,
    hint:`Start at \\(${a}\\) and flip the ${m} differing positions one at a time until you reach \\(${b}\\). Check that every adjacent pair differs in only 1 bit.`,
    correct,
    choices:shuffle([correct,...distractors.slice(0,3)]),
    explain:`In \\(${path.join(' \\to ')}\\), each consecutive pair differs in exactly one bit (${m} steps total).`
   };
  });
 });
 document.querySelectorAll('[data-lab="swap-toff-quiz"]').forEach(lab=>{
  const pick=arr=>arr[Math.floor(Math.random()*arr.length)];
  const shuffle=arr=>{const c=[...arr];for(let i=c.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[c[i],c[j]]=[c[j],c[i]]}return c};
  const fmtTof=(tIdx,zeros)=>{
   const ctrl=[0,1,2].filter(i=>i!==tIdx);
   const core=`\\mathrm{Toffoli}_{${ctrl[0]+1},${ctrl[1]+1}\\to ${tIdx+1}}`;
   const zs=[...zeros].sort((a,b)=>a-b);
   if(!zs.length)return core;
   const mask=zs.map(i=>`X_${i+1}`).join('');
   return `${mask}\\,${core}\\,${mask}`;
  };
  const drawTofSvg=(tIdx,zeros)=>{
   const ys=[22,54,86],lbls=['q₁','q₂','q₃'],zSet=new Set(zeros);
   const parts=[];
   for(let i=0;i<3;i++){
    const y=ys[i],hasX=zSet.has(i),isT=i===tIdx;
    const segs=[];
    let cur=34;
    if(hasX){segs.push(`M${cur} ${y}H56`);cur=84;}
    if(isT){segs.push(`M${cur} ${y}H119`);cur=141;}
    if(hasX){segs.push(`M${cur} ${y}H176`);cur=204;}
    segs.push(`M${cur} ${y}H226`);
    parts.push(`<path class="circuit-wire" d="${segs.join(' ')}"></path>`);
    parts.push(`<text x="26" y="${y+4}" text-anchor="end" font-size="12" fill="currentColor">${lbls[i]}</text>`);
   }
   const yt=ys[tIdx];
   if(tIdx===0)parts.push('<path class="circuit-wire" d="M130 33V86"></path>');
   else if(tIdx===1)parts.push('<path class="circuit-wire" d="M130 22V43 M130 65V86"></path>');
   else parts.push('<path class="circuit-wire" d="M130 22V75"></path>');
   for(let i=0;i<3;i++){
    const y=ys[i];
    if(zSet.has(i)){
     parts.push(`<rect class="circuit-gate" x="56" y="${y-11}" width="28" height="22" rx="4"></rect><text x="70" y="${y+4}" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">X</text>`);
     parts.push(`<rect class="circuit-gate" x="176" y="${y-11}" width="28" height="22" rx="4"></rect><text x="190" y="${y+4}" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">X</text>`);
    }
    if(i===tIdx){
     parts.push(`<circle class="circuit-gate" cx="130" cy="${y}" r="11"></circle><path class="circuit-wire" d="M120 ${y}H140 M130 ${y-10}V${y+10}"></path>`);
    }else{
     parts.push(`<circle cx="130" cy="${y}" r="4.2" fill="currentColor"></circle>`);
    }
   }
   const zStr=[...zSet].sort((a,b)=>a-b).map(i=>`q${i+1}`).join(',');
   const aria=`3-qubit Toffoli targeting q${tIdx+1}`+(zStr?` with X gates flanking ${zStr}`:'');
   return `<svg class="swap-opt-svg" viewBox="0 0 240 108" width="220" height="99" role="img" aria-label="${aria}">${parts.join('')}</svg>`;
  };
  initMathQuiz(lab,()=>{
   const tIdx=pick([0,1,2]);
   const ctrl=[0,1,2].filter(i=>i!==tIdx);
   const bits=[0,0,0];
   bits[ctrl[0]]=Math.random()<0.55?0:1;
   bits[ctrl[1]]=Math.random()<0.55?0:1;
   const uArr=[...bits],vArr=[...bits];
   if(Math.random()<0.5){uArr[tIdx]=0;vArr[tIdx]=1;}else{uArr[tIdx]=1;vArr[tIdx]=0;}
   const u=uArr.join(''),v=vArr.join('');
   const zeros=ctrl.filter(i=>bits[i]===0);
   const ones=ctrl.filter(i=>bits[i]===1);
   const correctTex=fmtTof(tIdx,zeros);
   const correctKey=`${tIdx}|${[...zeros].sort((a,b)=>a-b).join(',')}`;
   const correct=drawTofSvg(tIdx,zeros);
   const seen=new Set([correctKey]);
   const distractors=[];
   const addD=(t,zs)=>{
    const key=`${t}|${[...new Set(zs)].sort((a,b)=>a-b).join(',')}`;
    if(!seen.has(key)){seen.add(key);distractors.push(drawTofSvg(t,zs));}
   };
   // 1. Flip 0-controls and 1-controls (mask the 1s instead of 0s)
   addD(tIdx,ones);
   // 2. Wrong target wire (use one of the controls as target)
   const wrongT=pick(ctrl);
   const wrongCtrl=[0,1,2].filter(i=>i!==wrongT);
   addD(wrongT,wrongCtrl.filter(i=>bits[i]===0));
   // 3. Drop one X mask or add X on target wire
   if(zeros.length>=1)addD(tIdx,zeros.slice(1));
   else addD(tIdx,[ctrl[0]]);
   addD(tIdx,[...zeros,tIdx]);
   addD(ctrl[0],zeros);
   const sharedDesc=ctrl.map(i=>`q_${i+1}=${bits[i]}`).join(',\\; ');
   const zeroDesc=zeros.length?`flank the \\(0\\)-control wire${zeros.length>1?'s':''} (${zeros.map(i=>`\\(q_${i+1}\\)`).join(', ')}) with \\(X\\) gates`:'no \\(X\\) gates are needed since both control bits are \\(1\\)';
   return {
    q:`Which Toffoli circuit implements the two-level swap \\(S_{${u},${v}}\\) on three qubits?`,
    hint:`Compare \\(${u}\\) and \\(${v}\\): they differ only at bit \\(q_${tIdx+1}\\) (the Toffoli target \\(\\oplus\\)) and share \\(${sharedDesc}\\). Place \\(X\\) gates before and after any control wire whose shared bit is \\(0\\).`,
    correct,
    choices:shuffle([correct,...distractors.slice(0,3)]),
    explain:`\\(${u}\\) and \\(${v}\\) differ only at \\(q_${tIdx+1}\\) and share \\(${sharedDesc}\\), so the target is \\(q_${tIdx+1}\\) and we ${zeroDesc}, giving \\(S_{${u},${v}} = ${correctTex}\\).`
   };
  });
 });
 document.querySelectorAll('[data-lab="mean-refl-quiz"]').forEach(lab=>{
  const pick=arr=>arr[Math.floor(Math.random()*arr.length)];
  const shuffle=arr=>{const c=[...arr];for(let i=c.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[c[i],c[j]]=[c[j],c[i]]}return c};
  const gcd=(a,b)=>b?gcd(b,a%b):Math.abs(a);
  const fmtF=(num,den)=>{
   if(num===0)return '0';
   const s=num<0?'-':'',an=Math.abs(num),g=gcd(an,den),p=an/g,q=den/g;
   return q===1?`${s}${p}`:`${s}\\tfrac{${p}}{${q}}`;
  };
  const CASES=[
   {den:2,nums:[1,1,1,-1]},
   {den:2,nums:[1,1,-1,-1]},
   {den:2,nums:[1,-1,-1,-1]},
   {den:3,nums:[2,2,-1,0]},
   {den:3,nums:[2,-2,1,0]},
   {den:5,nums:[3,0,0,-4]},
   {den:5,nums:[4,0,0,-3]}
  ];
  const BITS=['00','01','10','11'];
  initMathQuiz(lab,()=>{
   const c=pick(CASES);
   const arr=shuffle(c.nums);
   const idx=pick([0,1,2,3]);
   const sum=arr.reduce((a,b)=>a+b,0);
   // mu = sum / (4*den); 2*mu - a = (sum - 2*arr[idx]) / (2*den)
   const rNum=sum-2*arr[idx],rDen=2*c.den;
   const muTex=fmtF(sum,4*c.den);
   const axTex=fmtF(arr[idx],c.den);
   const ansTex=fmtF(rNum,rDen);
   const correct=`\\(${ansTex}\\)`;
   const distractors=[];
   const addD=(n,d)=>{
    const s=`\\(${fmtF(n,d)}\\)`;
    if(s!==correct&&!distractors.includes(s))distractors.push(s);
   };
   addD(-rNum,rDen);
   addD(sum+2*arr[idx],2*c.den);
   addD(sum-4*arr[idx],4*c.den);
   addD(arr[idx],c.den);
   addD(sum,4*c.den);
   addD(rNum+c.den,rDen);
   const vecTex=arr.map(v=>fmtF(v,c.den)).join(',\\; ');
   return {
    q:`A two-qubit state has amplitudes \\((a_{00},a_{01},a_{10},a_{11}) = (${vecTex})\\). After applying the diffusion operator \\(D = 2\\ketbra{s}{s}-I\\), what is the new amplitude of \\(\\ket{${BITS[idx]}}\\)?`,
    hint:`First compute the mean \\(\\mu = \\tfrac{1}{4}(a_{00}+a_{01}+a_{10}+a_{11}) = ${muTex}\\), then apply \\(a'_x = 2\\mu - a_x\\) with \\(a_{${BITS[idx]}} = ${axTex}\\).`,
    correct,
    choices:shuffle([correct,...distractors.slice(0,3)]),
    explain:`The mean is \\(\\mu = ${muTex}\\), so \\(a'_{${BITS[idx]}} = 2(${muTex}) - (${axTex}) = ${ansTex}\\).`
   };
  });
 });
 document.querySelectorAll('[data-lab="grover-angle-quiz"]').forEach(lab=>{
  const pick=arr=>arr[Math.floor(Math.random()*arr.length)];
  const shuffle=arr=>{const c=[...arr];for(let i=c.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[c[i],c[j]]=[c[j],c[i]]}return c};
  initMathQuiz(lab,()=>{
   const kind=pick(['angle','prob','stop']);
   if(kind==='angle'){
    const item=pick([
     {N:4,M:1,deg:30,rad:'\\pi/6',sin:'1/2'},
     {N:16,M:4,deg:30,rad:'\\pi/6',sin:'1/2'},
     {N:8,M:4,deg:45,rad:'\\pi/4',sin:'1/\\sqrt{2}'},
     {N:16,M:8,deg:45,rad:'\\pi/4',sin:'1/\\sqrt{2}'},
     {N:4,M:3,deg:60,rad:'\\pi/3',sin:'\\sqrt{3}/2'},
     {N:16,M:12,deg:60,rad:'\\pi/3',sin:'\\sqrt{3}/2'}
    ]);
    const correct=`\\(${item.deg}^\\circ\\;(${item.rad})\\)`;
    const pool=['15^\\circ\\;(\\pi/12)','30^\\circ\\;(\\pi/6)','45^\\circ\\;(\\pi/4)','60^\\circ\\;(\\pi/3)','90^\\circ\\;(\\pi/2)'].map(x=>`\\(${x}\\)`).filter(x=>x!==correct);
    return {
     q:`In a Grover search over \\(N = ${item.N}\\) items with \\(M = ${item.M}\\) marked item${item.M>1?'s':''}, what is the initial search angle \\(\\theta\\) above \\(\\ket{B}\\)?`,
     hint:`Use \\(\\sin\\theta = \\sqrt{M/N} = \\sqrt{${item.M}/${item.N}} = ${item.sin}\\).`,
     correct,
     choices:shuffle([correct,...shuffle(pool).slice(0,3)]),
     explain:`Since \\(\\sin\\theta = \\sqrt{${item.M}/${item.N}} = ${item.sin}\\), the acute angle is \\(\\theta = ${item.deg}^\\circ = ${item.rad}\\).`
    };
   }
   if(kind==='prob'){
    const item=pick([
     {N:4,M:1,deg:30,k:1,ang:90,p:'1',note:'hits |G⟩ exactly'},
     {N:4,M:1,deg:30,k:2,ang:150,p:'\\tfrac{1}{4}',note:'overshoots past 90°'},
     {N:16,M:4,deg:30,k:1,ang:90,p:'1',note:'hits |G⟩ exactly'},
     {N:16,M:4,deg:30,k:2,ang:150,p:'\\tfrac{1}{4}',note:'overshoots past 90°'},
     {N:8,M:4,deg:45,k:1,ang:135,p:'\\tfrac{1}{2}',note:'overshoots to 135°'},
     {N:16,M:8,deg:45,k:2,ang:225,p:'\\tfrac{1}{2}',note:'rotates to 225°'}
    ]);
    const correct=`\\(${item.p}\\)`;
    const pool=['0','\\tfrac{1}{4}','\\tfrac{1}{2}','\\tfrac{3}{4}','1'].map(x=>`\\(${x}\\)`).filter(x=>x!==correct);
    return {
     q:`For \\(N = ${item.N}\\) and \\(M = ${item.M}\\) (\\(\\theta = ${item.deg}^\\circ\\)), what is the success probability \\(p_{${item.k}}\\) after \\(k = ${item.k}\\) Grover iteration${item.k>1?'s':''}?`,
     hint:`Compute the angle \\((2k+1)\\theta = ${2*item.k+1}\\times ${item.deg}^\\circ = ${item.ang}^\\circ\\), then evaluate \\(p_k = \\sin^2((2k+1)\\theta)\\).`,
     correct,
     choices:shuffle([correct,...shuffle(pool).slice(0,3)]),
     explain:`After \\(k=${item.k}\\) iterations, \\((2k+1)\\theta = ${item.ang}^\\circ\\) (${item.note}), giving \\(p_{${item.k}} = \\sin^2(${item.ang}^\\circ) = ${item.p}\\).`
    };
   }
   const item=pick([
    {N:100,M:1,root:10,k:8},
    {N:400,M:1,root:20,k:16},
    {N:1600,M:1,root:40,k:31},
    {N:1600,M:4,root:20,k:16},
    {N:10000,M:1,root:100,k:79},
    {N:10000,M:4,root:50,k:39},
    {N:1000000,M:1,root:1000,k:785}
   ]);
   const correct=`\\(\\approx ${item.k}\\)`;
   const distractors=[
    `\\(\\approx ${item.root}\\)`,
    `\\(\\approx ${Math.round(item.k*2)}\\)`,
    `\\(\\approx ${Math.max(1,Math.round(item.N/(2*item.M)))}\\)`
   ].filter(x=>x!==correct);
   return {
    q:`Approximately how many Grover iterations \\(k \\approx \\tfrac{\\pi}{4}\\sqrt{N/M}\\) maximize the success probability when \\(N = ${item.N.toLocaleString()}\\) and \\(M = ${item.M}\\)?`,
    hint:`First compute \\(\\sqrt{N/M} = ${item.root}\\), then multiply by \\(\\pi/4 \\approx 0.785\\).`,
    correct,
    choices:shuffle([correct,...distractors.slice(0,3)]),
    explain:`With \\(\\sqrt{N/M} = ${item.root}\\), the stopping rule gives \\(k \\approx \\tfrac{\\pi}{4}(${item.root}) \\approx ${item.k}\\).`
   };
  });
 });
 document.querySelectorAll('[data-lab="aa-cost-quiz"]').forEach(lab=>{
  const pick=arr=>arr[Math.floor(Math.random()*arr.length)];
  const shuffle=arr=>{const c=[...arr];for(let i=c.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[c[i],c[j]]=[c[j],c[i]]}return c};
  initMathQuiz(lab,()=>{
   const kind=pick(['rounds','cost']);
   if(kind==='rounds'){
    const item=pick([
     {invP:100,root:10,k:8},
     {invP:400,root:20,k:16},
     {invP:900,root:30,k:24},
     {invP:1600,root:40,k:31},
     {invP:10000,root:100,k:79}
    ]);
    const correct=`\\(\\approx ${item.k}\\) rounds`;
    const distractors=[
     `\\(\\approx ${item.invP}\\) rounds`,
     `\\(\\approx ${item.root*2}\\) rounds`,
     `\\(\\approx ${Math.max(1,Math.round(item.k/2))}\\) rounds`
    ].filter(x=>x!==correct);
    return {
     q:`A unitary circuit \\(A\\) prepares a state with success probability \\(p = 1/${item.invP}\\). Approximately how many amplitude amplification rounds \\(k \\approx \\tfrac{\\pi}{4\\sqrt{p}}\\) bring the success probability close to \\(1\\)?`,
     hint:`Compute \\(1/\\sqrt{p} = \\sqrt{${item.invP}} = ${item.root}\\), then multiply by \\(\\pi/4 \\approx 0.785\\).`,
     correct,
     choices:shuffle([correct,...distractors.slice(0,3)]),
     explain:`Since \\(\\theta \\approx \\sqrt{p} = 1/${item.root}\\), amplitude amplification needs \\(k \\approx \\tfrac{\\pi}{4}(${item.root}) \\approx ${item.k}\\) rounds (versus \\(\\sim ${item.invP}\\) classical trials).`
    };
   }
   const CA=pick([20,40,50,100]);
   const CG=pick([10,20,30]);
   const invP=pick([100,400,1600]);
   const root=Math.round(Math.sqrt(invP));
   const perRound=2*CA+CG;
   const correct=`\\(${perRound}\\times ${root} = ${(perRound*root).toLocaleString()}\\)`;
   const distractors=[
    `\\(${CA+CG}\\times ${root} = ${((CA+CG)*root).toLocaleString()}\\)`,
    `\\(${perRound}\\times ${invP} = ${(perRound*invP).toLocaleString()}\\)`,
    `\\(${CA+2*CG}\\times ${root} = ${((CA+2*CG)*root).toLocaleString()}\\)`
   ].filter(x=>x!==correct);
   return {
    q:`Suppose preparing \\(A\\) costs \\(C_A = ${CA}\\) gates, the phase oracle costs \\(C_G = ${CG}\\) gates, and \\(p = 1/${invP}\\). Using the scaling \\((2C_A + C_G)/\\sqrt{p}\\), what is the characteristic total gate cost?`,
    hint:`Each round runs \\(A\\), \\(A^\\dagger\\), and \\(O_G\\) (cost \\(2C_A + C_G = ${perRound}\\)), and \\(1/\\sqrt{p} = ${root}\\).`,
    correct,
    choices:shuffle([correct,...distractors.slice(0,3)]),
    explain:`Each round costs \\(2C_A + C_G = 2(${CA}) + ${CG} = ${perRound}\\), and multiplying by \\(1/\\sqrt{p} = ${root}\\) gives \\(${(perRound*root).toLocaleString()}\\).`
   };
  });
 });
 document.querySelectorAll('[data-lab="amp-anim-4"]').forEach(lab=>{
  const BITS=['00','01','10','11'],NS='http://www.w3.org/2000/svg';
  const sel=lab.querySelector('[data-mark]'),playBtn=lab.querySelector('[data-play]'),stepBtn=lab.querySelector('[data-step]'),resetBtn=lab.querySelector('[data-reset]');
  const box=lab.querySelector('[data-bars]'),lbl=lab.querySelector('[data-stage-lbl]'),st=lab.querySelector('[data-status]');
  const STAGES=[
   {name:'Stage 0 · Uniform |s⟩',amps:w=>BITS.map(()=>0.5),mu:0.5,msg:w=>`All four amplitudes start at +1/2 (mean μ = +1/2). Probability of ${w}: 25%.`},
   {name:'Stage 1 · Phase mark O_f',amps:w=>BITS.map(b=>b===w?-0.5:0.5),mu:0.25,msg:w=>`O_f flips |${w}⟩ to −1/2, pulling the mean down to μ = +1/4. Probability is still 25%.`},
   {name:'Stage 2 · Reflect about μ (D)',amps:w=>BITS.map(b=>b===w?1.0:0),mu:0.25,msg:w=>`Reflecting across μ = +1/4 sends unmarked states to 0 and boosts |${w}⟩ to +1 (100% success!).`},
   {name:'Stage 3 · 2nd O_f (overshoot)',amps:w=>BITS.map(b=>b===w?-1.0:0),mu:-0.25,msg:w=>`Applying another O_f flips |${w}⟩ to −1 (mean μ = −1/4).`},
   {name:'Stage 4 · 2nd D (overshoot)',amps:w=>BITS.map(b=>b===w?0.5:-0.5),mu:-0.25,msg:w=>`Reflecting across μ = −1/4 overshoots: |${w}⟩ drops back to +1/2 (25% success).`}
  ];
  const svg=document.createElementNS(NS,'svg');
  svg.setAttribute('viewBox','0 0 560 225');
  svg.setAttribute('width','520');
  svg.setAttribute('height','209');
  svg.setAttribute('role','img');
  svg.setAttribute('aria-label','Animated amplitude bars for four-item Grover search');
  svg.classList.add('anim-svg');
  const mk=(tag,attrs,txt)=>{const n=document.createElementNS(NS,tag);Object.entries(attrs).forEach(([k,v])=>n.setAttribute(k,v));if(txt!=null)n.textContent=txt;svg.append(n);return n;};
  const zeroY=116,scale=86;
  mk('line',{x1:65,x2:505,y1:zeroY-scale,y2:zeroY-scale,stroke:'#e4ece9','stroke-dasharray':'3 3'});
  mk('line',{x1:65,x2:505,y1:zeroY+scale,y2:zeroY+scale,stroke:'#e4ece9','stroke-dasharray':'3 3'});
  mk('line',{x1:65,x2:505,y1:zeroY,y2:zeroY,stroke:'#8daba1','stroke-width':'1.6'});
  mk('text',{x:56,y:zeroY-scale+4,'text-anchor':'end','font-size':'11',fill:'#5b707a'},'+1');
  mk('text',{x:56,y:zeroY+4,'text-anchor':'end','font-size':'11',fill:'#5b707a'},'0');
  mk('text',{x:56,y:zeroY+scale+4,'text-anchor':'end','font-size':'11',fill:'#5b707a'},'−1');
  const bars=[],vals=[],xlbls=[];
  BITS.forEach((b,i)=>{
   const cx=125+i*105;
   bars.push(mk('rect',{x:cx-28,y:zeroY-43,width:56,height:43,rx:4,fill:'#5d94b8',class:'anim-bar'}));
   vals.push(mk('text',{x:cx,y:zeroY-50,'text-anchor':'middle','font-size':'12.5','font-weight':'600',fill:'#246593',class:'anim-lbl'},'+1/2'));
   xlbls.push(mk('text',{x:cx,y:215,'text-anchor':'middle','font-size':'12.5','font-weight':'600',fill:'#30424a'},`|${b}⟩`));
  });
  const muLine=mk('line',{x1:65,x2:505,y1:zeroY-43,y2:zeroY-43,stroke:'#377e80','stroke-width':'2','stroke-dasharray':'6 4',class:'anim-mean'});
  const muTxt=mk('text',{x:512,y:zeroY-39,'text-anchor':'start','font-size':'12','font-weight':'700',fill:'#377e80',class:'anim-lbl'},'μ = +1/2');
  box.replaceChildren(svg);
  const fmtA=v=>v===0?'0':v===1?'+1':v===-1?'−1':v===0.5?'+1/2':v===-0.5?'−1/2':v===0.25?'+1/4':'−1/4';
  let idx=0,timer=null;
  const stop=()=>{if(timer){clearInterval(timer);timer=null;if(playBtn)playBtn.textContent='Play';}};
  const render=()=>{
   const w=sel?.value||'11',s=STAGES[idx],amps=s.amps(w);
   lbl.textContent=s.name;
   st.textContent=s.msg(w);
   amps.forEach((a,i)=>{
    const h=Math.abs(a)*scale,y=a>=0?zeroY-h:zeroY;
    bars[i].setAttribute('y',y.toFixed(1));
    bars[i].setAttribute('height',Math.max(2,h).toFixed(1));
    const isW=BITS[i]===w;
    bars[i].setAttribute('fill',isW?(a<0?'#d98c5f':'#377e80'):(a===0?'#cbd7dc':'#5d94b8'));
    vals[i].textContent=fmtA(a);
    vals[i].setAttribute('y',(a>=0?y-8:y+h+14).toFixed(1));
    vals[i].setAttribute('fill',isW?(a<0?'#b27142':'#20515a'):'#5b707a');
    xlbls[i].setAttribute('fill',isW?'#20515a':'#5b707a');
   });
   const my=zeroY-s.mu*scale;
   muLine.setAttribute('y1',my.toFixed(1));
   muLine.setAttribute('y2',my.toFixed(1));
   muTxt.setAttribute('y',(my+4).toFixed(1));
   muTxt.textContent=`μ = ${fmtA(s.mu)}`;
  };
  stepBtn?.addEventListener('click',()=>{stop();idx=(idx+1)%STAGES.length;render();});
  resetBtn?.addEventListener('click',()=>{stop();idx=0;render();});
  sel?.addEventListener('change',()=>{stop();idx=0;render();});
  playBtn?.addEventListener('click',()=>{
   if(timer){stop();return;}
   playBtn.textContent='Pause';
   timer=setInterval(()=>{idx=(idx+1)%STAGES.length;render();if(idx===STAGES.length-1)stop();},1200);
  });
  render();
 });
 document.querySelectorAll('[data-lab="grover-osc-anim"]').forEach(lab=>{
  const NS='http://www.w3.org/2000/svg';
  const sel=lab.querySelector('[data-size]'),playBtn=lab.querySelector('[data-play]'),stepBtn=lab.querySelector('[data-step]'),resetBtn=lab.querySelector('[data-reset]');
  const box=lab.querySelector('[data-osc-svg]'),badge=lab.querySelector('[data-osc-badge]'),st=lab.querySelector('[data-status]');
  let N=16,k=0,timer=null;
  const stop=()=>{if(timer){clearInterval(timer);timer=null;if(playBtn)playBtn.textContent='Play';}};
  const render=()=>{
   const theta=Math.asin(1/Math.sqrt(N));
   const kOpt=Math.floor(Math.PI/(4*theta));
   const maxK=N===4?5:N===16?10:18;
   const ang=(2*k+1)*theta;
   const pk=Math.sin(ang)**2;
   const over=ang>Math.PI/2+theta;
   const nearPeak=k===kOpt;
   badge.textContent=`k = ${k} · p = ${(pk*100).toFixed(1)}%`+(nearPeak?' (optimal stop)':over?' (overshoot)':'');
   st.textContent=nearPeak?`Optimal stopping rule k = ⌊π/(4θ)⌋ = ${kOpt}: angle ${(ang*180/Math.PI).toFixed(1)}°, success probability ${(pk*100).toFixed(1)}%.`:over?`Overshooting past 90° (angle ${(ang*180/Math.PI).toFixed(1)}°): success probability dropped to ${(pk*100).toFixed(1)}%.`:`Angle (2k+1)θ = ${(ang*180/Math.PI).toFixed(1)}° (step size 2θ = ${(2*theta*180/Math.PI).toFixed(1)}°).`;
   const svg=document.createElementNS(NS,'svg');
   svg.setAttribute('viewBox','0 0 700 220');
   svg.setAttribute('role','img');
   svg.setAttribute('aria-label','Animated Grover rotation and success probability oscillation');
   const mk=(tag,attrs,txt)=>{const n=document.createElementNS(NS,tag);Object.entries(attrs).forEach(([k2,v])=>n.setAttribute(k2,v));if(txt!=null)n.textContent=txt;svg.append(n);return n;};
   const cx=165,cy=182,R=116;
   mk('text',{x:165,y:20,'text-anchor':'middle','font-size':'12.5','font-weight':'700',fill:'#246593'},'1. State vector in |B⟩–|G⟩ plane');
   mk('path',{d:`M${cx-R} ${cy} A${R} ${R} 0 0 1 ${cx+R} ${cy}`,fill:'none',stroke:'#c4d1dc','stroke-dasharray':'4 3','stroke-width':'1.4'});
   mk('line',{x1:cx,x2:cx,y1:cy+8,y2:cy-R-14,stroke:'#8daba1','stroke-width':'1.5'});
   mk('line',{x1:cx-R-14,x2:cx+R+14,y1:cy,y2:cy,stroke:'#8daba1','stroke-width':'1.5'});
   mk('text',{x:cx,y:cy-R-20,'text-anchor':'middle','font-size':'12','font-weight':'700',fill:'#377e80'},'|G⟩');
   mk('text',{x:cx+R+18,y:cy+4,'text-anchor':'start','font-size':'12',fill:'#5b707a'},'|B⟩');
   mk('text',{x:cx-R-18,y:cy+4,'text-anchor':'end','font-size':'12',fill:'#5b707a'},'−|B⟩');
   for(let j=0;j<=k;j++){
    const a=(2*j+1)*theta,px=cx+R*Math.cos(a),py=cy-R*Math.sin(a);
    if(j<k)mk('circle',{cx:px.toFixed(1),cy:py.toFixed(1),r:'2.8',fill:'#9ab0b8'});
   }
   const vx=cx+R*Math.cos(ang),vy=cy-R*Math.sin(ang);
   const col=nearPeak?'#377e80':over?'#b27142':'#246593';
   mk('line',{x1:cx,y1:cy,x2:vx.toFixed(1),y2:vy.toFixed(1),stroke:col,'stroke-width':'2.8'});
   mk('circle',{cx:vx.toFixed(1),cy:vy.toFixed(1),r:'5',fill:col});
   mk('line',{x1:346,x2:346,y1:14,y2:206,stroke:'#d8e2e7','stroke-width':'1.2'});
   mk('text',{x:525,y:20,'text-anchor':'middle','font-size':'12.5','font-weight':'700',fill:'#246593'},'2. Success probability p_k = sin²((2k+1)θ)');
   const x0=386,x1=676,y0=182,y1=48;
   mk('line',{x1:x0,x2:x1,y1:y0,y2:y0,stroke:'#8daba1','stroke-width':'1.5'});
   mk('line',{x1:x0,x2:x0,y1:y0,y2:y1,stroke:'#8daba1','stroke-width':'1.5'});
   mk('text',{x:x0-8,y:y1+4,'text-anchor':'end','font-size':'11',fill:'#5b707a'},'1');
   mk('text',{x:x0-8,y:y0+4,'text-anchor':'end','font-size':'11',fill:'#5b707a'},'0');
   mk('text',{x:x1,y:y0+16,'text-anchor':'end','font-size':'11',fill:'#5b707a'},`k (0..${maxK})`);
   const pts=[];
   for(let i=0;i<=120;i++){
    const kv=maxK*i/120,pv=Math.sin((2*kv+1)*theta)**2;
    pts.push(`${(x0+(x1-x0)*kv/maxK).toFixed(1)},${(y0-(y0-y1)*pv).toFixed(1)}`);
   }
   mk('polyline',{points:pts.join(' '),fill:'none',stroke:'#246593','stroke-width':'2'});
   const optX=x0+(x1-x0)*kOpt/maxK;
   mk('line',{x1:optX.toFixed(1),x2:optX.toFixed(1),y1:y1,y2:y0,stroke:'#377e80','stroke-dasharray':'4 3','stroke-width':'1.4'});
   mk('text',{x:optX.toFixed(1),y:y0+16,'text-anchor':'middle','font-size':'10.5','font-weight':'700',fill:'#377e80'},`k*=${kOpt}`);
   const kx=x0+(x1-x0)*k/maxK,ky=y0-(y0-y1)*pk;
   mk('circle',{cx:kx.toFixed(1),cy:ky.toFixed(1),r:'5.5',fill:col});
   box.replaceChildren(svg);
  };
  stepBtn?.addEventListener('click',()=>{stop();const maxK=N===4?5:N===16?10:18;k=(k+1)%(maxK+1);render();});
  resetBtn?.addEventListener('click',()=>{stop();k=0;render();});
  sel?.addEventListener('change',()=>{stop();N=Number(sel.value);k=0;render();});
  playBtn?.addEventListener('click',()=>{
   if(timer){stop();return;}
   playBtn.textContent='Pause';
   const maxK=N===4?5:N===16?10:18;
   timer=setInterval(()=>{k=(k+1)%(maxK+1);render();},650);
  });
  render();
 });
 document.querySelectorAll('[data-lab="unknown-m-anim"]').forEach(lab=>{
  const NS='http://www.w3.org/2000/svg';
  const sel=lab.querySelector('[data-hidden-m]'),playBtn=lab.querySelector('[data-play]'),rndBtn=lab.querySelector('[data-round]'),resetBtn=lab.querySelector('[data-reset]');
  const box=lab.querySelector('[data-um-svg]'),badge=lab.querySelector('[data-um-badge]'),st=lab.querySelector('[data-status]');
  const N=256,maxK=18;
  let M=1,m=1,round=0,queries=0,lastK=null,found=false,halted=false,timer=null;
  const stop=()=>{if(timer){clearInterval(timer);timer=null;if(playBtn)playBtn.textContent='Play';}};
  const render=()=>{
   const theta=M>0?Math.asin(Math.sqrt(M/N)):0;
   badge.textContent=`Round ${round} · Window [0, ${Math.ceil(m)}) · Queries: ${queries}`;
   const svg=document.createElementNS(NS,'svg');
   svg.setAttribute('viewBox','0 0 680 185');
   svg.setAttribute('role','img');
   svg.setAttribute('aria-label','Animated exponential schedule for unknown M Grover search');
   const mk=(tag,attrs,txt)=>{const n=document.createElementNS(NS,tag);Object.entries(attrs).forEach(([k2,v])=>n.setAttribute(k2,v));if(txt!=null)n.textContent=txt;svg.append(n);return n;};
   const x0=54,x1=645,y0=148,y1=28;
   const winW=(x1-x0)*Math.min(Math.ceil(m),maxK)/maxK;
   mk('rect',{x:x0,y:y1,width:Math.max(8,winW).toFixed(1),height:y0-y1,fill:'#edf7f6',stroke:'#9ecac5','stroke-width':'1.2'});
   mk('line',{x1:x0,x2:x1,y1:y0,y2:y0,stroke:'#8daba1','stroke-width':'1.5'});
   mk('line',{x1:x0,x2:x0,y1:y0,y2:y1,stroke:'#8daba1','stroke-width':'1.5'});
   mk('text',{x:x0-8,y:y1+4,'text-anchor':'end','font-size':'11',fill:'#5b707a'},'1');
   mk('text',{x:x0-8,y:y0+4,'text-anchor':'end','font-size':'11',fill:'#5b707a'},'0');
   mk('text',{x:x1,y:y0+18,'text-anchor':'end','font-size':'11',fill:'#5b707a'},'Iteration count k (0..18)');
   mk('text',{x:(x0+Math.max(8,winW)/2).toFixed(1),y:y1-8,'text-anchor':'middle','font-size':'11','font-weight':'700',fill:'#20515a'},`Window [0, ${Math.ceil(m)})`);
   const pts=[];
   for(let i=0;i<=120;i++){
    const kv=maxK*i/120,pv=M>0?Math.sin((2*kv+1)*theta)**2:0;
    pts.push(`${(x0+(x1-x0)*kv/maxK).toFixed(1)},${(y0-(y0-y1)*pv).toFixed(1)}`);
   }
   mk('polyline',{points:pts.join(' '),fill:'none',stroke:M>0?'#246593':'#9ab0b8','stroke-width':'2'});
   if(lastK!=null){
    const pv=M>0?Math.sin((2*lastK+1)*theta)**2:0;
    const lx=x0+(x1-x0)*Math.min(lastK,maxK)/maxK,ly=y0-(y0-y1)*pv;
    const col=found?'#2b8a3e':'#b27142';
    mk('line',{x1:lx.toFixed(1),x2:lx.toFixed(1),y1:y0,y2:ly.toFixed(1),stroke:col,'stroke-width':'2','stroke-dasharray':'3 2'});
    mk('circle',{cx:lx.toFixed(1),cy:ly.toFixed(1),r:'5.5',fill:col});
    mk('text',{x:lx.toFixed(1),y:Math.max(y1+14,ly-10).toFixed(1),'text-anchor':'middle','font-size':'11','font-weight':'700',fill:col},found?`k=${lastK} ✓`:`k=${lastK} ✗`);
   }
   box.replaceChildren(svg);
  };
  const doRound=()=>{
   if(found||halted){stop();return;}
   round++;
   const cap=Math.ceil(m);
   lastK=Math.floor(Math.random()*cap);
   queries+=lastK+1;
   const theta=M>0?Math.asin(Math.sqrt(M/N)):0;
   const pk=M>0?Math.sin((2*lastK+1)*theta)**2:0;
   if(Math.random()<pk){
    found=true;stop();
    st.textContent=`Round ${round}: sampled k = ${lastK} (p = ${(pk*100).toFixed(1)}%) → Verified f(x) = 1! Found in ${queries} total queries (√(N/M) = ${Math.round(Math.sqrt(N/M))}).`;
   }else if(M===0&&queries>=40){
    halted=true;stop();
    st.textContent=`Budget reached (${queries} queries > 2√N) with no verified mark → halt and report M = 0 (no solution).`;
   }else{
    st.textContent=`Round ${round}: sampled k = ${lastK} (p = ${(pk*100).toFixed(1)}%) → f(x) = 0 (unmarked). Expanding window m ← ${Math.min(1.3*m,16).toFixed(1)}.`;
    m=Math.min(1.3*m,16);
   }
   render();
  };
  const reset=()=>{stop();M=Number(sel?.value??1);m=1;round=0;queries=0;lastK=null;found=false;halted=false;st.textContent='Watch the shaded window [0, m) expand exponentially until a random k passes verification.';render();};
  rndBtn?.addEventListener('click',()=>{stop();doRound();});
  resetBtn?.addEventListener('click',reset);
  sel?.addEventListener('change',reset);
  playBtn?.addEventListener('click',()=>{
   if(timer){stop();return;}
   if(found||halted)reset();
   playBtn.textContent='Pause';
   timer=setInterval(doRound,850);
  });
  reset();
 });
 document.querySelectorAll('[data-lab="asymp-growth-anim"]').forEach(lab=>{
  const NS='http://www.w3.org/2000/svg';
  const playBtn=lab.querySelector('[data-play]'),stepBtn=lab.querySelector('[data-step]'),resetBtn=lab.querySelector('[data-reset]');
  const box=lab.querySelector('[data-ag-svg]'),badge=lab.querySelector('[data-ag-badge]'),st=lab.querySelector('[data-status]');
  const CURVES=[
   {name:'20n (large constant)',fn:n=>20*n,col:'#377e80'},
   {name:'n² (polynomial)',fn:n=>n*n,col:'#246593'},
   {name:'2^(n/2) (Grover)',fn:n=>Math.pow(2,n/2),col:'#d98c5f'},
   {name:'2ⁿ (exponential)',fn:n=>Math.pow(2,n),col:'#b27142'}
  ];
  let curN=1,timer=null;
  const maxN=16;
  const stop=()=>{if(timer){clearInterval(timer);timer=null;if(playBtn)playBtn.textContent='Play';}};
  const render=()=>{
   const maxVal=Math.max(100,Math.pow(2,curN));
   badge.textContent=`n = ${curN} · 2ⁿ = ${Math.pow(2,curN).toLocaleString()} · n² = ${curN*curN}`;
   st.textContent=curN<6?`At small n = ${curN}, 20n (${20*curN}) is still larger than both n² (${curN*curN}) and 2ⁿ (${Math.pow(2,curN)}).`:curN<10?`Past the crossover (n = ${curN}), 2ⁿ (${Math.pow(2,curN)}) has overtaken n² (${curN*curN}), while 20n (${20*curN}) still leads n².`:`At n = ${curN}, exponential 2ⁿ (${Math.pow(2,curN).toLocaleString()}) dwarfs 2^(n/2) (${Math.round(Math.pow(2,curN/2))}), n² (${curN*curN}), and 20n (${20*curN}).`;
   const svg=document.createElementNS(NS,'svg');
   svg.setAttribute('viewBox','0 0 680 190');
   svg.setAttribute('role','img');
   svg.setAttribute('aria-label','Animated bar comparison of asymptotic growth rates');
   const mk=(tag,attrs,txt)=>{const n=document.createElementNS(NS,tag);Object.entries(attrs).forEach(([k,v])=>n.setAttribute(k,v));if(txt!=null)n.textContent=txt;svg.append(n);return n;};
   const x0=165,x1=590;
   CURVES.forEach((c,i)=>{
    const y=26+i*40,v=c.fn(curN);
    const w=Math.max(4,(x1-x0)*Math.log10(1+v)/Math.log10(1+maxVal));
    mk('text',{x:x0-10,y:y+17,'text-anchor':'end','font-size':'12','font-weight':'600',fill:c.col},c.name);
    mk('rect',{x:x0,y:y,width:(x1-x0),height:24,rx:4,fill:'#f2f6f5'});
    mk('rect',{x:x0,y:y,width:w.toFixed(1),height:24,rx:4,fill:c.col});
    mk('text',{x:(x0+w+8).toFixed(1),y:y+16,'text-anchor':'start','font-size':'11.5','font-weight':'600',fill:'#30424a'},Math.round(v).toLocaleString());
   });
   mk('text',{x:375,y:184,'text-anchor':'middle','font-size':'11',fill:'#5b707a'},'Bar lengths shown on a logarithmic scale (log₁₀) so all four regimes stay visible together');
   box.replaceChildren(svg);
  };
  stepBtn?.addEventListener('click',()=>{stop();curN=curN<maxN?curN+1:1;render();});
  resetBtn?.addEventListener('click',()=>{stop();curN=1;render();});
  playBtn?.addEventListener('click',()=>{
   if(timer){stop();return;}
   if(curN>=maxN)curN=1;
   playBtn.textContent='Pause';
   timer=setInterval(()=>{curN++;render();if(curN>=maxN)stop();},600);
  });
  render();
 });
 document.querySelectorAll('[data-lab="hybrid-anim"]').forEach(lab=>{
  const NS='http://www.w3.org/2000/svg';
  const sel=lab.querySelector('[data-size]'),playBtn=lab.querySelector('[data-play]'),stepBtn=lab.querySelector('[data-step]'),resetBtn=lab.querySelector('[data-reset]');
  const box=lab.querySelector('[data-hyb-svg]'),badge=lab.querySelector('[data-hyb-badge]'),st=lab.querySelector('[data-status]');
  let N=64,t=0,timer=null;
  const stop=()=>{if(timer){clearInterval(timer);timer=null;if(playBtn)playBtn.textContent='Play';}};
  const render=()=>{
   const rootN=Math.sqrt(N),reqDist=(2/3-1/N)/2,avgMax=Math.min(1,2*t/rootN),needT=Math.ceil((2*N/3-1)/(4*rootN));
   const reached=avgMax>=reqDist;
   badge.textContent=`t = ${t} queries · Avg distance ≤ ${(avgMax).toFixed(2)} (need ≥ ${reqDist.toFixed(2)})`;
   st.textContent=reached?`At t = ${t} queries (BBBV threshold ≥ ${needT}), the average distance budget 2t/√N = ${avgMax.toFixed(2)} finally exceeds the distinguishability threshold ${reqDist.toFixed(2)}!`:`After t = ${t} queries on N = ${N}, Cauchy–Schwarz limits average distance to 2t/√N = ${avgMax.toFixed(2)} < ${reqDist.toFixed(2)} — no algorithm can yet identify a random marked item with probability ≥ 2/3.`;
   const svg=document.createElementNS(NS,'svg');
   svg.setAttribute('viewBox','0 0 680 180');
   svg.setAttribute('role','img');
   svg.setAttribute('aria-label','Animated BBBV hybrid distance budget vs distinguishability threshold');
   const mk=(tag,attrs,txt)=>{const n=document.createElementNS(NS,tag);Object.entries(attrs).forEach(([k,v])=>n.setAttribute(k,v));if(txt!=null)n.textContent=txt;svg.append(n);return n;};
   const x0=60,x1=630,yBar=62,barH=34;
   mk('text',{x:x0,y:26,'font-size':'12.5','font-weight':'700',fill:'#246593'},`Average state separation budget: (1/N) Σ g_w ≤ 2t/√N  (N = ${N}, √N = ${rootN})`);
   mk('rect',{x:x0,y:yBar,width:x1-x0,height:barH,rx:6,fill:'#f2f6f5',stroke:'#d5e0da'});
   const fillW=(x1-x0)*Math.min(1,avgMax/0.6);
   mk('rect',{x:x0,y:yBar,width:Math.max(4,fillW).toFixed(1),height:barH,rx:6,fill:reached?'#377e80':'#5d94b8'});
   const thrX=x0+(x1-x0)*(reqDist/0.6);
   mk('line',{x1:thrX.toFixed(1),x2:thrX.toFixed(1),y1:yBar-14,y2:yBar+barH+18,stroke:'#b27142','stroke-width':'2.2','stroke-dasharray':'5 3'});
   mk('text',{x:thrX.toFixed(1),y:yBar+barH+34,'text-anchor':'middle','font-size':'11.5','font-weight':'700',fill:'#b27142'},`Required separation ≥ ${reqDist.toFixed(2)} (for p ≥ 2/3)`);
   mk('text',{x:(x0+Math.max(4,fillW)+8).toFixed(1),y:yBar+22,'text-anchor':'start','font-size':'12','font-weight':'700',fill:reached?'#20515a':'#246593'},avgMax.toFixed(2));
   mk('text',{x:345,y:162,'text-anchor':'middle','font-size':'11.5',fill:'#5b707a'},`Per query: at most +2/√N = +${(2/rootN).toFixed(3)} · Minimum queries by BBBV: T ≥ ${needT}`);
   box.replaceChildren(svg);
  };
  const maxT=()=>Math.ceil(Math.sqrt(N)/2)+2;
  stepBtn?.addEventListener('click',()=>{stop();t=(t+1)%(maxT()+1);render();});
  resetBtn?.addEventListener('click',()=>{stop();t=0;render();});
  sel?.addEventListener('change',()=>{stop();N=Number(sel.value);t=0;render();});
  playBtn?.addEventListener('click',()=>{
   if(timer){stop();return;}
   if(t>=maxT())t=0;
   playBtn.textContent='Pause';
   timer=setInterval(()=>{t++;render();if(t>=maxT())stop();},650);
  });
  render();
 });
 document.querySelectorAll('[data-lab="asymp-quiz"]').forEach(lab=>{
  const pick=arr=>arr[Math.floor(Math.random()*arr.length)];
  const shuffle=arr=>{const c=[...arr];for(let i=c.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[c[i],c[j]]=[c[j],c[i]]}return c};
  const CASES=[
   {expr:'4n^3 + 9n^2 + 12',ans:'\\Theta(n^3)',wrongs:['\\Theta(n^2)','\\Theta(n^4)','\\Theta(2^n)'],hint:'Keep only the highest-power term and drop its constant factor.'},
   {expr:'50n\\log_2 n + 1000n',ans:'\\Theta(n\\log n)',wrongs:['\\Theta(n)','\\Theta(n^2)','\\Theta(\\log n)'],hint:'n log n grows faster than linear n, regardless of the constant 1000.'},
   {expr:'3\\cdot 2^{n/2} + 50n^4',ans:'\\Theta(2^{n/2})',wrongs:['\\Theta(n^4)','\\Theta(2^n)','\\Theta(n^4 2^{n/2})'],hint:'Any exponential 2^{εn} with ε > 0 eventually dominates every polynomial n^k.'},
   {expr:'7n^2 + 3\\sqrt{n} + 1',ans:'\\Theta(n^2)',wrongs:['\\Theta(\\sqrt{n})','\\Theta(n)','\\Theta(n^3)'],hint:'The dominant term as n → ∞ is 7n².'},
   {expr:'\\tfrac{\\pi}{4}\\sqrt{N} + 20\\log_2 N',ans:'\\Theta(\\sqrt{N})',wrongs:['\\Theta(\\log N)','\\Theta(N)','\\Theta(N\\log N)'],hint:'√N dominates log₂ N as N grows.'}
  ];
  initMathQuiz(lab,()=>{
   const c=pick(CASES),correct=`\\(${c.ans}\\)`;
   return {
    q:`Which tight asymptotic bound characterizes \\(T(n) = ${c.expr}\\)?`,
    hint:c.hint,
    correct,
    choices:shuffle([correct,...c.wrongs.map(w=>`\\(${w}\\)`)]),
    explain:`Dropping lower-order terms and constant factors leaves \\(${c.ans}\\).`
   };
  });
 });
 document.querySelectorAll('[data-lab="class-quiz"]').forEach(lab=>{
  const pick=arr=>arr[Math.floor(Math.random()*arr.length)];
  const shuffle=arr=>{const c=[...arr];for(let i=c.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[c[i],c[j]]=[c[j],c[i]]}return c};
  const QS=[
   {q:'Which chain of complexity-class inclusions is unconditionally proved?',correct:'\\(\\mathrm{P} \\subseteq \\mathrm{BPP} \\subseteq \\mathrm{BQP} \\subseteq \\mathrm{PSPACE}\\)',wrongs:['\\(\\mathrm{P} \\subseteq \\mathrm{NP} \\subseteq \\mathrm{BQP} \\subseteq \\mathrm{PSPACE}\\)','\\(\\mathrm{BQP} \\subseteq \\mathrm{BPP} \\subseteq \\mathrm{NP}\\)','\\(\\mathrm{P} \\subsetneq \\mathrm{BQP} \\subsetneq \\mathrm{PSPACE}\\)'],hint:'Reversible simulation puts BPP inside BQP, and Feynman path summation puts BQP inside PSPACE; NP ⊆ BQP is not known.',explain:'Reversible simulation gives P ⊆ BPP ⊆ BQP, and polynomial-space path summation gives BQP ⊆ PSPACE.'},
   {q:'What does the complexity class \\(\\mathrm{NP}\\) stand for?',correct:'Decision problems whose yes-instances have polynomial-time verifiable certificates',wrongs:['Problems that require non-polynomial time to solve','Problems that cannot be solved by any quantum computer','Problems with no classical randomized algorithm'],hint:'Think of checking a factor d of N in O(n²) steps.',explain:'NP stands for nondeterministic polynomial time—equivalently, decision problems with polynomial-time verifiable certificates.'},
   {q:'Why does Shor’s \\(O(n^3)\\) factoring algorithm NOT unconditionally prove \\(\\mathrm{BPP} \\neq \\mathrm{BQP}\\)?',correct:'No super-polynomial classical lower bound for factoring has been proved',wrongs:['Shor’s algorithm only works for unstructured search','Factoring is not a decision problem in NP','BQP is known to equal P'],hint:'An exponential speedup over known classical algorithms is not yet a lower bound on all classical algorithms.',explain:'Factoring is in BQP, but proving BPP ≠ BQP requires ruling out all polynomial-time classical algorithms for factoring.'},
   {q:'If a problem in \\(\\mathrm{BQP}\\) is solved with probability \\(2/3\\) per run, how is its error reduced to \\(\\le 10^{-9}\\)?',correct:'Repeat independently \\(O(\\log(1/\\epsilon))\\) times and take the majority vote',wrongs:['Run a single Grover iteration on the output','Clone the output state many times before measuring','It is impossible to reduce bounded error below 1/3'],hint:'Independent trials and majority voting shrink error exponentially in the number of runs.',explain:'Majority voting over k independent runs drives the failure probability down exponentially in k.'}
  ];
  initMathQuiz(lab,()=>{
   const c=pick(QS);
   return {q:c.q,hint:c.hint,correct:c.correct,choices:shuffle([c.correct,...c.wrongs]),explain:c.explain};
  });
 });
 document.querySelectorAll('[data-lab="bound-quiz"]').forEach(lab=>{
  const pick=arr=>arr[Math.floor(Math.random()*arr.length)];
  const shuffle=arr=>{const c=[...arr];for(let i=c.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[c[i],c[j]]=[c[j],c[i]]}return c};
  initMathQuiz(lab,()=>{
   const kind=pick(['poly','bbbv','concept']);
   if(kind==='poly'){
    const deg=pick([12,20,32,50,100]);
    const ans=deg/2;
    const correct=`\\(T \\ge ${ans}\\)`;
    return {
     q:`Suppose a Boolean function \\(F\\) has approximate degree \\(\\widetilde{\\deg}(F) = ${deg}\\). What quantum query lower bound follows immediately from the polynomial method?`,
     hint:'A T-query quantum algorithm has an acceptance polynomial of degree at most 2T, so T ≥ deg̃(F)/2.',
     correct,
     choices:shuffle([correct,`\\(T \\ge ${deg}\\)`,`\\(T \\ge ${deg*2}\\)`,`\\(T \\ge ${Math.round(Math.sqrt(deg))}\\)`]),
     explain:`Since \\(2T \\ge \\widetilde{\\deg}(F) = ${deg}\\), every bounded-error quantum algorithm needs \\(T \\ge ${ans}\\) queries.`
    };
   }
   if(kind==='bbbv'){
    const N=pick([64,256,1024,4096]);
    const r=Math.round(Math.sqrt(N));
    const ans=Math.ceil((2*N/3-1)/(4*r));
    const correct=`\\(T \\ge ${ans}\\)`;
    return {
     q:`For unstructured search over \\(N = ${N}\\) items (\\(\\sqrt{N} = ${r}\\)), what explicit minimum query count does the BBBV inequality \\(T \\ge (\\tfrac{2}{3}N - 1)/(4\\sqrt{N})\\) require?`,
     hint:`Plug N = ${N} and √N = ${r} into (2N/3 − 1) / (4√N) and round up to an integer.`,
     correct,
     choices:shuffle([correct,`\\(T \\ge ${r}\\)`,`\\(T \\ge ${Math.max(1,Math.floor(ans/2))}\\)`,`\\(T \\ge ${Math.round(Math.log2(N))}\\)`]),
     explain:`Evaluating \\((2\\cdot ${N}/3 - 1)/(4\\cdot ${r})\\) and rounding up gives \\(T \\ge ${ans}\\).`
    };
   }
   const correct='Every valid algorithm in the model requires at least that many steps';
   return {
    q:'What does proving a query lower bound \\(\\Omega(\\sqrt{N})\\) establish?',
    hint:'Compare an upper bound (one algorithm) against a lower bound (all possible algorithms).',
    correct,
    choices:shuffle([correct,'One specific algorithm takes √N steps','No faster classical algorithm has been discovered yet','The problem is uncomputable on a Turing machine']),
    explain:'A lower bound is a universal guarantee over all valid algorithms in the query model, ruling out any o(√N)-query quantum search.'
   };
  });
 });
 document.querySelectorAll('[data-lab="twolevel-decomp-demo"]').forEach(lab=>{
  const BITS=['000','001','010','011','100','101','110','111'];
  const NS='http://www.w3.org/2000/svg';
  const S2=Math.SQRT1_2;
  const pick=arr=>arr[Math.floor(Math.random()*arr.length)];
  const eye8=()=>Array.from({length:8},(_,i)=>Array.from({length:8},(_,j)=>i===j?1:0));
  const cloneM=M=>M.map(r=>[...r]);
  const applyTL=(M,a,b,G)=>{
   const R=cloneM(M);
   for(let col=0;col<8;col++){
    const va=M[a][col],vb=M[b][col];
    R[a][col]=G[0][0]*va+G[0][1]*vb;
    R[b][col]=G[1][0]*va+G[1][1]*vb;
   }
   return R;
  };
  const RADS=[
   [S2,'1/√2','\\tfrac{1}{\\sqrt{2}}'],
   [Math.sqrt(3)/2,'√3/2','\\tfrac{\\sqrt{3}}{2}'],
   [1/Math.sqrt(3),'1/√3','\\tfrac{1}{\\sqrt{3}}'],
   [1/Math.sqrt(5),'1/√5','\\tfrac{1}{\\sqrt{5}}'],
   [2/Math.sqrt(5),'2/√5','\\tfrac{2}{\\sqrt{5}}'],
   [S2/2,'1/(2√2)','\\tfrac{1}{2\\sqrt{2}}'],
   [3*S2/5,'3/(5√2)','\\tfrac{3}{5\\sqrt{2}}'],
   [4*S2/5,'4/(5√2)','\\tfrac{4}{5\\sqrt{2}}'],
   [1/Math.sqrt(6),'1/√6','\\tfrac{1}{\\sqrt{6}}'],
   [Math.sqrt(2/3),'√(2/3)','\\sqrt{\\tfrac{2}{3}}']
  ];
  const gcd=(a,b)=>b?gcd(b,a%b):a;
  const fmtVal=(x,tex)=>{
   if(Math.abs(x)<1e-8)return '0';
   const s=x<0?'-':'',ax=Math.abs(x);
   if(Math.abs(ax-1)<1e-8)return s+'1';
   for(let q=2;q<=25;q++){
    const p=Math.round(ax*q);
    if(Math.abs(ax-p/q)<1e-8){
     const g=gcd(p,q),pn=p/g,qn=q/g;
     if(qn===1)return s+pn;
     return tex?`${s}\\tfrac{${pn}}{${qn}}`:`${s}${pn}/${qn}`;
    }
   }
   for(const [v,pl,tx] of RADS){
    if(Math.abs(ax-v)<1e-7)return s+(tex?tx:pl);
   }
   return s+Number(ax.toFixed(2)).toString();
  };
  const fmtG=G=>`\\begin{pmatrix}${fmtVal(G[0][0],true)}&${fmtVal(G[0][1],true)}\\\\${fmtVal(G[1][0],true)}&${fmtVal(G[1][1],true)}\\end{pmatrix}`;
  const findNextStep=M=>{
   for(let j=0;j<8;j++){
    for(let k=j+1;k<8;k++){
     if(Math.abs(M[k][j])>1e-7){
      const p=M[j][j],q=M[k][j],r=Math.hypot(p,q);
      const G=[[p/r,q/r],[-q/r,p/r]];
      return {type:'elim',j,k,a:j,b:k,p,q,r,G};
     }
    }
    if(Math.abs(M[j][j]-1)>1e-7){
     const a=j<7?j:6,b=j<7?j+1:7;
     const G=j<7?[[-1,0],[0,1]]:[[1,0],[0,-1]];
     return {type:'phase',j,k:j,a,b,p:M[j][j],q:0,r:1,G};
    }
   }
   return null;
  };
  const computeTrace=U=>{
   const mats=[cloneM(U)],steps=[];
   let M=cloneM(U);
   while(steps.length<20){
    const st=findNextStep(M);
    if(!st)break;
    steps.push(st);
    M=applyTL(M,st.a,st.b,st.G);
    mats.push(cloneM(M));
   }
   return {mats,steps};
  };
  const BLOCKS=[
   [[S2,S2],[S2,-S2]],
   [[S2,-S2],[S2,S2]],
   [[0.6,0.8],[-0.8,0.6]],
   [[0.8,-0.6],[0.6,0.8]],
   [[0,1],[1,0]]
  ];
  const makeRandomU=()=>{
   for(let tries=0;tries<80;tries++){
    let U=eye8();
    const usedPairs=[];
    const kCount=pick([3,3,4]);
    for(let t=0;t<kCount;t++){
     const a=t===0?pick([0,1]):Math.floor(Math.random()*7);
     const b=a+1+Math.floor(Math.random()*(7-a));
     const key=`${a}-${b}`;
     if(usedPairs.includes(key))continue;
     usedPairs.push(key);
     U=applyTL(U,a,b,pick(BLOCKS));
    }
    const {steps}=computeTrace(U);
    if(steps.length>=3&&steps.length<=5)return U;
   }
   let U=eye8();
   U=applyTL(U,0,3,[[0.6,0.8],[-0.8,0.6]]);
   U=applyTL(U,1,5,[[S2,S2],[S2,-S2]]);
   U=applyTL(U,2,7,[[0,1],[1,0]]);
   return U;
  };
  const matEl=lab.querySelector('[data-matrix]');
  const eqEl=lab.querySelector('[data-eq]');
  const circEl=lab.querySelector('[data-circuit]');
  const promptEl=lab.querySelector('[data-prompt]');
  const scoreEl=lab.querySelector('[data-score]');
  const prevBtn=lab.querySelector('[data-prev]');
  const nextBtn=lab.querySelector('[data-next]');
  const resetBtn=lab.querySelector('[data-reset]');
  const randBtn=lab.querySelector('[data-random]');
  let trace=null,stepIdx=0;
  const renderMatrix=(M,step)=>{
   let html='<table class="tl-mat"><thead><tr><th></th>';
   for(let c=0;c<8;c++)html+=`<th>${BITS[c]}</th>`;
   html+='</tr></thead><tbody>';
   const clearedCols=step?step.j:8;
   for(let r=0;r<8;r++){
    html+=`<tr><th>${BITS[r]}</th>`;
    for(let c=0;c<8;c++){
     const v=M[r][c],txt=fmtVal(v,false);
     let cls='';
     if(step&&step.type==='elim'&&r===step.j&&c===step.j)cls='tl-pivot';
     else if(step&&step.type==='elim'&&r===step.k&&c===step.j)cls='tl-target';
     else if(step&&step.type==='phase'&&r===step.j&&c===step.j)cls='tl-target';
     else if(r<clearedCols&&c<clearedCols&&r===c)cls='tl-done';
     else if(Math.abs(v)<1e-8)cls='tl-zero';
     html+=`<td class="${cls}">${txt}</td>`;
    }
    html+='</tr>';
   }
   html+='</tbody></table>';
   matEl.innerHTML=html;
  };
  const renderCircuit=(steps,done)=>{
   const items=[];
   if(!done)items.push({label:'M',sub:'\\text{remaining}',dashed:true});
   for(let i=steps.length-1;i>=0;i--){
    const s=steps[i];
    items.push({label:`T_${i+1}^\\dagger`,sub:`\\{${BITS[s.a]},${BITS[s.b]}\\}`,dashed:false});
   }
   const gap=78,startX=76,endPad=66;
   const W=Math.max(380,startX+items.length*gap+endPad);
   const H=146,ys=[28,60,92];
   const svg=document.createElementNS(NS,'svg');
   svg.setAttribute('viewBox',`0 0 ${W} ${H}`);
   svg.setAttribute('width',String(W));
   svg.setAttribute('height',String(H));
   svg.setAttribute('role','img');
   svg.setAttribute('aria-label',done?'Completed three-qubit circuit for U in terms of two-level unitaries':'Partial three-qubit circuit for U in terms of two-level unitaries');
   const el=(tag,attrs,text)=>{
    const n=document.createElementNS(NS,tag);
    Object.entries(attrs).forEach(([k,v])=>n.setAttribute(k,v));
    if(text!=null)n.textContent=text;
    svg.append(n);
    return n;
   };
   const wireStart=52,wireEnd=W-50;
   ys.forEach((y,idx)=>{
    el('path',{class:'circuit-wire',d:`M${wireStart} ${y}H${wireEnd}`});
    el('text',{'data-tex':`q_${idx+1}`,x:wireStart-8,y:y+4,'text-anchor':'end'},`q${idx+1}`);
   });
   el('text',{'data-tex':'\\ket{\\psi}',x:wireStart-28,y:64,'text-anchor':'end'},'|ψ⟩');
   el('text',{'data-tex':'U\\ket{\\psi}',x:wireEnd+6,y:64,'text-anchor':'start'},'U|ψ⟩');
   items.forEach((it,idx)=>{
    const cx=startX+idx*gap+28;
    const bw=52,bx=cx-bw/2;
    el('rect',{
     x:bx,y:15,width:bw,height:90,rx:5,
     fill:it.dashed?'#fbf2eb':'#eaf1f7',
     stroke:it.dashed?'#b27142':'#246593',
     'stroke-width':'1.6',
     ...(it.dashed?{'stroke-dasharray':'5 3'}:{})
    });
    el('text',{'data-tex':it.label,x:cx,y:64,'text-anchor':'middle',fill:it.dashed?'#9a5424':'#1b4f78'},it.label);
    el('text',{'data-tex':it.sub,x:cx,y:126,'text-anchor':'middle',fill:it.dashed?'#b27142':'#377e80'},it.sub);
   });
   circEl.replaceChildren(svg);
   typesetSvg(svg);
  };
  const renderEquation=(steps,done)=>{
   if(!steps.length){
    math(eqEl,'Current factorization: \\(U = M\\) (click <strong>Next step</strong> to peel off the first two-level unitary).');
    return;
   }
   const prod=steps.map((_,i)=>`T_${i+1}^{\\dagger}`).join(' ');
   if(done){
    const detail=steps.map((s,i)=>`T_${i+1}^{\\dagger}\\text{ on }\\{${BITS[s.a]},${BITS[s.b]}\\}`).join(',\\; ');
    math(eqEl,`Complete factorization: \\(U = ${prod}\\) — ${steps.length} two-level unitaries: \\(${detail}\\).`);
   }else{
    math(eqEl,`Current factorization: \\(U = ${prod} M\\) — in circuit time, left to right: \\(M\\), then \\(${steps.map((_,i)=>`T_${i+1}^{\\dagger}`).reverse().join(',\\,')}\\).`);
   }
  };
  const render=()=>{
   const {mats,steps}=trace;
   const curM=mats[stepIdx];
   const applied=steps.slice(0,stepIdx);
   const nextStep=stepIdx<steps.length?steps[stepIdx]:null;
   const done=!nextStep;
   renderMatrix(curM,nextStep);
   renderEquation(applied,done);
   renderCircuit(applied,done);
   if(prevBtn)prevBtn.disabled=stepIdx===0;
   if(nextBtn)nextBtn.disabled=done;
   if(done){
    scoreEl.textContent=`Done (${steps.length} of ${steps.length} steps)`;
    math(promptEl,`<strong>Reduction complete!</strong> After ${steps.length} two-level steps, \\(M = I_8\\), so \\(U = ${steps.map((_,i)=>`T_${i+1}^{\\dagger}`).join(' ')}\\). In the circuit above, the gates act left to right (reversing the matrix product order).`);
   }else{
    scoreEl.textContent=`Step ${stepIdx+1} of ${steps.length}`;
    if(nextStep.type==='elim'){
     math(promptEl,`<strong>Next step (${stepIdx+1} of ${steps.length}):</strong> Clear \\(q = ${fmtVal(nextStep.q,true)}\\) in row \\(\\ket{${BITS[nextStep.k]}}\\), column \\(\\ket{${BITS[nextStep.j]}}\\) against pivot \\(p = ${fmtVal(nextStep.p,true)}\\) (\\(r = \\sqrt{|p|^2+|q|^2} = ${fmtVal(nextStep.r,true)}\\)) by left-multiplying by \\(T_{${stepIdx+1}} = ${fmtG(nextStep.G)}\\) on \\(\\{\\ket{${BITS[nextStep.a]}},\\ket{${BITS[nextStep.b]}}\\}\\)`);
    }else{
     math(promptEl,`<strong>Next step (${stepIdx+1} of ${steps.length}):</strong> Column \\(\\ket{${BITS[nextStep.j]}}\\) is already zero below the diagonal with diagonal entry \\(-1\\). Left-multiply by the diagonal two-level phase gate \\(T_{${stepIdx+1}} = ${fmtG(nextStep.G)}\\) on \\(\\{\\ket{${BITS[nextStep.a]}},\\ket{${BITS[nextStep.b]}}\\}\\) to set entry \\((\\ket{${BITS[nextStep.j]}},\\ket{${BITS[nextStep.j]}})\\) to \\(+1\\).`);
    }
   }
  };
  const startNew=()=>{trace=computeTrace(makeRandomU());stepIdx=0;render();};
  prevBtn?.addEventListener('click',()=>{if(stepIdx>0){stepIdx--;render();}});
  nextBtn?.addEventListener('click',()=>{if(trace&&stepIdx<trace.steps.length){stepIdx++;render();}});
  resetBtn?.addEventListener('click',()=>{stepIdx=0;render();});
  randBtn?.addEventListener('click',startNew);
  startNew();
 });
 /* Animated figures. Each replaces a static drawing that stays in the page, hidden,
    for readers without scripting. Every frame is redrawn from the figure's state. */
 const gcd=(a,b)=>b?gcd(b,a%b):a;
 const still=()=>matchMedia('(prefers-reduced-motion: reduce)').matches;
 function node(parent,tag,attrs={},text){const e=document.createElementNS(NS,tag);for(const k in attrs)e.setAttribute(k,attrs[k]);if(text!=null)e.textContent=text;parent.append(e);return e}
 function label(parent,x,y,text,attrs={}){return node(parent,'text',{x,y,'text-anchor':'middle',...attrs},text)}
 function arrow(parent,x1,y1,x2,y2,tint,width=2.5){const g=node(parent,'g',{class:tint}),dx=x2-x1,dy=y2-y1,l=Math.hypot(dx,dy);if(l<1)return g;const ux=dx/l,uy=dy/l,h=Math.min(11,l*.5);node(g,'path',{d:`M${x1} ${y1}L${x2-ux*h*.7} ${y2-uy*h*.7}`,class:'lf-line',style:`stroke-width:${width}`});node(g,'path',{d:`M${x2} ${y2}L${x2-h*ux+h*.42*uy} ${y2-h*uy-h*.42*ux}L${x2-h*ux-h*.42*uy} ${y2-h*uy+h*.42*ux}Z`,class:'lf-head'});return g}
 // Ease from 0 to 1 over ms, calling step(t); jump to the end when motion is reduced.
 function tween(ms,step,done){if(still()){step(1);done?.();return()=>{}}let start,id;const frame=now=>{start??=now;const t=Math.min(1,(now-start)/ms);step(t*t*(3-2*t));if(t<1)id=requestAnimationFrame(frame);else done?.()};id=requestAnimationFrame(frame);return()=>cancelAnimationFrame(id)}
 // Show the live controls and drawing in place of the static fallback.
 function stage(lab,width,height,name){lab.querySelector('.lab-fallback').hidden=true;lab.querySelectorAll('[data-live]').forEach(e=>e.hidden=false);return node(lab.querySelector('[data-stage]'),'svg',{viewBox:`0 0 ${width} ${height}`,role:'img','aria-label':name})}
 // A Run button that calls tick() at a steady pace until tick() returns false.
 function runner(button,tick,ms){let timer=null;const stop=()=>{clearInterval(timer);timer=null;button.textContent='Run';button.setAttribute('aria-pressed','false')};button.onclick=()=>{if(timer)return stop();if(!tick())return;button.textContent='Pause';button.setAttribute('aria-pressed','true');timer=setInterval(()=>{if(!tick())stop()},still()?2*ms:ms)};document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});return stop}
 // Exact fractions for the dyadic weights used in the path figures.
 const frac=x=>{if(Math.abs(x)<1e-12)return'0';for(const d of [1,2,4,8,16,32]){const n=Math.round(x*d);if(Math.abs(n/d-x)<1e-9)return d===1?String(n):`${n}/${d}`}return fmt(x)};
 const minus=s=>s.replace(/-/g,'−');
 function bar(parent,x,y,width,p){node(parent,'rect',{x,y,width,height:14,rx:2,class:'lf-track'});node(parent,'rect',{x,y,width:width*p,height:14,rx:2,class:'lf-bar'})}

 document.querySelectorAll('[data-lab="euclid"]').forEach(lab=>{
  const [first,second]=lab.querySelectorAll('[data-entry]'),next=lab.querySelector('[data-next]'),row=46,top=58;
  const svg=stage(lab,530,top+row,'Euclid’s algorithm as a sequence of pairs');
  const read=input=>Math.max(0,Math.min(9999,Math.floor(Number(input.value)||0)));
  let pairs=[],shown=0;
  function draw(){
   const g=pairs.at(-1)[0],b0=Math.max(1,pairs[0][1]),last=pairs.length-1,[a,b]=pairs[shown];
   svg.setAttribute('viewBox',`0 0 530 ${top+pairs.length*row-14}`);svg.replaceChildren();
   [['pair (a, b)',80],['a = q·b + r',235],['gcd',360],['second entry',445]].forEach(([t,x])=>label(svg,x,22,t,{class:'lf-caption'}));
   pairs.slice(0,shown+1).forEach(([a,b],t)=>{
    const y=top+t*row,g2=node(svg,'g',t&&t===shown?{class:'lf-new'}:{});
    if(t)arrow(g2,80,y-row+16,80,y-16,'c-axis',1.6);
    node(g2,'rect',{x:20,y:y-15,width:120,height:30,rx:15,class:'lf-node'+(t===shown?' current':'')});
    label(g2,80,y+5,`(${a}, ${b})`);
    label(g2,235,y+5,b?`${a} = ${Math.floor(a/b)}·${b} + ${a%b}`:`b = 0: return ${a}`);
    label(g2,360,y+5,String(g),{class:'tint c-teal'});
    node(g2,'rect',{x:395,y:y-7,width:100*b/b0,height:14,rx:2,class:'lf-bar'});
    node(g2,'text',{x:401+100*b/b0,y:y+5},String(b));
   });
   lab.querySelector('[data-state]').textContent=!g?'gcd(0, 0) is not defined. Choose at least one positive entry.':shown===last?`Halted at (${g}, 0) after ${last} step${last===1?'':'s'}. The algorithm returns ${g}.`:`Step ${shown}: the pair is (${a}, ${b}). The gcd is still ${g}; the second entry has fallen from ${pairs[0][1]} to ${b}.`;
   next.disabled=shown===last;lab.dataset.result=shown===last&&g?String(g):'';lab.dataset.steps=String(shown);
  }
  const stop=runner(lab.querySelector('[data-run]'),()=>{const last=pairs.length-1;if(shown>=last){shown=0;draw();return true}shown++;draw();return shown<last},800);
  function reset(){stop();pairs=[[read(first),read(second)]];while(pairs.at(-1)[1]>0){const [a,b]=pairs.at(-1);pairs.push([b,a%b])}shown=0;draw()}
  next.onclick=()=>{stop();shown=Math.min(shown+1,pairs.length-1);draw()};
  first.onchange=second.onchange=lab.querySelector('[data-reset]').onclick=reset;reset();
 });

 document.querySelectorAll('[data-lab="turing"]').forEach(lab=>{
  const next=lab.querySelector('[data-next]'),W=600,R=28,svg=stage(lab,W,360,'A Turing machine: its tape and its control drawn as a state diagram');
  const int=(lo,hi)=>lo+Math.floor(Math.random()*(hi-lo+1)),pick=xs=>xs[int(0,xs.length-1)],word=(n,abc)=>Array.from({length:n},()=>pick(abc)).join(''),yes=ok=>ok?'accept':'reject',rev=w=>[...w].reverse().join('');
  const sym=s=>s==='_'?'□':s;
  // Problem families. Each call draws fresh parameters and input; rules are [state, read, write, move, next].
  const example=()=>({name:'Scan a block of ones',question:'Move right over the block of ones and halt at the first blank.',input:'111',halts:['halt'],rules:[['scan','1','1','R','scan'],['scan','_','_','S','halt']],check:(w,out)=>out===w});
  const families=[
   ()=>{const m=int(2,3),p=word(m,'01'),ids=[...Array(m).keys()].map(i=>i?'saw '+p.slice(0,i):'start'),rules=[];
    const fit=s=>{for(let k=Math.min(s.length,m);k>0;k--)if(s.endsWith(p.slice(0,k)))return k;return 0};
    ids.forEach((q,i)=>{for(const c of '01'){const k=fit(p.slice(0,i)+c);rules.push([q,c,c,'R',k===m?'accept':ids[k]])}rules.push([q,'_','_','S','reject'])});
    let w=word(int(5,8),'01');if(Math.random()<.5&&!w.includes(p)){const i=int(0,w.length-m);w=w.slice(0,i)+p+w.slice(i+m)}
    return{name:'Pattern search',question:`Does ${w} contain ${p}? The state “saw x” means the last symbols read match the beginning x of the pattern.`,input:w,halts:['accept','reject'],rules,check:(w,out,s)=>s===yes(w.includes(p))}},
   ()=>{const k=int(3,4),ids=[...Array(k).keys()].map(i=>'rem '+i),rules=[];
    ids.forEach((q,i)=>{for(const b of '01')rules.push([q,b,b,'R',ids[(2*i+Number(b))%k]]);rules.push([q,'_','_','S',i?'reject':'accept'])});
    const w=Math.random()<.5?(k*int(2,40)).toString(2):'1'+word(int(2,6),'01');
    return{name:`Divisibility by ${k}`,question:`Is ${w} (${parseInt(w,2)} in decimal) divisible by ${k}? The state “rem r” holds the remainder of the digits read so far: reading digit d turns r into 2r + d, reduced modulo ${k}.`,input:w,halts:['accept','reject'],rules,check:(w,out,s)=>s===yes(parseInt(w,2)%k===0)}},
   ()=>{const half=word(int(1,3),'ab'),w=Math.random()<.5?half+(Math.random()<.5?word(1,'ab'):'')+rev(half):word(int(2,6),'ab');
    const rules=[['start','a','_','R','have a'],['start','b','_','R','have b'],['start','_','_','S','accept']];
    for(const [c,d] of [['a','b'],['b','a']])rules.push([`have ${c}`,'a','a','R',`have ${c}`],[`have ${c}`,'b','b','R',`have ${c}`],[`have ${c}`,'_','_','L',`check ${c}`],[`check ${c}`,c,'_','L','back'],[`check ${c}`,d,d,'S','reject'],[`check ${c}`,'_','_','S','accept']);
    rules.push(['back','a','a','L','back'],['back','b','b','L','back'],['back','_','_','R','start']);
    return{name:'Palindromes',question:`Is ${w} a palindrome? The machine erases the first symbol, remembers it in its state, runs to the end, and compares it with the last symbol.`,input:w,halts:['accept','reject'],rules,check:(w,out,s)=>s===yes(w===rev(w))}},
   ()=>{const n=int(1,3),w=pick(['a'.repeat(n)+'b'.repeat(n),'a'.repeat(n)+'b'.repeat(n),'a'.repeat(n)+'b'.repeat(n+1),'a'.repeat(n+1)+'b'.repeat(n),'ab'.repeat(n+1),'b'+'a'.repeat(n)+'b']);
    const rules=[['mark a','a','X','R','find b'],['mark a','Y','Y','R','verify'],['mark a','b','b','S','reject'],['mark a','_','_','S','reject'],
     ['find b','a','a','R','find b'],['find b','Y','Y','R','find b'],['find b','b','Y','L','return'],['find b','_','_','S','reject'],
     ['return','a','a','L','return'],['return','Y','Y','L','return'],['return','X','X','R','mark a'],
     ['verify','Y','Y','R','verify'],['verify','_','_','S','accept'],['verify','a','a','S','reject'],['verify','b','b','S','reject']];
    return{name:'Matching counts',question:`Is ${w} a block of a’s followed by equally many b’s? Each round marks one a as X and one b as Y.`,input:w,halts:['accept','reject'],rules,check:(w,out,s)=>s===yes(/^a+b+$/.test(w)&&2*w.indexOf('b')===w.length)}},
   ()=>{let w='';if(Math.random()<.5){const n=int(1,3);let open=0,opened=0;while(w.length<2*n){if(opened<n&&(!open||Math.random()<.5)){w+='(';open++;opened++}else{w+=')';open--}}}else w=word(pick([2,3,4,5,6]),'()');
    const rules=[['right','(','(','R','right'],['right','X','X','R','right'],['right',')','X','L','left'],['right','_','_','L','check'],
     ['left','(','X','R','right'],['left','X','X','L','left'],['left','_','_','S','reject'],
     ['check','X','X','L','check'],['check','(','(','S','reject'],['check','_','_','S','accept']];
    const balanced=w=>{let d=0;for(const c of w){d+=c==='('?1:-1;if(d<0)return false}return d===0};
    return{name:'Balanced parentheses',question:`Are the parentheses in ${w} balanced? Each ) is crossed out together with the nearest uncrossed ( to its left.`,input:w,halts:['accept','reject'],rules,check:(w,out,s)=>s===yes(balanced(w))}},
   ()=>{const n=int(1,3),w='1'.repeat(n)+'#';
    const rules=[['mark','1','X','R','skip'],['mark','#','#','L','restore'],['skip','1','1','R','skip'],['skip','#','#','R','to end'],
     ['to end','1','1','R','to end'],['to end','_','1','L','back'],['back','1','1','L','back'],['back','#','#','L','seek X'],
     ['seek X','1','1','L','seek X'],['seek X','X','X','R','mark'],['restore','X','1','L','restore'],['restore','_','_','R','halt']];
    return{name:'Copying',question:`Copy the block of ${n} one${n>1?'s':''} to the right of #. Each 1 is marked X while its copy is written, then the marks are restored.`,input:w,halts:['halt'],rules,check:(w,out)=>out===w+'1'.repeat(n)}},
   ()=>{const w='1'+word(int(1,4),'01')+(Math.random()<.5?'11':'');
    const rules=[['right','0','0','R','right'],['right','1','1','R','right'],['right','_','_','L','carry'],['carry','1','0','L','carry'],['carry','0','1','S','halt'],['carry','_','1','S','halt']];
    return{name:'Binary increment',question:`What is ${w} + 1 in binary? (${w} is ${parseInt(w,2)} in decimal.) The machine finds the last digit, then carries to the left.`,input:w,halts:['halt'],rules,check:(w,out)=>parseInt(out,2)===parseInt(w,2)+1}},
   ()=>{const a=int(1,3),b=int(1,3),w='1'.repeat(a)+'+'+'1'.repeat(b);
    const rules=[['first','1','1','R','first'],['first','+','1','R','second'],['second','1','1','R','second'],['second','_','_','L','last'],['last','1','_','S','halt']];
    return{name:'Unary addition',question:`Compute ${a} + ${b}, written in unary as ${w}. The machine replaces + by 1 and erases the last 1.`,input:w,halts:['halt'],rules,check:(w,out)=>out==='1'.repeat(a+b)}},
  ];
  const lines=rules=>rules.length>1&&rules.every(r=>r[1]===r[2]&&r[3]===rules[0][3])?[`${rules.map(r=>sym(r[1])).join(', ')} → same, ${rules[0][3]}`]:rules.map(r=>`${sym(r[1])} → ${sym(r[2])}, ${r[3]}`);
  // Geometry of every arrow and its label for given state positions. Labels sit on their arrows.
  function geometry(m,at){
   const groups=new Map;m.rules.forEach(r=>{const k=r[0]+'|'+r[4];groups.set(k,[...(groups.get(k)||[]),r])});
   return[...groups].map(([k,rules])=>{
    const [from,to]=k.split('|'),[x1,y1,side]=at[from],[x2,y2]=at[to],texts=lines(rules),w=Math.max(...texts.map(t=>t.length))*7+10,h=texts.length*16;
    if(from===to)return{from,to,rules,texts,loop:side,label:{x:x1,y:y1+side*(R+54+h/2),w,h}};
    const dx=x2-x1,dy=y2-y1,l=Math.hypot(dx,dy),ux=dx/l,uy=dy/l,nx=uy,ny=-ux,bend=groups.has(to+'|'+from)?24:0;
    return{from,to,rules,texts,ux,uy,nx,ny,bend,l,label:{x:(x1+x2)/2+nx*bend*1.2,y:(y1+y2)/2+ny*bend*1.2,w,h}};
   });
  }
  // Place states on a grid, searching for positions where arrows avoid other states and labels do not collide.
  function arrange(m){
   const ids=[...new Set(m.rules.flatMap(r=>[r[0],r[4]]))],start=m.rules[0][0],loops=new Set(m.rules.filter(r=>r[0]===r[4]).map(r=>r[0]));
   const cols=5,rows=3,X=c=>70+c*115,Y=r=>190+r*125;
   const gap=([x,y],[x1,y1],[x2,y2])=>{const dx=x2-x1,dy=y2-y1,t=Math.max(0,Math.min(1,((x-x1)*dx+(y-y1)*dy)/(dx*dx+dy*dy)));return Math.hypot(x-x1-t*dx,y-y1-t*dy)};
   const cross=(a,b,c,d)=>{const o=(p,q,r)=>Math.sign((q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0]));return o(a,b,c)*o(a,b,d)<0&&o(c,d,a)*o(c,d,b)<0};
   const overlap=(a,b,pad=4)=>Math.abs(a.x-b.x)<(a.w+b.w)/2+pad&&Math.abs(a.y-b.y)<(a.h+b.h)/2+pad;
   const place=pos=>{const bottom=Math.max(...ids.map(q=>pos[q][1]));return Object.fromEntries(ids.map(q=>[q,[X(pos[q][0]),Y(pos[q][1]),pos[q][1]===0?-1:1]]))};
   function cost(pos){
    const bottom=Math.max(...ids.map(q=>pos[q][1])),at=place(pos),edges=geometry(m,at);let c=bottom*40+(pos[start][0]?400:0)+(ids.some(q=>q!==start&&pos[q][0]===0&&pos[q][1]===pos[start][1])?400:0);
    ids.forEach(q=>{if(loops.has(q)&&pos[q][1]&&pos[q][1]!==bottom)c+=600;if(m.halts.includes(q))c+=(cols-1-pos[q][0])*3});
    const straight=edges.filter(e=>!e.loop);
    straight.forEach(e=>{const p=at[e.from],q=at[e.to];c+=e.l/25+(e.l>260?150:0);ids.forEach(o=>{if(o!==e.from&&o!==e.to&&gap(at[o],p,q)<R+18)c+=500})});
    straight.forEach((s,i)=>straight.slice(i+1).forEach(t=>{if(![t.from,t.to].some(x=>x===s.from||x===s.to)&&cross(at[s.from],at[s.to],at[t.from],at[t.to]))c+=40}));
    const boxes=edges.map(e=>e.label),nodes=ids.map(q=>({x:at[q][0],y:at[q][1],w:2*R,h:2*R}));
    boxes.forEach((b,i)=>{boxes.slice(i+1).forEach(o=>{if(overlap(b,o))c+=120});nodes.forEach(n=>{if(overlap(b,n,2))c+=250})});
    return c}
   let best,bestCost=Infinity;
   for(let restart=0;restart<(ids.length>6?16:8);restart++){
    const free=[...Array(cols*rows).keys()].sort(()=>Math.random()-.5);let pos=Object.fromEntries(ids.map((q,i)=>[q,[free[i]%cols,Math.floor(free[i]/cols)]])),c=cost(pos);
    for(let it=0;it<1200;it++){const q=pick(ids),slot=[int(0,cols-1),int(0,rows-1)],other=ids.find(o=>pos[o][0]===slot[0]&&pos[o][1]===slot[1]),trial={...pos,[q]:slot};if(other)trial[other]=pos[q];const tc=cost(trial);if(tc<=c){pos=trial;c=tc}}
    if(c<bestCost){best=pos;bestCost=c}
   }
   const at=place(best),xs=ids.map(q=>at[q][0]),shift=(W-Math.max(...xs)-Math.min(...xs))/2;ids.forEach(q=>at[q][0]+=shift);
   const edges=geometry(m,at),height=Math.max(...ids.map(q=>at[q][1]+R),...edges.map(e=>e.label.y+e.label.h/2))+16;
   return{at,edges,height};
  }
  let machine,layout,input,tape,head,at,state,steps,rule,visited,offset,cancel=()=>{};
  function curve(x0,y0,x1,y1,x2,y2,x3,y3,tint,width){const g=node(svg,'g',{class:tint});node(g,'path',{d:`M${x0} ${y0}C${x1} ${y1} ${x2} ${y2} ${x3} ${y3}`,class:'lf-line',style:`stroke-width:${width}`});const dx=x3-x2,dy=y3-y2,l=Math.hypot(dx,dy),ux=dx/l,uy=dy/l,h=10;node(g,'path',{d:`M${x3} ${y3}L${x3-h*ux+h*.42*uy} ${y3-h*uy-h*.42*ux}L${x3-h*ux-h*.42*uy} ${y3-h*uy+h*.42*ux}Z`,class:'lf-head'})}
  function diagram(){
   const pos=layout.at,[sx,sy]=pos[machine.rules[0][0]];arrow(svg,sx-R-34,sy,sx-R-2,sy,'c-axis',1.6);
   layout.edges.forEach(e=>{
    const [x1,y1]=pos[e.from],[x2,y2]=pos[e.to],used=e.rules.includes(rule),tint=used?'c-neg':'c-state',w=used?2.8:1.5,s=e.loop;
    if(s)curve(x1-14,y1+s*(R-4),x1-46,y1+s*(R+60),x1+46,y1+s*(R+60),x1+14,y1+s*(R-4),tint,w);
    else if(e.bend){const {ux,uy,nx,ny,bend,l}=e,mx=(x1+x2)/2+nx*bend*1.6,my=(y1+y2)/2+ny*bend*1.6;curve(x1+ux*R+nx*10,y1+uy*R+ny*10,mx-ux*l/4,my-uy*l/4,mx+ux*l/4,my+uy*l/4,x2-ux*R+nx*10,y2-uy*R+ny*10,tint,w)}
    else arrow(svg,x1+e.ux*R,y1+e.uy*R,x2-e.ux*(R+2),y2-e.uy*(R+2),tint,w);
   });
   layout.edges.forEach(e=>{const {x,y,w,h}=e.label,used=e.rules.includes(rule);node(svg,'rect',{x:x-w/2,y:y-h/2,width:w,height:h,rx:3,class:'lf-tag'+(used?' used':'')});e.texts.forEach((t,i)=>label(svg,x,y-h/2+12+i*16,t,{class:'lf-caption'+(used?' tint c-neg':'')}))});
   Object.entries(pos).forEach(([q,[x,y]])=>{node(svg,'circle',{cx:x,cy:y,r:R,class:'lf-node'+(q===state?' current':'')});if(machine.halts.includes(q))node(svg,'circle',{cx:x,cy:y,r:R-5,class:'lf-node'+(q===state?' current':'')});label(svg,x,y+4,q,{style:'font-size:12px'})});
  }
  function draw(){
   const w=40,x0=(W-tape.length*w)/2,hx=x0+at*w+w/2;svg.replaceChildren();svg.setAttribute('viewBox',`0 0 ${W} ${layout.height}`);
   tape.forEach((s,i)=>{node(svg,'rect',{x:x0+i*w,y:14,width:w,height:w,class:'lf-cell'+(visited.has(i-offset)?' visited':'')});label(svg,x0+i*w+w/2,40,s==='_'?'':s)});
   node(svg,'path',{d:`M${hx} 60l-8 13h16z`,class:'lf-pointer'});
   diagram();
   const halted=machine.halts.includes(state),out=tape.join('').replace(/^_+|_+$/g,''),config=tape.map((s,i)=>i===head?`[${sym(s)}]`:sym(s)).join(' '),decides=machine.halts.includes('accept');
   lab.querySelector('[data-encoding]').textContent='The same rules as data: '+machine.rules.map(r=>r.join(',')).join(';');
   lab.querySelector('[data-status]').textContent=`${machine.name}. ${machine.question}`;
   lab.querySelector('[data-state]').textContent=halted?`Halted in state ${state} after ${steps} step${steps===1?'':'s'}. `+(decides?`The answer is ${state==='accept'?'yes':'no'}.`:`The tape now reads ${out||'(blank)'}.`):`Step ${steps}. State ${state}, reading ${sym(tape[head])}. Tape: ${config}`;
   next.disabled=halted;lab.dataset.steps=String(steps);lab.dataset.halted=String(halted);lab.dataset.correct=halted?String(machine.check(input,out,state)):'';
  }
  function step(){
   if(machine.halts.includes(state))return false;
   rule=machine.rules.find(r=>r[0]===state&&r[1]===tape[head]);tape[head]=rule[2];state=rule[4];steps++;
   const move=rule[3]==='R'?1:rule[3]==='L'?-1:0;
   if(head+move<0){tape.unshift('_');head++;offset++}if(head+move>=tape.length)tape.push('_');
   const from=head;head+=move;visited.add(head-offset);at=from;
   cancel=move?tween(300,t=>{at=from+move*t;draw()}):()=>{};if(!move)at=head;draw();
   return !machine.halts.includes(state);
  }
  function restart(){stop();cancel();input=machine.input;tape=['_',...input,'_'];head=at=1;offset=0;state=machine.rules[0][0];steps=0;rule=null;visited=new Set([1]);draw()}
  function load(m){machine=m;layout=arrange(m);restart()}
  const stop=runner(lab.querySelector('[data-run]'),()=>{if(machine.halts.includes(state)){restart();return true}return step()},550);
  let last=-1;
  next.onclick=()=>{stop();step()};
  lab.querySelector('[data-reset]').onclick=restart;
  lab.querySelector('[data-new]').onclick=()=>{let i;do i=int(0,families.length-1);while(i===last);last=i;load(families[i]())};
  lab.querySelector('[data-example]').onclick=()=>{last=-1;load(example())};
  load(example());
 });

 document.querySelectorAll('[data-lab="cancel"]').forEach(lab=>{
  const slider=lab.querySelector('[data-weight]'),both=lab.querySelector('[data-second]'),svg=stage(lab,520,352,'Two paths from i to k and their signed contributions');
  const at={i:[50,115],j1:[230,45],j2:[230,185],k:[410,115]},X=v=>40+(v+.5)/1.5*440;
  function edge(u,v,text,amount,tint,dashed,dim){const [x1,y1]=at[u],[x2,y2]=at[v],l=Math.hypot(x2-x1,y2-y1),ux=(x2-x1)/l,uy=(y2-y1)/l,g=arrow(svg,x1+24*ux,y1+24*uy,x2-26*ux,y2-26*uy,tint,1.5+14*Math.abs(amount));if(dashed)g.classList.add('lf-dash');if(dim)g.classList.add('lf-dim');const mx=(x1+x2)/2-230,my=(y1+y2)/2-115,m=Math.hypot(mx,my);label(svg,230+mx*(1+30/m),115+my*(1+30/m)+5,text,{class:dim?'lf-dim':''})}
  function draw(){
   const a=.5,b=.5,c=.5,d=Number(slider.value)/8,on=both.checked,p1=c*a,p2=on?d*b:0,total=p1+p2,tint=d<0?'c-neg':'c-teal';
   svg.replaceChildren();
   edge('i','j1','a = 1/2',p1,'c-teal');edge('j1','k','c = 1/2',p1,'c-teal');
   edge('i','j2','b = 1/2',on?d*b:0,tint,d<0,!on);edge('j2','k',minus(`d = ${frac(d)}`),on?d*b:0,tint,d<0,!on);
   [['i','i'],['j1','j₁'],['j2','j₂'],['k','k']].forEach(([id,name])=>{node(svg,'circle',{cx:at[id][0],cy:at[id][1],r:23,class:'lf-node'+(id==='j2'&&!on?' lf-dim':'')});label(svg,at[id][0],at[id][1]+6,name)});
   node(svg,'path',{d:`M${X(-.5)} 310H${X(1)}`,class:'lf-thin c-axis'});
   [-.5,-.25,0,.25,.5,.75,1].forEach(v=>{node(svg,'path',{d:`M${X(v)} 304V316`,class:'lf-thin c-axis'});label(svg,X(v),336,minus(frac(v)),{class:'lf-caption'})});
   arrow(svg,X(0),262,X(p1),262,'c-teal',4);label(svg,(X(0)+X(p1))/2,252,'ca',{class:'tint c-teal'});
   if(p2){arrow(svg,X(p1),282,X(total),282,tint,4);label(svg,(X(p1)+X(total))/2,300,'db',{class:`tint ${tint}`})}
   node(svg,'path',{d:`M${X(total)} 308l-7 -14h14z`,class:'lf-pointer'});
   math(lab.querySelector('[data-state]'),`\\(ca=${frac(p1)}\\), \\(db=${frac(p2)}\\), \\(W(i\\to k)=${frac(total)}\\).`);
   lab.querySelector('[data-d]').textContent=minus(frac(d));
   lab.querySelector('[data-status]').textContent=!on?'With the second path removed, only ca remains.'+(d<0?' Removing a negative contribution increased the total.':''):!d?'The second path contributes nothing.':!total?'Complete cancellation: both paths have nonzero weight, yet their contributions sum to zero.':p2<0?(total<0?'The negative contribution outweighs ca, so the total is negative.':'Partial cancellation: the negative contribution lowers the total below ca.'):'Both contributions are positive, so they reinforce.';
   lab.dataset.total=String(total);
  }
  slider.oninput=both.onchange=draw;lab.querySelector('[data-reset]').onclick=()=>{slider.value=-4;both.checked=true;draw()};draw();
 });

 document.querySelectorAll('[data-lab="interference"]').forEach(lab=>{
  const rel=lab.querySelector('[data-relative]'),glob=lab.querySelector('[data-global]'),svg=stage(lab,520,318,'Amplitudes arriving at 0 and at 1 after a Hadamard step');
  const piText=k=>{k=(k%24+24)%24;if(!k)return'0';const g=gcd(k,12),n=k/g,d=12/g;return`${n===1?'':n}\\pi${d===1?'':'/'+d}`};
  let phi=0,cancel=()=>{};
  function plane(cx,name,sign,theta){
   const R=96,cy=142,pt=([x,y])=>[cx+R*x,cy-R*y],u=[Math.cos(theta)/2,Math.sin(theta)/2],w=[sign*Math.cos(theta+phi)/2,sign*Math.sin(theta+phi)/2],s=[u[0]+w[0],u[1]+w[1]],p=s[0]**2+s[1]**2;
   label(svg,cx,22,name,{class:'lf-caption'});
   node(svg,'circle',{cx,cy,r:R,class:'lf-ring'});node(svg,'path',{d:`M${cx-R-8} ${cy}H${cx+R+8}M${cx} ${cy-R-8}V${cy+R+8}`,class:'lf-thin c-axis'});
   arrow(svg,cx,cy,...pt(s),'c-state',4.5);arrow(svg,cx,cy,...pt(u),'c-teal');arrow(svg,...pt(u),...pt(s),'c-neg');
   bar(svg,cx-R,262,2*R,p);label(svg,cx,298,`probability ${fmt(p)}`);return p}
  function draw(){
   const theta=Number(glob.value)*Math.PI/12;svg.replaceChildren();
   const p0=plane(130,'Arriving at 0',1,theta),p1=plane(390,'Arriving at 1',-1,theta),k=Number(rel.value);
   math(lab.querySelector('[data-state]'),`\\(\\phi=${piText(k)}\\): \\(p(0)=\\tfrac{1+\\cos\\phi}{2}=${fmt(p0)}\\) and \\(p(1)=${fmt(p1)}\\). Before \\(H\\), both were \\(1/2\\).`);
   math(lab.querySelector('[data-phi-out]'),`\\(${piText(k)}\\)`);math(lab.querySelector('[data-theta-out]'),`\\(${piText(Number(glob.value))}\\)`);
   lab.querySelector('[data-status]').textContent=(Math.abs(p0-p1)<1e-9?'Neither endpoint is favored: the probabilities are equal.':p0>p1?'Constructive at 0, destructive at 1.':'Destructive at 0, constructive at 1.')+(Number(glob.value)%24?' The global phase turns every arrow together, so the lengths of the sums, and the probabilities, do not change.':'');
   lab.dataset.p0=String(p0);
  }
  rel.oninput=glob.oninput=()=>{cancel();phi=Number(rel.value)*Math.PI/12;draw()};
  lab.querySelector('[data-z]').onclick=()=>{cancel();const from=Number(rel.value)*Math.PI/12;rel.value=(Number(rel.value)+12)%24;cancel=tween(700,t=>{phi=from+t*Math.PI;draw()},()=>{phi=Number(rel.value)*Math.PI/12;draw()})};
  lab.querySelector('[data-reset]').onclick=()=>{rel.value=0;glob.value=0;rel.oninput()};rel.oninput();
 });

 document.querySelectorAll('[data-lab="inner"]').forEach(lab=>{
  const psiIn=lab.querySelector('[data-psi]'),phiIn=lab.querySelector('[data-phi]'),svg=stage(lab,520,312,'The component of the initial state along the final state');
  function draw(){
   const a=psiIn.value*DEG,b=phiIn.value*DEG,amp=Math.cos(a-b),cx=160,cy=156,R=118,pt=(x,y)=>[cx+R*x,cy-R*y],foot=[amp*Math.cos(b),amp*Math.sin(b)];
   let theta=((psiIn.value-phiIn.value)%360+360)%360;if(theta>180)theta=360-theta;
   svg.replaceChildren();
   node(svg,'circle',{cx,cy,r:R,class:'lf-ring'});
   node(svg,'path',{d:`M${pt(-1.25*Math.cos(b),-1.25*Math.sin(b))}L${pt(1.25*Math.cos(b),1.25*Math.sin(b))}`,class:'lf-thin lf-dash c-teal'});
   node(svg,'path',{d:`M${pt(Math.cos(a),Math.sin(a))}L${pt(...foot)}`,class:'lf-thin lf-dash c-axis'});
   arrow(svg,cx,cy,...pt(Math.cos(b),Math.sin(b)),'c-teal');arrow(svg,cx,cy,...pt(Math.cos(a),Math.sin(a)),'c-state',3);arrow(svg,cx,cy,...pt(...foot),'c-neg',5);
   label(svg,...pt(1.17*Math.cos(a),1.17*Math.sin(a)+.04),'|ψ⟩',{'data-tex':'\\ket{\\psi}',class:'tint c-state'});label(svg,...pt(1.17*Math.cos(b),1.17*Math.sin(b)+.04),'|φ⟩',{'data-tex':'\\ket{\\phi}',class:'tint c-teal'});
   [[`angle between: ${theta}°`,60,null],[`⟨φ|ψ⟩ = cos θ = ${minus(fmt(amp))}`,100,`\\braket{\\phi}{\\psi} = \\cos \\theta = ${minus(fmt(amp))}`],[`|⟨φ|ψ⟩|² = ${fmt(amp*amp)}`,140,`|\\braket{\\phi}{\\psi}|^2 = ${fmt(amp*amp)}`]].forEach(([t,y,tex])=>{const l=label(svg,320,y,t,{'text-anchor':'start'});if(tex)l.dataset.tex=tex});
   bar(svg,320,156,180,amp*amp);node(svg,'text',{x:320,y:200,class:'lf-caption'},'squared length of the component');
   math(lab.querySelector('[data-state]'),`\\(\\braket\\phi\\psi=${fmt(amp)}\\) and \\(|\\braket\\phi\\psi|^2=${fmt(amp*amp)}\\).`);
   math(lab.querySelector('[data-status]'),Math.abs(amp)<1e-9?'The states are orthogonal: the component along \\(\\ket{\\phi}\\) is zero, and so is its square.':amp<0?'The amplitude is negative: the component points against \\(\\ket{\\phi}\\), but its square is still nonnegative.':Math.abs(amp-1)<1e-9?'The states coincide: the component is the whole vector.':'The orange component is the part of \\(\\ket{\\psi}\\) along \\(\\ket{\\phi}\\); the dashed segment is the orthogonal remainder.');
   typesetSvg(svg);
   lab.dataset.amplitude=String(amp);
  }
  psiIn.oninput=phiIn.oninput=draw;lab.querySelector('[data-reset]').onclick=()=>{psiIn.value=30;phiIn.value=0;draw()};draw();
 });

 document.querySelectorAll('[data-lab="measure"]').forEach(lab=>{
  const angle=lab.querySelector('[data-angle]'),basis=lab.querySelector('[data-basis-angle]');
  const compact=matchMedia('(max-width:600px)');
  const svg=stage(lab,660,360,'A fixed state and its projections onto selectable orthogonal measurement directions, with counts from fresh copies');
  let psi,state,shown,outcome=null,counts=[0,0],fresh=true,cancel=()=>{},lastText='',basisSetting=Number(basis.value);
  const dot=(a,b)=>a[0]*b[0]+a[1]*b[1];
  const vectors=()=>{const b=Number(basis.value)*DEG;return [[Math.cos(b),Math.sin(b)],[-Math.sin(b),Math.cos(b)]]};
  const probabilities=v=>vectors().map(b=>{const p=dot(b,v)**2;return p<1e-12?0:1-p<1e-12?1:p});
  const names=()=>Number(basis.value)===0?['0','1']:Number(basis.value)===45?['+','−']:['b₀','b₁'];
  const sample=v=>Math.random()<probabilities(v)[0]?0:1;
  const tex=v=>`${fmt(v[0])}\\ket0 ${v[1]<0?'-':'+'} ${fmt(Math.abs(v[1]))}\\ket1`;
  function draw(){
   const R=110,cx=170,cy=172,pt=(x,y)=>[cx+R*x,cy-R*y],bs=vectors(),current=probabilities(state),predicted=probabilities(psi),labels=names(),total=counts[0]+counts[1];
   svg.setAttribute('viewBox',compact.matches?'0 0 340 690':'0 0 660 360');svg.replaceChildren();
   label(svg,170,22,'Real state-vector plane',{class:'lf-caption'});
   node(svg,'circle',{cx,cy,r:R,class:'lf-ring'});
   node(svg,'path',{d:`M${pt(-1.1,0)}L${pt(1.1,0)}M${pt(0,-1.1)}L${pt(0,1.1)}`,class:'lf-thin c-axis'});
   label(svg,...pt(1.12,-.23),'|0⟩',{class:'lf-caption'});label(svg,...pt(-.23,1.02),'|1⟩',{class:'lf-caption'});
   bs.forEach((b,j)=>{
    const tint=j?'c-neg':'c-teal',a=dot(b,shown),projection=b.map(v=>v*a);
    arrow(svg,cx,cy,...pt(...b.map(v=>v*1.08)),tint,1.5);
    node(svg,'path',{d:`M${pt(...shown)}L${pt(...projection)}`,class:`lf-thin lf-dash ${tint}`});
    arrow(svg,cx,cy,...pt(...projection),tint,5);
    label(svg,...pt(...b.map(v=>v*1.19)),`b${j?'₁':'₀'}`,{class:`tint ${tint}`});
   });
   arrow(svg,cx,cy,...pt(...shown),'c-state',3);
   label(svg,170,322,'Blue: system state',{class:'lf-caption'});
   label(svg,170,344,'Teal and orange: projected components',{class:'lf-caption'});
   const panel=node(svg,'g',{transform:compact.matches?'translate(-310 340)':'translate(0 0)'});
   label(panel,470,22,`Fresh copies measured: ${total}`,{class:'lf-caption'});
   labels.forEach((name,j)=>{
    const bx=380+j*100,f=total?counts[j]/total:0;
    node(panel,'rect',{x:bx,y:80,width:60,height:190,class:'lf-track'});
    node(panel,'rect',{x:bx,y:270-190*f,width:60,height:190*f,class:j?'c-neg':'c-teal',style:'fill:currentColor'});
    node(panel,'path',{d:`M${bx-7} ${270-190*predicted[j]}H${bx+67}`,class:'lf-thin lf-dash c-state'});
    label(panel,bx+30,294,`outcome ${name}`);
    label(panel,bx+30,316,`${counts[j]} recorded`,{class:'lf-caption'});
   });
   label(panel,470,344,'Dashed: predicted fresh-copy fractions',{class:'lf-caption'});
   const same=state.every((v,i)=>Math.abs(v-psi[i])<1e-10);
   const text=`Current system: \\(\\ket\\psi=${tex(state)}\\). In this basis, \\(p(b_0)=${fmt(current[0])}\\) and \\(p(b_1)=${fmt(current[1])}\\). ${same?'Fresh copies use this same state.':`Fresh copies start from \\(${tex(psi)}\\), with probabilities ${percent(predicted[0])} and ${percent(predicted[1])}.`}`;
   if(text!==lastText){lastText=text;math(lab.querySelector('[data-state]'),text)}
   lab.querySelector('[data-angle-output]').value=`${angle.value}°`;
   lab.querySelector('[data-basis-output]').value=`${basis.value}°`;
   lab.querySelectorAll('[data-basis-preset]').forEach(b=>b.setAttribute('aria-pressed',String(Number(b.dataset.basisPreset)===Number(basis.value))));
   lab.dataset.counts=JSON.stringify(counts);lab.dataset.outcome=outcome??'';
   lab.dataset.amplitudes=JSON.stringify(state);lab.dataset.prepared=JSON.stringify(psi);
   lab.dataset.probabilities=JSON.stringify(current);lab.dataset.freshProbabilities=JSON.stringify(predicted);
   lab.dataset.basisAngle=basis.value;
  }
  function animate(to,projection){
   cancel();const from=[...shown];state=to;draw();
   cancel=tween(800,t=>{shown=t<.5?from.map((v,i)=>v+(projection[i]-v)*2*t):projection.map((v,i)=>v+(to[i]-v)*(2*t-1));draw()},()=>{shown=[...to];draw()});
  }
  function prepare(clear){
   cancel();basisSetting=Number(basis.value);const a=Number(angle.value)*DEG;psi=[Math.cos(a),Math.sin(a)];state=[...psi];shown=[...psi];outcome=null;fresh=true;
   if(clear)counts=[0,0];draw();
  }
  lab.querySelector('[data-measure]').onclick=()=>{
   cancel();shown=[...state];const before=probabilities(state),j=sample(state),b=vectors()[j],a=dot(b,state),projection=b.map(v=>v*a),to=b.map(v=>v*(a<0?-1:1)),wasFresh=fresh,certain=before[j]===1;
   outcome=j;if(wasFresh)counts[j]++;fresh=false;animate(to,projection);
   lab.querySelector('[data-status]').textContent=`Outcome ${names()[j]}. ${certain?'This result was certain for the current state and basis.':'The selected component is kept and normalized.'} ${wasFresh?'This was one fresh preparation.':'This is the same system; it is not counted as another fresh copy.'} An immediate measurement in the same basis now repeats this outcome.`;
  };
  lab.querySelector('[data-batch]').onclick=()=>{
   for(let n=0;n<100;n++)counts[sample(psi)]++;draw();
   lab.querySelector('[data-status]').textContent=`${counts[0]+counts[1]} fresh copies measured in the selected basis. Each starts in the prepared state; this does not change the separate current system. The dashed lines show the predicted fractions.`;
  };
  lab.querySelector('[data-fresh]').onclick=()=>{prepare(false);lab.querySelector('[data-status]').textContent='A fresh copy of the prepared state is ready, using the same measurement basis.'};
  angle.oninput=()=>{prepare(true);lab.querySelector('[data-status]').textContent='The preparation changed. Predict its outcomes in the selected measurement basis before measuring.'};
  const changeBasis=()=>{
   if(Number(basis.value)===basisSetting)return;
   basisSetting=Number(basis.value);cancel();shown=[...state];counts=[0,0];outcome=null;draw();
   lab.querySelector('[data-status]').textContent='Only the measurement basis changed. The current system and the fresh preparation stay unchanged. Fresh-copy counts are cleared because they referred to a different basis.';
  };
  basis.oninput=changeBasis;
  lab.querySelectorAll('[data-prepare-state]').forEach(button=>button.onclick=()=>{angle.value=button.dataset.prepareState==='plus'?45:-45;angle.oninput()});
  lab.querySelectorAll('[data-basis-preset]').forEach(button=>button.onclick=()=>{basis.value=button.dataset.basisPreset;changeBasis()});
  lab.querySelector('[data-reset]').onclick=()=>{angle.value=30;basis.value=0;prepare(true);lab.querySelector('[data-status]').textContent='Reset: preparation angle 30°, Z-basis measurement. Predict an outcome, then compare one system with fresh copies.'};
  compact.addEventListener('change',draw);
  prepare(true);lab.querySelector('[data-status]').textContent='Prepare |+⟩, predict its outcomes in Z and X, then change only the measurement basis to compare.';
 });

 document.querySelectorAll('[data-lab="reflect"]').forEach(lab=>{
  // Grover plane: O_f mirrors across |B> (phi -> -phi), D mirrors across |s> (phi -> 2theta - phi).
  const size=lab.querySelector('[data-size]'),svg=stage(lab,560,380,'The state in the plane of the bad and good directions, with its angle from the bad axis');
  const cx=280,cy=190,R=140,P=(a,r=R)=>[cx+r*Math.cos(a*DEG),cy-r*Math.sin(a*DEG)];
  const norm=a=>{a=((a+180)%360+360)%360-180;return Math.abs(a+180)<1e-9?180:a};
  const deg=a=>`${Math.abs(a)<.05?'0.0':a.toFixed(1)}°`;
  let theta,phi,shown,prev,mirror,ops,cancel=()=>{},fixed,live,prog=1;
  function arc(g,r,a1,a2,cls,width=2){const d=norm(a2-a1);if(Math.abs(d)<.3)return;const [x1,y1]=P(a1,r),[x2,y2]=P(a1+d,r);node(g,'path',{d:`M${x1} ${y1}A${r} ${r} 0 0 ${d>0?0:1} ${x2} ${y2}`,class:'lf-line '+cls,style:`stroke-width:${width}`})}
  function arcLabel(g,r,a1,a2,text,cls){const m=a1+norm(a2-a1)/2,[x,y]=P(m,r);label(g,x,y+5,text,{class:'tint '+cls,style:'font:600 13px ui-monospace,monospace;paint-order:stroke;stroke:var(--sidebar,#f6f8f9);stroke-width:5px;stroke-linejoin:round'})}
  function build(){
   svg.replaceChildren();fixed=node(svg,'g');live=node(svg,'g');
   node(fixed,'circle',{cx,cy,r:R,class:'lf-ring'});
   const ax=node(fixed,'path',{d:`M${P(180,R+28)}L${P(0,R+28)}`,class:'lf-thin c-axis'});ax.dataset.mirror='O';
   node(fixed,'path',{d:`M${P(-90,R+20)}L${P(90,R+20)}`,class:'lf-thin c-axis'});
   const sl=node(fixed,'path',{d:`M${P(theta+180,R+28)}L${P(theta,R+28)}`,class:'lf-thin lf-dash c-teal'});sl.dataset.mirror='D';
   label(fixed,...P(0,R+50).map((v,k)=>v+(k?5:0)),'|B⟩',{'data-tex':'\\ket{B}'});
   label(fixed,P(90,R+36)[0],P(90,R+36)[1],'|G⟩',{'data-tex':'\\ket{G}'});
   const [sx,sy]=P(theta,R+46);label(fixed,sx,sy+5,'|s⟩',{'data-tex':'\\ket{s}',class:'tint c-teal'});
   label(fixed,P(180,R+28)[0]+4,P(180,R+28)[1]-10,'mirror of O_f',{'data-tex':'\\text{mirror of }O_f','text-anchor':'start',class:'tint c-neg',style:'font-size:13px'});
   const [dx,dy]=P(theta+180,R+28);label(fixed,dx+4,dy+20,'mirror of D',{'data-tex':'\\text{mirror of }D','text-anchor':'start',class:'tint c-teal',style:'font-size:13px'});
   arc(fixed,R+12,0,theta,'c-teal',1.6);const [tx,ty]=P(theta/2,R+24);label(fixed,tx+4,ty+5,'θ',{'data-tex':'\\theta','text-anchor':'start',class:'tint c-teal'});
   typesetSvg(svg);
  }
  function draw(){
   live.replaceChildren();
   fixed.querySelectorAll('[data-mirror]').forEach(m=>{const on=m.dataset.mirror===mirror;m.classList.toggle('lf-mirror',on);m.classList.toggle('c-neg',on&&mirror==='O');m.classList.toggle('c-teal',m.dataset.mirror==='D');m.classList.toggle('c-axis',m.dataset.mirror==='O'&&!on)});
   // angle of the state from |B>
   arc(live,34,0,shown,'c-state',2);if(Math.abs(shown)>3)arcLabel(live,58,0,shown,deg(shown),'c-state');
   if(prev!=null&&mirror){
    // the state sweeps from prev to the mirror line, then out the other side: grow one arc for each half
    const m=mirror==='O'?0:theta,d=norm(2*m-2*prev),c=prev+d/2,r=R-46,sw=d*prog,half=Math.abs(d/2);
    const [px,py]=P(prev);node(live,'path',{d:`M${cx} ${cy}L${px} ${py}`,class:'lf-thin lf-dash c-faint'});node(live,'circle',{cx:px,cy:py,r:4,class:'c-faint',fill:'currentColor'});
    const tick=a=>{const [x1,y1]=P(a,r-6),[x2,y2]=P(a,r+6);node(live,'path',{d:`M${x1} ${y1}L${x2} ${y2}`,class:'lf-line c-orange',style:'stroke-width:1.6'})};
    const s1=Math.abs(sw)<half?sw:d/2,s2=Math.abs(sw)>half?sw-d/2:0;
    tick(prev);
    if(Math.abs(s1)>.2)arc(live,r,prev,prev+s1,'c-orange',2.2);
    if(Math.abs(s1)>2)arcLabel(live,R-22,prev,prev+s1,deg(Math.abs(s1)),'c-orange');
    if(Math.abs(sw)>=half-1e-9){tick(c);if(Math.abs(s2)>.2)arc(live,r,c,c+s2,'c-orange',2.2);if(Math.abs(s2)>2)arcLabel(live,R-22,c,c+s2,deg(Math.abs(s2)),'c-orange');tick(c+s2)}
   }
   const [x,y]=P(shown);arrow(live,cx,cy,x,y,'c-state',3.5);
  }
  function readout(rule){
   const p=Math.sin(phi*DEG)**2,n=ops.length;
   math(lab.querySelector('[data-state]'),`\\(\\theta=${(theta).toFixed(1)}^\\circ\\), \\(\\varphi=${phi.toFixed(1)}^\\circ\\), success probability \\(\\sin^2\\varphi=${fmt(p)}\\).`);
   math(lab.querySelector('[data-status]'),(rule||`The state \\(\\ket{s}\\) starts at \\(\\varphi=\\theta\\). Apply \\(O_f\\) and then \\(D\\).`)+(n>1&&ops[n-1]===ops[n-2]?' The same mirror twice undoes the first reflection.':''));
   lab.dataset.angle=String(phi);
  }
  function reflect(which,done){
   cancel();const m=which==='O'?0:theta,from=phi,to=norm(2*m-from),name=which==='O'?'O_f':'D';
   prev=from;mirror=which;phi=to;ops.push(name);
   readout(which==='O'?`\\(O_f\\) reflects across \\(\\ket{B}\\): \\(\\varphi\\mapsto-\\varphi\\), so \\(${from.toFixed(1)}^\\circ\\mapsto${to.toFixed(1)}^\\circ\\). The angles to the mirror on either side are equal.`:`\\(D\\) reflects across \\(\\ket{s}\\): \\(\\varphi\\mapsto2\\theta-\\varphi\\), so \\(${from.toFixed(1)}^\\circ\\mapsto${to.toFixed(1)}^\\circ\\). The angles to the mirror on either side are equal.`);
   const d=norm(2*m-2*from);// path stays on the circle: rotate through the reflection's short way
   cancel=tween(1100,t=>{prog=t;shown=from+d*t;draw()},()=>{prog=1;shown=to;draw();done?.()});
  }
  function reset(){cancel();theta=Math.asin(1/Math.sqrt(Number(size.value)))/DEG;phi=shown=theta;prev=null;mirror=null;ops=[];build();draw();readout()}
  lab.querySelector('[data-oracle]').onclick=()=>reflect('O');lab.querySelector('[data-diffuse]').onclick=()=>reflect('D');
  const it=lab.querySelector('[data-iterate]');if(it)it.onclick=()=>reflect('O',()=>setTimeout(()=>reflect('D'),still()?0:250));
  size.onchange=lab.querySelector('[data-reset]').onclick=reset;reset();
 });

 document.querySelectorAll('[data-lab="amp-reflect"]').forEach(lab=>{
  // Amplitudes in the computational basis: O_f negates marked amplitudes (mirror at 0),
  // D = 2|s><s| - I sends each a_x to 2*mu - a_x (mirror at the mean mu).
  const size=lab.querySelector('[data-size]'),W=600,H=300,x0=70,x1=560,zy=140,sc=105;
  const svg=stage(lab,W,H,'Amplitude bars for every basis state, with the mean amplitude as a dashed line');
  let N,n,marked,a,shown,ghost,mirror,cancel=()=>{},bars,hits,muG,muLine,zeroLine,ghosts,live;
  const mean=v=>v.reduce((t,x)=>t+x,0)/v.length;
  const bits=x=>x.toString(2).padStart(n,'0');
  function build(){
   svg.replaceChildren();
   const bw=(x1-x0)/N;
   [1,-1].forEach(v=>node(svg,'path',{d:`M${x0} ${zy-v*sc}H${x1}`,class:'lf-thin c-faint'}));
   label(svg,x0-10,zy-sc+5,'1',{'data-tex':'1','text-anchor':'end',style:'font-size:15px'});
   label(svg,x0-10,zy+5,'0',{'data-tex':'0','text-anchor':'end',style:'font-size:15px'});
   label(svg,x0-10,zy+sc+5,'−1',{'data-tex':'-1','text-anchor':'end',style:'font-size:15px'});
   ghosts=node(svg,'g');bars=[];hits=[];
   for(let x=0;x<N;x++){
    const cx=x0+bw*(x+.5);
    bars.push(node(svg,'rect',{x:cx-bw*.32,width:bw*.64,rx:3,fill:'currentColor'}));
    label(svg,cx,H-14,`|${bits(x)}⟩`,{'data-tex':`\\ket{${bits(x)}}`,'data-max-width':String(bw-4),style:'font-size:14px'});
    const h=node(svg,'rect',{x:cx-bw/2,y:zy-sc-14,width:bw,height:2*sc+28,fill:'transparent',tabindex:'0',role:'button',style:'cursor:pointer','aria-label':`Mark or unmark ${bits(x)}`});
    const toggle=()=>{if(marked.has(x)){if(marked.size>1)marked.delete(x)}else if(marked.size<N-1)marked.add(x);reset(true)};
    h.addEventListener('click',toggle);h.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();toggle()}});
    hits.push(h);
   }
   zeroLine=node(svg,'path',{d:`M${x0} ${zy}H${x1}`,class:'lf-thin c-axis'});
   muLine=node(svg,'path',{d:`M${x0} ${zy}H${x1}`,class:'lf-thin lf-dash c-teal',style:'stroke-width:2'});
   muG=node(svg,'g',{class:'c-teal'});label(muG,0,5,'μ',{'data-tex':'\\mu','text-anchor':'start',class:'tint'});
   live=node(svg,'g');
   hits.forEach(h=>svg.append(h));
   typesetSvg(svg);
  }
  function draw(){
   const bw=(x1-x0)/N,mu=mean(shown),my=zy-mu*sc;
   shown.forEach((v,x)=>{const h=Math.max(1.5,Math.abs(v)*sc);bars[x].setAttribute('y',v>=0?zy-h:zy);bars[x].setAttribute('height',h);bars[x].setAttribute('class',marked.has(x)?(v<0?'c-neg':'c-green'):'c-state')});
   muLine.setAttribute('d',`M${x0} ${my}H${x1}`);muG.setAttribute('transform',`translate(${x1+8} ${my})`);
   muLine.classList.toggle('lf-mirror',mirror==='D');muLine.classList.toggle('c-neg',mirror==='D');muLine.classList.toggle('c-teal',mirror!=='D');
   zeroLine.classList.toggle('lf-mirror',mirror==='O');zeroLine.classList.toggle('c-neg',mirror==='O');zeroLine.classList.toggle('c-axis',mirror!=='O');
   ghosts.replaceChildren();live.replaceChildren();
   if(ghost){ghost.forEach((v,x)=>{if(Math.abs(v-a[x])<1e-9)return;const cx=x0+bw*(x+.5),h=Math.abs(v)*sc;node(ghosts,'rect',{x:cx-bw*.32,width:bw*.64,y:v>=0?zy-h:zy,height:Math.max(1.5,h),rx:3,class:'c-faint',fill:'none',stroke:'currentColor','stroke-dasharray':'4 3','stroke-width':1.5});
    if(N<=8)arrow(live,cx+bw*.4,zy-v*sc,cx+bw*.4,zy-shown[x]*sc,'c-orange',1.6)})}
  }
  function readout(rule){
   const w=[...marked][0],u=[...Array(N).keys()].find(x=>!marked.has(x)),mu=mean(a),p=[...marked].reduce((t,x)=>t+a[x]**2,0),f=v=>fmt(v).replace(/^-/,'-');
   math(lab.querySelector('[data-state]'),`Marked amplitude \\(${f(a[w])}\\), unmarked \\(${f(a[u])}\\), mean \\(\\mu=${f(mu)}\\). Success probability \\(${fmt(p)}\\).`);
   math(lab.querySelector('[data-status]'),rule||`\\(N=${N}\\) with \\(M=${marked.size}\\) marked. Every amplitude starts at \\(1/\\sqrt N=${fmt(1/Math.sqrt(N))}\\). Click a bar to mark or unmark it.`);
   lab.dataset.amplitudes=JSON.stringify(a.map(v=>+v.toFixed(6)));
  }
  function apply(which){
   cancel();const from=[...a],mu=mean(a);
   a=which==='O'?a.map((v,x)=>marked.has(x)?-v:v):a.map(v=>2*mu-v);
   ghost=from;mirror=which;
   const w=[...marked][0];
   readout(which==='O'?`\\(O_f\\) mirrors each marked amplitude in the zero line: \\(a_x\\mapsto-a_x\\). Every probability is unchanged, but the mean falls from \\(${fmt(mu)}\\) to \\(${fmt(mean(a))}\\).`:`\\(D\\) mirrors every amplitude in the mean line: \\(a_x\\mapsto2\\mu-a_x\\) with \\(\\mu=${fmt(mu)}\\). The marked amplitude goes from \\(${fmt(from[w])}\\) to \\(${fmt(a[w])}\\).`);
   const to=[...a];cancel=tween(800,t=>{shown=from.map((v,i)=>v+(to[i]-v)*t);draw()},()=>{shown=to;draw()});
  }
  function reset(keep){cancel();const newN=Number(size.value);if(!keep||newN!==N){N=newN;n=Math.log2(N);marked=new Set([N-1]);build()}a=Array(N).fill(1/Math.sqrt(N));shown=[...a];ghost=null;mirror=null;draw();readout()}
  lab.querySelector('[data-oracle]').onclick=()=>apply('O');lab.querySelector('[data-diffuse]').onclick=()=>apply('D');
  size.onchange=()=>reset(false);lab.querySelector('[data-reset]').onclick=()=>reset(true);reset(false);
 });

 document.querySelectorAll('[data-lab="grover-rotate"]').forEach(lab=>{
  // Repeated Grover iterations: the state turns by 2*theta each time, to angle (2k+1)*theta.
  const size=lab.querySelector('[data-size]'),step=lab.querySelector('[data-step]');
  const svg=stage(lab,560,270,'The state after each Grover iteration, turning by two theta each time');
  const cx=280,cy=232,R=180,P=(a,r=R)=>[cx+r*Math.cos(a*DEG),cy-r*Math.sin(a*DEG)];
  let theta,k,shown,cancel=()=>{},arcs,live,growing=null;
  const rad=i=>R-30-(theta<10?(i%2)*14:0);
  const tick=(g,a,r)=>{const [x1,y1]=P(a,r-6),[x2,y2]=P(a,r+6);node(g,'path',{d:`M${x1} ${y1}L${x2} ${y2}`,class:'lf-line c-orange',style:'stroke-width:1.6'})};
  function arc(g,r,a1,a2,cls,width=2){const [x1,y1]=P(a1,r),[x2,y2]=P(a2,r);node(g,'path',{d:`M${x1} ${y1}A${r} ${r} 0 0 0 ${x2} ${y2}`,class:'lf-line '+cls,style:`stroke-width:${width}`})}
  function build(){
   svg.replaceChildren();const f=node(svg,'g');
   node(f,'path',{d:`M${P(180,R)}A${R} ${R} 0 0 1 ${P(0,R)}`,class:'lf-ring',fill:'none'});
   node(f,'path',{d:`M${P(180,R+20)}L${P(0,R+20)}`,class:'lf-thin c-axis'});node(f,'path',{d:`M${cx} ${cy+12}L${P(90,R+20)}`,class:'lf-thin c-green',style:'stroke-width:2'});
   label(f,P(0,R+44)[0],cy+5,'|B⟩',{'data-tex':'\\ket{B}'});label(f,cx,P(90,R+32)[1],'|G⟩',{'data-tex':'\\ket{G}',class:'tint c-green'});
   const [sx,sy]=P(theta,R+40);label(f,sx,sy+5,'|s⟩',{'data-tex':'\\ket{s}',class:'tint c-teal'});
   arc(f,R+10,0,theta,'c-teal',1.6);const [tx,ty]=P(theta/2,R+24);label(f,tx+2,ty+5,'θ',{'data-tex':'\\theta','text-anchor':'start',class:'tint c-teal'});
   arcs=node(svg,'g');live=node(svg,'g');typesetSvg(svg);
  }
  function addArc(i){
   const a1=(2*i-1)*theta,a2=(2*i+1)*theta,r=rad(i);
   arc(arcs,r,a1,a2,'c-orange',2.2);
   [a1,a2].forEach(a=>tick(arcs,a,r));
   if(2*theta>=16||i===k){const [x,y]=P(2*i*theta,r-22);label(arcs,x,y+5,'2θ',{'data-tex':'2\\theta',class:'tint c-orange',style:'font-size:14px'});typesetSvg(svg)}
  }
  function draw(){
   live.replaceChildren();
   for(let i=0;i<k;i++){const [x,y]=P((2*i+1)*theta);node(live,'path',{d:`M${cx} ${cy}L${x} ${y}`,class:'lf-thin lf-dash c-faint'})}
   if(growing){const r=rad(growing.i);tick(live,growing.from,r);if(shown-growing.from>.2)arc(live,r,growing.from,shown,'c-orange',2.2);tick(live,shown,r)}
   const [x,y]=P(shown);arrow(live,cx,cy,x,y,'c-state',3.5);
  }
  function readout(){
   const a=(2*k+1)*theta,p=Math.sin(a*DEG)**2;
   math(lab.querySelector('[data-state]'),`After \\(k=${k}\\) iterations the angle is \\((2k+1)\\theta=${a.toFixed(1)}^\\circ\\), and the success probability is \\(\\sin^2\\bigl((2k+1)\\theta\\bigr)=${fmt(p)}\\).`);
   math(lab.querySelector('[data-status]'),k===0?`\\(N=${size.value}\\), so \\(\\theta=${theta.toFixed(1)}^\\circ\\). Apply \\(G\\) to turn the state toward \\(\\ket{G}\\).`:a>90+theta?`The state has passed \\(\\ket{G}\\): each further iteration lowers the success probability.`:`Each iteration added another \\(2\\theta=${(2*theta).toFixed(1)}^\\circ\\).`);
   step.disabled=(2*k+3)*theta>180;lab.dataset.angle=String(a);
  }
  function go(){cancel();if(growing){shown=(2*k+1)*theta;addArc(growing.i);growing=null;draw()}if((2*k+3)*theta>180)return;const from=(2*k+1)*theta;k++;const to=(2*k+1)*theta;readout();
   growing={i:k,from};cancel=tween(1100,t=>{shown=from+(to-from)*t;draw()},()=>{shown=to;growing=null;addArc(k);draw()})}
  function reset(){cancel();growing=null;theta=Math.asin(1/Math.sqrt(Number(size.value)))/DEG;k=0;shown=theta;build();draw();readout()}
  step.onclick=go;size.onchange=lab.querySelector('[data-reset]').onclick=reset;reset();
 });

 document.querySelectorAll('[data-lab="search-formulate"]').forEach(lab=>{
  // Find a string x with f(x)=1 for a random Boolean formula f; every evaluation is one query.
  const pick=a=>a[Math.floor(Math.random()*a.length)],T=t=>`\\(${t}\\)`;
  const OPS={and:['\\land ',(a,b)=>a&b],or:['\\lor ',(a,b)=>a|b],xor:['\\oplus ',(a,b)=>a^b]};
  function tree(n,d){
   if(d===0||(d<3&&Math.random()<.3))return{v:Math.floor(Math.random()*n),neg:Math.random()<.4};
   return{op:pick(['and','and','or','or','xor']),l:tree(n,d-1),r:tree(n,d-1),neg:Math.random()<.15};
  }
  const ev=(t,x)=>{const v=t.op?OPS[t.op][1](ev(t.l,x),ev(t.r,x)):x[t.v];return t.neg?1-v:v};
  const vars=(t,s=new Set())=>{if(t.op){vars(t.l,s);vars(t.r,s)}else s.add(t.v);return s};
  const trivial=t=>t.op?((!t.l.op&&!t.r.op&&t.l.v===t.r.v)||trivial(t.l)||trivial(t.r)):false;
  // TeX of the formula; with x given, substitute the bits
  function tex(t,x,parent=null){
   // brackets only where needed: a repeated associative operation needs none
   let s;
   if(!t.op)s=x?`${x[t.v]}`:`x_{${t.v+1}}`;
   else{s=`${tex(t.l,x,t.neg?null:t.op)}${OPS[t.op][0]}${tex(t.r,x,t.neg?null:t.op)}`;if(t.neg||(parent&&parent!==t.op))s=`(${s})`}
   return t.neg?`\\lnot ${s}`:s;
  }
  const q=k=>lab.querySelector(`[data-${k}]`),bitsBox=q('bits'),hist=q('history'),st=q('status'),sol=q('solution'),box=q('blackbox');
  let n,N,f,A,x,queries,found,solved=0;
  const say=(t,cls='')=>{st.className='quiz-feedback'+(cls?' '+cls:'');math(st,t)};
  const str=v=>v.join('');
  function showFormula(){math(q('prompt'),box.checked?`${T('f')} is hidden: you can only query it on a string ${T('x=x_1\\cdots x_{'+n+'}')}.`:T(`f(x_1,\\dots,x_{${n}})=${tex(f)}`))}
  function load(){
   n=pick([3,4]);N=2**n;
   do{f=tree(n,3);A=[...Array(N).keys()].filter(i=>ev(f,[...i.toString(2).padStart(n,'0')].map(Number)))}while(vars(f).size<n||trivial(f)||A.length<1||A.length>N/4);
   x=Array(n).fill(0);queries=[];found=false;hist.replaceChildren();sol.hidden=true;q('eval').disabled=false;
   showFormula();drawBits();q('count').textContent='Queries: 0';
   say(`Set the bits of ${T('x')} and evaluate ${T('f(x)')}. Each evaluation is one query.`);
  }
  function drawBits(){
   bitsBox.replaceChildren();
   x.forEach((b,i)=>{const lbl=document.createElement('span');lbl.className='bf-bit';const name=document.createElement('span');math(name,T(`x_{${i+1}}`));
    const btn=document.createElement('button');btn.type='button';btn.textContent=b;btn.setAttribute('aria-label',`x${i+1} is ${b}; press to flip`);
    btn.onclick=()=>{x[i]=1-x[i];drawBits()};lbl.append(name,btn);bitsBox.append(lbl)});
  }
  function evaluate(){
   const v=ev(f,x),s=str(x),again=queries.includes(s);
   if(!again){queries.push(s);const chip=document.createElement('span');chip.className='bf-chip'+(v?' bf-hit':'');chip.textContent=`${s} → ${v}`;hist.append(chip)}
   q('count').textContent=`Queries: ${queries.length}`;
   const trace=box.checked?'':` ${T(`f(${s})=${tex(f,x)}=${v}`)}.`;
   if(!v){say(`${T(`f(${s})=0`)}: not marked.${trace}${again?' You have already queried this string.':''}`,'err');return}
   found=true;solved++;q('score').textContent=`Solved: ${solved}`;q('eval').disabled=true;
   say(`${T(`f(${s})=1`)}: found a marked string after ${T(queries.length)} quer${queries.length>1?'ies':'y'}.${trace}`,'ok');
   const M=A.length,list=A.map(i=>i.toString(2).padStart(n,'0')).join(',');
   math(sol,`${box.checked?`<p>The hidden function was ${T(`f(x_1,\\dots,x_{${n}})=${tex(f)}`)}.</p>`:''}<p>This ${T('f')} marks ${T(`M=${M}`)} of the ${T(`N=2^{${n}}=${N}`)} strings: ${T(`A_1=\\{${list}\\}`)}. Guessing strings at random takes about ${T(`N/M=${+(N/M).toFixed(1)}`)} queries on average.</p><p>${box.checked?'With the formula hidden, no query tells you where else to look: a 0 only rules out the string you asked about. That is unstructured search.':'With the formula visible you can reason about it, for instance by first satisfying the outermost operation, and often need fewer queries. Tick “Black box” to search as an algorithm that may only query \\(f\\) must.'}</p>`);
   sol.hidden=false;
  }
  q('eval').onclick=evaluate;q('random').onclick=load;box.onchange=()=>{showFormula()};
  load();
 });

 document.querySelectorAll('[data-lab="proofs"]').forEach(lab=>{
  const svg=stage(lab,720,320,'A proof drawn as a network of justified steps'),list=lab.querySelector('[data-steps]'),check=lab.querySelector('[data-check]');
  // A formula is a letter or an implication {a, b}, read "a implies b".
  const text=(f,top=true)=>typeof f==='string'?f:(top?'':'(')+`${text(f.a,false)} implies ${text(f.b,false)}`+(top?'':')');
  const pick=xs=>xs[Math.floor(Math.random()*xs.length)];
  const example=[{f:'P',rule:'axiom'},{f:{a:'P',b:'Q'},rule:'axiom'},{f:'Q',rule:'mp',from:[0,1]},{f:{a:'Q',b:'R'},rule:'axiom'},{f:'R',rule:'mp',from:[2,3]}];
  let steps,layout,checking=-1,timer=null;
  // The checker trusts only axioms; every other line must follow from two earlier lines by modus ponens.
  function verify(steps){return steps.every((s,i)=>s.rule==='axiom'||s.from.every(j=>j<i)&&(([x,imp])=>typeof imp!=='string'&&text(imp.a)===text(x)&&text(imp.b)===text(s.f))(s.from.map(j=>steps[j].f)))}
  function generate(){
   const letters=['P','Q','R','S','T','U','V','W'],out=[],facts=[];let used=0;
   const add=(f,rule,from)=>{const i=out.findIndex(s=>text(s.f)===text(f));if(i>=0)return i;out.push(from?{f,rule,from}:{f,rule});return out.length-1};
   facts.push(add(letters[used++],'axiom'));if(Math.random()<.6)facts.push(add(letters[used++],'axiom'));
   for(let inferences=0,goal=3+Math.floor(Math.random()*3);inferences<goal&&used<letters.length;){
    const recent=facts.slice(-3),x=pick(recent),others=facts.filter(i=>i!==x);
    if(others.length&&Math.random()<.45){const z=pick(others),w=letters[used++],imp=add({a:out[x].f,b:{a:out[z].f,b:w}},'axiom'),mid=add({a:out[z].f,b:w},'mp',[x,imp]);facts.push(add(w,'mp',[z,mid]));inferences+=2}
    else{const y=letters[used++],imp=add({a:out[x].f,b:y},'axiom');facts.push(add(y,'mp',[x,imp]));inferences++}
   }
   // Keep only the lines the final conclusion depends on, in their original order.
   const keep=new Set,visit=i=>{if(keep.has(i))return;keep.add(i);out[i].from?.forEach(visit)};visit(out.length-1);
   const order=[...keep].sort((a,b)=>a-b),renumber=new Map(order.map((i,n)=>[i,n]));
   // Rename the surviving letters P, Q, R, ... in order of first appearance.
   const names=new Map,rename=f=>typeof f==='string'?(names.has(f)||names.set(f,letters[names.size]),names.get(f)):{a:rename(f.a),b:rename(f.b)};
   return order.map(i=>({...out[i],f:rename(out[i].f),...(out[i].from?{from:out[i].from.map(j=>renumber.get(j))}:{})}));
  }
  // Layers: a derived line sits one row below its deepest derived premise; an axiom sits just above its first use.
  function arrange(steps){
   const users=steps.map((_,i)=>steps.flatMap((s,j)=>s.from?.includes(i)?[j]:[])),level=[];
   steps.forEach((s,i)=>{if(s.rule==='mp')level[i]=1+Math.max(0,...s.from.filter(j=>steps[j].rule==='mp').map(j=>level[j]))});
   steps.forEach((s,i)=>{if(s.rule==='axiom')level[i]=Math.min(...users[i].map(j=>level[j]))-1});
   const rows=[];steps.forEach((s,i)=>(rows[level[i]]??=[]).push(i));
   const width=i=>text(steps[i].f).length*8.6+34,x=[];
   const place=row=>{let total=row.reduce((t,i)=>t+width(i),0)+28*(row.length-1),left=360-total/2;row.forEach(i=>{x[i]=left+width(i)/2;left+=width(i)+28});return total};
   if(rows.some(row=>!row||place(row)>700))return null;
   const near=i=>[...(steps[i].from||[]),...users[i]];
   for(let sweep=0;sweep<8;sweep++)rows.forEach(row=>{row.sort((a,b)=>near(a).reduce((t,j)=>t+x[j],0)/near(a).length-near(b).reduce((t,j)=>t+x[j],0)/near(b).length);place(row)});
   const y=i=>58+level[i]*78,edges=[];
   steps.forEach((s,i)=>s.from?.slice().sort((a,b)=>x[a]-x[b]).forEach((j,n)=>edges.push({from:j,to:i,x1:x[j],y1:y(j)+19,x2:x[i]+(n-.5)*26,y2:y(i)-21})));
   // Reject drawings in which an arrow passes through a box it does not join.
   const hits=edges.some(e=>steps.some((_,k)=>k!==e.from&&k!==e.to&&[...Array(21)].some((_,t)=>{const px=e.x1+(e.x2-e.x1)*t/20,py=e.y1+(e.y2-e.y1)*t/20;return Math.abs(px-x[k])<width(k)/2+6&&Math.abs(py-y(k))<26})));
   return hits?null:{x,y,width,edges,height:Math.max(...steps.map((_,i)=>y(i)))+40};
  }
  function draw(){
   svg.setAttribute('viewBox',`0 0 720 ${layout.height}`);svg.replaceChildren();
   const now=steps[checking],last=steps.length-1;
   layout.edges.forEach(e=>arrow(svg,e.x1,e.y1,e.x2,e.y2,e.to===checking?'c-neg':'c-state',e.to===checking?2.6:1.6));
   steps.forEach((s,i)=>{const w=layout.width(i),cx=layout.x[i],cy=layout.y(i);
    node(svg,'rect',{x:cx-w/2,y:cy-19,width:w,height:38,rx:5,class:'lf-node'+(s.rule==='mp'?' derived':'')+(i===last?' conclusion':'')+(i===checking?' checking':'')+(now?.from?.includes(i)?' premise':'')});
    label(svg,cx,cy+6,text(s.f));node(svg,'text',{x:cx-w/2-4,y:cy+5,'text-anchor':'end',class:'lf-caption'},String(i+1))});
   list.replaceChildren(...steps.map((s,i)=>{const li=document.createElement('li');li.textContent=`${text(s.f)} — `+(s.rule==='axiom'?'axiom':`from lines ${s.from[0]+1} and ${s.from[1]+1} by modus ponens`)+(checking>=0&&i<=checking?' ✓':'');if(i===checking)li.className='checking';return li}));
   lab.dataset.steps=String(steps.length);
  }
  function stop(){clearInterval(timer);timer=null;check.textContent='Check it step by step';check.setAttribute('aria-pressed','false')}
  function show(next){stop();steps=next;layout=arrange(steps);checking=-1;lab.dataset.valid=String(verify(steps));lab.dataset.checked='false';draw();
   const inferred=steps.filter(s=>s.rule==='mp').length;lab.querySelector('[data-status]').textContent=`${steps.length} lines: ${steps.length-inferred} axioms and ${inferred} applications of modus ponens. The shaded box with a dark border is the conclusion.`}
  function tick(){checking++;draw();const s=steps[checking],status=lab.querySelector('[data-status]');
   if(s.rule==='axiom')status.textContent=`Line ${checking+1} is an axiom: the checker accepts it without justification.`;
   else{const [x,imp]=s.from;status.textContent=`Line ${checking+1}: line ${imp+1} has the form “X implies Y” with X = ${text(steps[x].f)}, which is line ${x+1}, and Y = ${text(s.f)}, which is this line. Modus ponens applies.`}
   if(checking===steps.length-1){stop();lab.dataset.checked='true';status.textContent+=' Every line is an axiom or follows from earlier lines, so the proof checks.'}}
  check.onclick=()=>{if(timer)return stop();if(checking>=steps.length-1)checking=-1;check.textContent='Pause';check.setAttribute('aria-pressed','true');tick();if(checking<steps.length-1)timer=setInterval(tick,still()?1800:900)};
  lab.querySelector('[data-new]').onclick=()=>{for(let tries=0;tries<300;tries++){const next=generate();if(next.filter(s=>s.rule==='mp').length>=3&&arrange(next))return show(next)}show(example)};
  lab.querySelector('[data-reset]').onclick=()=>show(example);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});
  show(example);
 });
 document.querySelectorAll('[data-lab="reversible"]').forEach(lab=>{
  const svg=stage(lab,600,200,'A Boolean function drawn as arrows from inputs to outputs'),next=lab.querySelector('[data-next]'),keep=lab.querySelector('[data-keep]');
  const int=(lo,hi)=>lo+Math.floor(Math.random()*(hi-lo+1)),pick=xs=>xs[int(0,xs.length-1)],bits=(v,n)=>v.toString(2).padStart(n,'0'),ones=v=>v.toString(2).split('1').length-1;
  const gate=(name,n,m,f)=>({name,n,m,table:[...Array(2**n).keys()].map(f)});
  const named=[gate('AND',2,1,x=>x===3?1:0),gate('OR',2,1,x=>x?1:0),gate('XOR',2,1,x=>ones(x)%2),gate('NAND',2,1,x=>x===3?0:1),gate('NOT',1,1,x=>1-x),gate('RESET',1,1,()=>0),
   gate('majority',3,1,x=>ones(x)>=2?1:0),gate('copy',1,2,x=>3*x),gate('swap',2,2,x=>(x&1)<<1|x>>1),gate('CNOT',2,2,x=>x^x>>1&1),gate('Toffoli',3,3,x=>x^(x>>2&x>>1&1))];
  function random(){
   if(Math.random()<.4)return pick(named.slice(1));
   const n=int(1,3),m=int(1,3),N=2**n;
   const table=m===n&&Math.random()<.5?[...Array(N).keys()].sort(()=>Math.random()-.5):Array.from({length:N},()=>int(0,2**m-1));
   return{name:'a random function',n,m,table};
  }
  let fn,k,seen,clash,cancelRun=()=>{};
  // With "keep the input", the output of x is the pair (x, f(x)).
  const outputs=()=>fn.table.map((y,x)=>keep.checked?x*2**fn.m+y:y),width=()=>keep.checked?fn.n+fn.m:fn.m;
  const name=v=>keep.checked?`${bits(v>>fn.m,fn.n)}, ${bits(v&2**fn.m-1,fn.m)}`:bits(v,fn.m);
  function verdict(){const out=outputs(),distinct=new Set(out).size;return distinct<out.length?'irreversible':distinct===2**width()?'bijection':'one-to-one'}
  function draw(){
   const out=outputs(),N=out.length,targets=keep.checked?out:[...Array(2**fn.m).keys()],rows=Math.max(N,targets.length),top=58,gap=36,H=top+rows*gap+10,done=clash||k===N;
   const yIn=i=>top+(rows-N)*gap/2+i*gap+gap/2,yOut=v=>top+(rows-targets.length)*gap/2+targets.indexOf(v)*gap+gap/2;
   svg.setAttribute('viewBox',`0 0 600 ${H}`);svg.replaceChildren();
   label(svg,150,30,`input x (${fn.n} bit${fn.n>1?'s':''})`,{class:'lf-caption'});label(svg,450,30,keep.checked?'output (x, f(x))':`output f(x) (${fn.m} bit${fn.m>1?'s':''})`,{class:'lf-caption'});
   const pill=v=>v.length*9+26,inW=pill(bits(0,fn.n)),outW=pill(name(0));
   out.forEach((y,x)=>{const hit=clash&&(x===clash[0]||x===clash[1]),now=!clash&&x===k-1,tint=hit?'c-neg':x<k||hit?'c-state':'c-faint';arrow(svg,150+inW/2,yIn(x),450-outW/2-2,yOut(y),tint,hit?3:now?2.6:1.5)});
   out.forEach((y,x)=>{node(svg,'rect',{x:150-inW/2,y:yIn(x)-14,width:inW,height:28,rx:14,class:'lf-node'+(clash&&clash.includes(x)?' checking':x===k-1&&!clash?' current':'')});label(svg,150,yIn(x)+5,bits(x,fn.n))});
   targets.forEach(v=>{const into=out.slice(0,k+(clash?1:0)).filter(y=>y===v).length,unused=done&&!out.includes(v);
    node(svg,'rect',{x:450-outW/2,y:yOut(v)-14,width:outW,height:28,rx:14,class:'lf-node'+(clash&&out[clash[1]]===v?' checking':'')+(unused?' lf-dim':'')});label(svg,450,yOut(v)+5,name(v),unused?{class:'lf-dim'}:{});
    if(into)node(svg,'text',{x:450+outW/2+10,y:yOut(v)+5,class:'lf-caption'+(into>1?' tint c-neg':'')},into>1?`${into} arrows`:'1 arrow')});
   const N2=2**fn.n,M2=2**width();
   lab.querySelector('[data-about]').textContent=`Function: ${fn.name}, from ${fn.n} bit${fn.n>1?'s':''} to ${keep.checked?`${fn.n+fn.m} bits (the input kept beside f(x))`:`${fn.m} bit${fn.m>1?'s':''}`}. `+(N2>M2?`There are ${N2} inputs but only ${M2} possible outputs, so some output must be shared before we look at any arrow.`:`There are ${N2} inputs and ${M2} possible outputs.`);
   const status=lab.querySelector('[data-status]');
   if(clash){const [a,b]=clash,y=name(out[b]);status.textContent=`Irreversible: inputs ${bits(a,fn.n)} and ${bits(b,fn.n)} both give ${y}. Seeing ${y}, we cannot tell which input occurred.`}
   else if(k===N)status.textContent=verdict()==='bijection'?`Reversible: every one of the ${M2} possible outputs has exactly one arrow arriving. The function is a bijection; its inverse follows each arrow backward.`:`One-to-one: every output that occurs identifies its input, so the step can be undone. `+(keep.checked?`Only ${N} of the ${M2} possible ${width()}-bit outputs occur, so this is not a bijection of one fixed state space. Chapter 2 adds a target bit and XOR to obtain one.`:`Some ${width()}-bit outputs never occur (shown faint), so this is not a bijection of one fixed state space.`);
   else status.textContent=k?`Input ${bits(k-1,fn.n)} gives ${name(out[k-1])}, which no earlier input gave. ${N-k} input${N-k===1?'':'s'} left to check.`:'Check the inputs in order. The first time two arrows reach the same output, the function is irreversible.';
   next.disabled=done;lab.dataset.result=done?(clash?'irreversible':verdict()):'';lab.dataset.table=JSON.stringify(fn.table);
  }
  function step(){if(clash||k===outputs().length)return false;const y=outputs()[k];if(seen.has(y))clash=[seen.get(y),k];else{seen.set(y,k);k++}draw();return !clash&&k<outputs().length}
  function reset(){stop();k=0;seen=new Map;clash=null;draw()}
  function load(f){fn=f;reset()}
  const stop=runner(lab.querySelector('[data-run]'),()=>{if(clash||k===outputs().length){reset();return true}return step()},700);
  next.onclick=()=>{stop();step()};keep.onchange=reset;lab.querySelector('[data-reset]').onclick=reset;
  lab.querySelector('[data-new]').onclick=()=>{let f;do f=random();while(fn&&JSON.stringify(f.table)===JSON.stringify(fn.table)&&f.n===fn.n);keep.checked=false;load(f)};
  lab.querySelector('[data-example]').onclick=()=>{keep.checked=false;load(named[0])};
  load(named[0]);
 });
 document.querySelectorAll('[data-lab="nand-toffoli"]').forEach(lab=>{
  const svg=stage(lab,600,400,'A NAND circuit and the Toffoli circuit obtained from it'),next=lab.querySelector('[data-next]'),inputsBox=lab.querySelector('[data-inputs]');
  const int=(lo,hi)=>lo+Math.floor(Math.random()*(hi-lo+1)),names='abc';
  // A circuit is a list of NAND gates; each reads two distinct earlier signals (inputs first, then gates).
  function random(){
   for(;;){const n=int(2,3),g=int(2,4),gates=[];
    for(let k=0;k<g;k++){const pool=[...Array(n+k).keys()],recent=k?[n+k-1]:[];let a=Math.random()<.6&&recent.length?recent[0]:pool[int(0,pool.length-1)],b;do b=pool[int(0,pool.length-1)];while(b===a);gates.push([a,b].sort((x,y)=>x-y))}
    const used=new Set,visit=s=>{if(used.has(s))return;used.add(s);if(s>=n)gates[s-n].forEach(visit)};visit(n+g-1);
    if(used.size===n+g)return{n,gates}}
  }
  const example={n:2,gates:[[0,1],[0,2],[1,2],[3,4]]};
  let circuit,bits,shown,ops;
  const label2=(s,c=circuit)=>s<c.n?names[s]:`g${s-c.n+1}`;
  const classical=(c,x)=>{const v=[...x];c.gates.forEach(([a,b])=>v.push(1-(v[a]&v[b])));return v};
  // Reversible wires: inputs, one target per gate (starts at 1), and an answer bit (starts at 0).
  function reversible(c,x,count){const v=[...x,...c.gates.map(()=>1),0],ops=plan(c);ops.slice(0,count).forEach(o=>{if(o.cnot)v[v.length-1]^=v[c.n+c.gates.length-1];else{const [a,b]=c.gates[o.gate];v[c.n+o.gate]^=v[a]&v[b]}});return v}
  const plan=c=>[...c.gates.map((_,k)=>({gate:k})),{cnot:true},...c.gates.map((_,k)=>({gate:c.gates.length-1-k,undo:true}))];
  function verify(c,count){let agree=true,clean=true;for(let m=0;m<2**c.n;m++){const x=[...Array(c.n)].map((_,i)=>m>>(c.n-1-i)&1),f=classical(c,x).at(-1),v=reversible(c,x,count),g=c.gates.length;
    if(count>=g&&(count===g?v[c.n+g-1]:v.at(-1))!==f)agree=false;if(count===2*g+1&&(v.at(-1)!==f||v.slice(c.n,c.n+g).some(b=>b!==1)))clean=false}return{agree,clean}}
  function draw(){
   const {n,gates}=circuit,g=gates.length,values=classical(circuit,bits),top=40,lane=44,H1=top+(n+g)*lane-10;
   // Every signal has its own lane; gate k sits on lane n+k, so no wire passes behind a gate.
   const pos=[...Array(n+g).keys()].map(s=>[s<n?40:130+(s-n)*105,top+s*lane]),out=s=>s<n?pos[s][0]+14:pos[s][0]+43;
   const current=shown>0&&shown<=g?shown-1:-1,converted=Math.min(shown,g);
   svg.replaceChildren();node(svg,'text',{x:12,y:22,class:'lf-caption'},'NAND circuit');
   const wire=v=>v?'lf-wire one':'lf-wire';
   gates.forEach(([a,b],k)=>{const [gx,gy]=pos[n+k];[a,b].forEach((src,i)=>{const [,sy]=pos[src],iy=gy-10+20*i,mx=gx-16-10*i;node(svg,'path',{d:`M${out(src)} ${sy}H${mx}V${iy}H${gx}`,class:wire(values[src])})})});
   const [ox,oy]=pos[n+g-1];node(svg,'path',{d:`M${ox+44} ${oy}H${ox+70}`,class:wire(values.at(-1))});label(svg,ox+86,oy+5,values.at(-1),{class:'tint c-state'});
   for(let s=0;s<n;s++){const [x,y]=pos[s];node(svg,'circle',{cx:x,cy:y,r:13,class:'lf-node'});label(svg,x,y+5,names[s]);label(svg,x-26,y+5,bits[s],{class:'tint c-state'})}
   gates.forEach((_,k)=>{const [x,y]=pos[n+k];node(svg,'path',{d:`M${x} ${y-18}h16a18 18 0 0 1 0 36h-16z`,class:'lf-node'+(k===current?' checking':k<converted?' derived':'')});node(svg,'circle',{cx:x+39,cy:y,r:4,class:'lf-node'+(k===current?' checking':'')});label(svg,x+16,y-24,`g${k+1}`,{class:'lf-caption'})});
   // Reversible circuit below: one wire per input, per converted gate's target, and the answer bit once it is used.
   const list=plan(circuit).slice(0,shown),answer=shown>g,wires=[...Array(n).keys()].map(i=>({name:names[i],start:bits[i],index:i})).concat(gates.slice(0,converted).map((_,k)=>({name:`g${k+1}`,start:1,index:n+k}))).concat(answer?[{name:'answer',start:0,index:n+g}]:[]);
   const t0=H1+46,row=34,X=i=>150+i*(400/Math.max(1,2*g+1)),H=t0+wires.length*row+16,y=w=>t0+wires.indexOf(w)*row;
   svg.setAttribute('viewBox',`0 0 600 ${H}`);node(svg,'text',{x:12,y:t0-22,class:'lf-caption'},'Toffoli circuit (time runs left to right)');
   let state=reversible(circuit,bits,0);const segments=[state];list.forEach((_,i)=>segments.push(state=reversible(circuit,bits,i+1)));
   wires.forEach(w=>{const yy=y(w);node(svg,'text',{x:12,y:yy+5},`${w.name}`);node(svg,'text',{x:96,y:yy+5,'text-anchor':'end',class:'tint c-state'},String(w.start));
    segments.forEach((v,i)=>node(svg,'path',{d:`M${i?X(i-1)+0:104} ${yy}H${i<list.length?X(i):570}`,class:wire(v[w.index])}));node(svg,'text',{x:578,y:yy+5,class:'tint c-state'},String(segments.at(-1)[w.index]))});
   list.forEach((o,i)=>{const x=X(i),g2=node(svg,'g',i===shown-1?{class:'lf-new'}:{}),targetWire=o.cnot?wires.at(-1):wires.find(w=>w.index===n+o.gate),controls=o.cnot?[wires.find(w=>w.index===n+g-1)]:circuit.gates[o.gate].map(s=>wires.find(w=>w.index===s));
    const ys=[...controls.map(y),y(targetWire)];node(g2,'path',{d:`M${x} ${Math.min(...ys)}V${Math.max(...ys)}`,class:'lf-thin c-state',style:'stroke-width:1.8'});
    controls.forEach(w=>node(g2,'circle',{cx:x,cy:y(w),r:5,class:'lf-dot'}));node(g2,'circle',{cx:x,cy:y(targetWire),r:10,class:'lf-node'+(i===shown-1?' checking':'')});node(g2,'path',{d:`M${x-10} ${y(targetWire)}H${x+10}M${x} ${y(targetWire)-10}V${y(targetWire)+10}`,class:'lf-thin c-state',style:'stroke-width:1.6'});
    if(o.undo)label(g2,x,t0-6,'undo',{class:'lf-caption'})});
   inputsBox.replaceChildren(...bits.map((b,i)=>{const button=document.createElement('button');button.textContent=`${names[i]} = ${b}`;button.onclick=()=>{bits[i]^=1;draw()};return button}));
   const status=lab.querySelector('[data-status]'),o=list.at(-1),f=values.at(-1);
   if(!shown)status.textContent=`A random circuit of ${g} NAND gates on ${n} inputs. Its output is ${f} for the inputs chosen above. Convert it one gate at a time.`;
   else if(!o.cnot&&!o.undo){const [a,b]=gates[o.gate].map(s=>label2(s));status.textContent=`g${o.gate+1} = NAND(${a}, ${b}) becomes a Toffoli gate with controls ${a} and ${b} and a fresh target set to 1. The target becomes 1 ⊕ ${a}·${b}, which is NAND(${a}, ${b}). The controls are unchanged, so later gates can read ${a} and ${b} again without a copying gate.`+(o.gate===g-1?` The circuit is converted: target g${g} holds the answer ${f}, but the other targets still hold intermediate values.`:'')}
   else if(o.cnot)status.textContent=`A CNOT copies the answer from g${g} into a fresh bit set to 0. Next, the Toffoli gates are applied again in reverse order.`;
   else status.textContent=shown===2*g+1?`Uncomputed: every target is back to 1, and only the copied answer ${f} remains. The workspace is clean: this is uncomputation.`:`Applying the Toffoli gate for g${o.gate+1} again restores its target to 1, because each Toffoli gate is its own inverse.`;
   next.disabled=shown===2*g+1;const check=verify(circuit,shown);lab.dataset.agree=String(check.agree);lab.dataset.clean=shown===2*g+1?String(check.clean):'';lab.dataset.steps=String(shown);
  }
  function load(c){stop();circuit=c;bits=Array(c.n).fill(1);shown=0;draw()}
  const stop=runner(lab.querySelector('[data-run]'),()=>{if(shown===2*circuit.gates.length+1){shown=0;draw();return true}shown++;draw();return shown<2*circuit.gates.length+1},900);
  next.onclick=()=>{stop();shown++;draw()};
  lab.querySelector('[data-reset]').onclick=()=>{stop();shown=0;draw()};
  lab.querySelector('[data-new]').onclick=()=>load(random());
  lab.querySelector('[data-check]').onclick=()=>{const g=circuit.gates.length,{agree,clean}=verify(circuit,2*g+1),rows=2**circuit.n;lab.querySelector('[data-status]').textContent=agree&&clean?`Checked all ${rows} input combinations: the Toffoli circuit gives the same answer as the NAND circuit every time, and uncomputation returns every target to 1.`:'The circuits disagree on some input.';lab.dataset.agree=String(agree);lab.dataset.clean=String(clean)};
  load(example);
 });
 document.querySelectorAll('[data-lab="square-root"]').forEach(lab=>{
  const svg=stage(lab,680,330,'A step with weights a, b, c, d and its two-step paths'),sliders=['switch','stay-phase','switch-phase','one-phase'].map(k=>lab.querySelector(`[data-${k}]`));
  // Complex numbers are pairs [re, im]; a step is a 2×2 array w[i][k] = ⟨k|A|i⟩, the weight from i to k.
  const add=(a,b)=>[a[0]+b[0],a[1]+b[1]],mul=(a,b)=>[a[0]*b[0]-a[1]*b[1],a[0]*b[1]+a[1]*b[0]],scale=(a,s)=>[a[0]*s,a[1]*s],abs2=a=>a[0]**2+a[1]**2,conj=a=>[a[0],-a[1]],cis=t=>[Math.cos(t),Math.sin(t)];
  const div=(a,b)=>{const d=abs2(b);return[(a[0]*b[0]+a[1]*b[1])/d,(a[1]*b[0]-a[0]*b[1])/d]},root=([x,y])=>{const r=Math.hypot(x,y);return[Math.sqrt((r+x)/2),(y<0?-1:1)*Math.sqrt(Math.max(0,(r-x)/2))]};
  const two=A=>[0,1].map(i=>[0,1].map(k=>add(mul(A[i][0],A[0][k]),mul(A[i][1],A[1][k])))),gap=(A,B)=>[0,1].reduce((t,i)=>t+[0,1].reduce((u,k)=>u+abs2(add(A[i][k],scale(B[i][k],-1))),0),0);
  const num=v=>{const r=Math.round(v*1000)/1000;return Math.abs(r)<5e-4?0:r},show=z=>{const [x,y]=z.map(num),m=v=>String(Math.abs(v));if(!y)return(x<0?'−':'')+m(x);const im=(Math.abs(y)===1?'':m(y))+'i';return x?`${x<0?'−':''}${m(x)} ${y<0?'−':'+'} ${im}`:(y<0?'−':'')+im};
  // Target: from 0, stay √(1−p)·e^{iβ} and switch √p·e^{iγ}; from 1, switch √p·e^{i(φ−γ)} and stay −√(1−p)·e^{i(φ−β)}. Every slider setting is a valid step.
  function target(){const [p,b,g,f]=sliders.map(s=>Number(s.value)),st=Math.sqrt(1-p),sw=Math.sqrt(p),r=Math.PI/180;
   return[[scale(cis(b*r),st),scale(cis(g*r),sw)],[scale(cis((f-g)*r),sw),scale(cis((f-b)*r),-st)]]}
  // A = (B + sI)/t with s² = B(0→0)B(1→1) − B(0→1)B(1→0) and t² = B(0→0) + B(1→1) + 2s.
  function roots(B){const det=add(mul(B[0][0],B[1][1]),scale(mul(B[0][1],B[1][0]),-1)),tr=add(B[0][0],B[1][1]),s0=root(det),found=[];
   for(const s of [s0,scale(s0,-1)]){const t2=add(tr,scale(s,2));if(abs2(t2)<1e-12)continue;const t=root(t2),A=[0,1].map(i=>[0,1].map(k=>div(i===k?add(B[i][k],s):B[i][k],t)));
    for(const sign of [1,-1]){const R=A.map(r=>r.map(z=>scale(z,sign)));if(!found.some(F=>gap(F,R)<1e-12))found.push(R)}}
   return found}
  let B,list,A=null,start=0;
  // Follow the root nearest the previous one, so a, b, c, d change smoothly as the sliders move.
  function solve(jump){B=target();list=roots(B);const order=A?list.map((R,i)=>[gap(R,A),i]).sort((x,y)=>x[0]-y[0]):[[0,0]];A=list[jump?(order[0][1]+1)%list.length:order[0][1]];draw()}
  const sym=['a','b','c','d'],w=(i,k)=>A[i][k],name=(i,k)=>sym[2*i+k];
  function draw(){
   svg.replaceChildren();
   // State diagram, as in the figure above: loops carry the stay weights, arcs the switch weights.
   label(svg,160,26,'State diagram',{class:'lf-caption'});
   const n0=[95,165],n1=[225,165],mid=(n0[0]+n1[0])/2,tint=k=>k?'c-neg':'c-state';
   curve2(n0[0]-16,n0[1]-18,n0[0]-60,n0[1]-95,n0[0]+30,n0[1]-95,n0[0]+6,n0[1]-24,'c-state');
   curve2(n1[0]+16,n1[1]+18,n1[0]+60,n1[1]+95,n1[0]-30,n1[1]+95,n1[0]-6,n1[1]+24,'c-state');
   curve2(n0[0]+20,n0[1]-14,n0[0]+45,n0[1]-60,n1[0]-45,n1[1]-60,n1[0]-20,n1[1]-14,'c-neg');
   curve2(n1[0]-20,n1[1]+14,n1[0]-45,n1[1]+60,n0[0]+45,n0[1]+60,n0[0]+20,n0[1]+14,'c-neg');
   [[n0[0]-15,n0[1]-100,0,0,17],[mid,n0[1]-76,0,1,18],[mid,n1[1]+84,1,0,-18],[n1[0]+15,n1[1]+97,1,1,17]].forEach(([x,y,i,k,dy])=>{label(svg,x,y,name(i,k),{class:'tint '+tint(i!==k),style:'font-style:italic;font-size:17px'});label(svg,x,y+dy,show(w(i,k)),{class:'lf-caption'})});
   [[n0,'0'],[n1,'1']].forEach(([[x,y],t])=>{node(svg,'circle',{cx:x,cy:y,r:22,class:'lf-node'});label(svg,x,y+5,t)});
   node(svg,'path',{d:'M300 20V310',class:'lf-thin c-faint'});
   // Time-expanded diagram from the chosen start, with the two-step path sums at the end.
   const X=[340,445,550],Y=[110,230];label(svg,445,26,`Time-expanded diagram from ${start}`,{class:'lf-caption'});X.forEach((x,t)=>label(svg,x,70,`t = ${t}`,{class:'lf-caption'}));
   for(let s=0;s<2;s++)for(let a=0;a<2;a++)for(let b=0;b<2;b++){if(s===0&&a!==start)continue;const x1=X[s]+18,y1=Y[a],x2=X[s+1]-20,y2=Y[b];arrow(svg,x1,y1,x2,y2,tint(a!==b),1.6);
    const f=a===b?.5:.28,mx=x1+(x2-x1)*f,my=y1+(y2-y1)*f;label(svg,a===b?mx:mx+(b>a?12:12),a===b?my+(a?20:-8):my+(b>a?-2:12),name(a,b),{class:'tint '+tint(a!==b),style:'font-style:italic'})}
   X.forEach((x,t)=>Y.forEach((y,j)=>{const unused=t===0&&j!==start;node(svg,'circle',{cx:x,cy:y,r:16,class:'lf-node'+(unused?' lf-dim':'')});label(svg,x,y+5,String(j),unused?{class:'lf-dim'}:{})}));
   const formula=[['a² + bc','ab + bd'],['ca + dc','cb + d²']],T=two(A);
   [0,1].forEach(k=>{label(svg,584,Y[k]-4,formula[start][k],{'text-anchor':'start'});label(svg,584,Y[k]+15,`= ${show(T[start][k])}`,{'text-anchor':'start',class:'lf-caption'})});
   label(svg,445,300,`target B: ${show(B[start][0])} at 0, ${show(B[start][1])} at 1`,{class:'lf-caption'});
   // Equations and validity checks.
   const eq=[['a² + bc',0,0],['ab + bd',0,1],['ca + dc',1,0],['cb + d²',1,1]].map(([f,i,k])=>`${f} = ${show(T[i][k])}   (B from ${i} to ${k}: ${show(B[i][k])})`);
   const p0=abs2(w(0,0))+abs2(w(0,1)),p1=abs2(w(1,0))+abs2(w(1,1)),cross=add(mul(conj(w(0,0)),w(1,0)),mul(conj(w(0,1)),w(1,1)));
   lab.querySelector('[data-equations]').textContent=eq.join('\n');
   math(lab.querySelector('[data-status]'),`Square root ${list.indexOf(A)+1} of ${list.length}. All four two-step sums equal the weights of \\(B\\), so \\(A^2 = B\\). \\(A\\) is a valid step: \\(|a|^2 + |b|^2 = ${num(p0)}\\), \\(|c|^2 + |d|^2 = ${num(p1)}\\), and the cross-sum \\(a^* c + b^* d = ${show(cross)}\\).`+(list.length<4?' This \\(B\\) does nothing up to a common phase, so it has infinitely many square roots; for example, NOT, Hadamard, and the sign flip all square to doing nothing. The construction finds only two.':''));
   const [p,b,g,f]=sliders.map(s=>Number(s.value));lab.querySelector('[data-switch-out]').textContent=p.toFixed(2);['stay-phase','switch-phase','one-phase'].forEach((k,i)=>lab.querySelector(`[data-${k}-out]`).textContent=`${[b,g,f][i]}°`);
   lab.dataset.ok=String(list.every(R=>gap(two(R),B)<1e-12&&[0,1].every(r=>Math.abs(abs2(R[r][0])+abs2(R[r][1])-1)<1e-9)));lab.dataset.roots=String(list.length);lab.dataset.weights=JSON.stringify(A.flat().flat().map(num));
  }
  function curve2(x0,y0,x1,y1,x2,y2,x3,y3,tint){const g=node(svg,'g',{class:tint});node(g,'path',{d:`M${x0} ${y0}C${x1} ${y1} ${x2} ${y2} ${x3} ${y3}`,class:'lf-line',style:'stroke-width:1.6'});const dx=x3-x2,dy=y3-y2,l=Math.hypot(dx,dy),ux=dx/l,uy=dy/l,h=9;node(g,'path',{d:`M${x3} ${y3}L${x3-h*ux+h*.42*uy} ${y3-h*uy-h*.42*ux}L${x3-h*ux-h*.42*uy} ${y3-h*uy+h*.42*ux}Z`,class:'lf-head'})}
  sliders.forEach(s=>s.oninput=()=>solve(false));
  const presets={not:[1,0,0,0],hadamard:[.5,0,0,0],none:[0,0,0,180],sign:[0,0,0,0]};
  lab.querySelectorAll('[data-preset]').forEach(b=>b.onclick=()=>{presets[b.dataset.preset].forEach((v,i)=>sliders[i].value=v);A=null;solve(false)});
  lab.querySelector('[data-another]').onclick=()=>solve(true);
  lab.querySelectorAll('[data-start]').forEach(b=>b.onclick=()=>{start=Number(b.dataset.start);draw()});
  solve(false);
 });
 document.querySelectorAll('[data-lab="adjoint"]').forEach(lab=>{
  const svg=stage(lab,600,440,'A vector, its images under A dagger then A, and under A then A dagger'),entries=[...lab.querySelectorAll('[data-entry]')],angle=lab.querySelector('[data-psi]');
  // Real 2×2 matrices act on column vectors; for real entries the adjoint is the transpose.
  const apply=(M,v)=>[M[0][0]*v[0]+M[0][1]*v[1],M[1][0]*v[0]+M[1][1]*v[1]],mm=(P,Q)=>[0,1].map(i=>[0,1].map(k=>P[i][0]*Q[0][k]+P[i][1]*Q[1][k])),T=M=>[[M[0][0],M[1][0]],[M[0][1],M[1][1]]];
  const r=v=>{const x=Math.round(v*100)/100;return Object.is(x,-0)||Math.abs(x)<.005?'0':String(x)},tex=M=>`\\begin{pmatrix}${r(M[0][0])}&${r(M[0][1])}\\\\${r(M[1][0])}&${r(M[1][1])}\\end{pmatrix}`,col=v=>`\\begin{pmatrix}${r(v[0])}\\\\${r(v[1])}\\end{pmatrix}`;
  const dir=v=>Math.atan2(v[1],v[0]),between=(u,v)=>{let d=dir(v)-dir(u);while(d>Math.PI)d-=2*Math.PI;while(d<-Math.PI)d+=2*Math.PI;return d};
  let t=2,cancel=()=>{};
  const matrix=()=>[[Number(entries[0].value),Number(entries[1].value)],[Number(entries[2].value),Number(entries[3].value)]];
  function draw(){
   const A=matrix(),D=T(A),psi=[Math.cos(angle.value*Math.PI/180),Math.sin(angle.value*Math.PI/180)];
   const orange=[psi,apply(D,psi),apply(A,apply(D,psi))],green=[psi,apply(A,psi),apply(D,apply(A,psi))];
   // Within each stage the vector slides from one image to the next.
   const at=(path,t)=>{const s=Math.min(1,Math.floor(t)),f=t-s;if(t>=2)return path[2];const [u,v]=[path[s],path[s+1]];return[u[0]+(v[0]-u[0])*f,u[1]+(v[1]-u[1])*f]};
   const all=[...orange,...green],reach=Math.max(1,...all.map(v=>Math.hypot(...v))),cx=300,cy=220,unit=190/reach,P=v=>[cx+unit*v[0],cy-unit*v[1]];
   svg.replaceChildren();
   node(svg,'path',{d:`M${cx-210} ${cy}H${cx+210}M${cx} ${cy+200}V${cy-200}`,class:'lf-thin c-axis'});label(svg,cx+226,cy+5,'|0⟩');label(svg,cx,cy-206,'|1⟩');
   node(svg,'circle',{cx,cy,r:unit,class:'lf-ring'});
   const ray=v=>{const l=Math.hypot(...v)||1;return[v[0]/l*reach*1.05,v[1]/l*reach*1.05]};node(svg,'path',{d:`M${cx} ${cy}L${P(ray(psi))}`,class:'lf-thin lf-dash c-faint'});
   if(t>=1){[[orange[1],'c-orange'],[green[1],'c-green']].forEach(([v,c])=>{const g=arrow(svg,cx,cy,...P(v),c,1.6);g.classList.add('lf-dash');g.style.opacity=.55})}
   const arc=(v,radius,c,name)=>{const a=dir(psi),d=between(psi,v);if(Math.abs(d)<.005)return;const b=a+d,[x1,y1]=[cx+radius*Math.cos(a),cy-radius*Math.sin(a)],[x2,y2]=[cx+radius*Math.cos(b),cy-radius*Math.sin(b)];
    node(svg,'path',{d:`M${x1} ${y1}A${radius} ${radius} 0 0 ${d>0?0:1} ${x2} ${y2}`,class:'lf-thin '+c,style:'stroke-width:1.8'});const m=a+d/2;label(svg,cx+(radius+16)*Math.cos(m),cy-(radius+16)*Math.sin(m)+5,name,{class:'tint '+c})};
   if(t>=2){arc(orange[2],Math.min(unit+44,170),'c-orange','α');arc(green[2],Math.min(unit+80,200),'c-green','β')}
   const o=at(orange,t),g=at(green,t);arrow(svg,cx,cy,...P(o),'c-orange',3);arrow(svg,cx,cy,...P(g),'c-green',3);arrow(svg,cx,cy,...P(psi),'c-state',3);
   const tag=(v,text,c)=>{const [x,y]=P(v),l=Math.hypot(x-cx,y-cy)||1;label(svg,x+(x-cx)/l*28,y+(y-cy)/l*20+5,text,{class:'tint '+c})};
   tag(psi,'ψ','c-state');const same=Math.hypot(orange[2][0]-green[2][0],orange[2][1]-green[2][1])<1e-6;if(t>=2){if(same)tag(orange[2],'AA†ψ = A†Aψ','c-state');else{tag(orange[2],'AA†ψ','c-orange');tag(green[2],'A†Aψ','c-green')}}else if(t>=1){tag(orange[1],'A†ψ','c-orange');tag(green[1],'Aψ','c-green')}
   const AD=mm(A,D),DA=mm(D,A),alpha=between(psi,orange[2])*180/Math.PI,beta=between(psi,green[2])*180/Math.PI,unitary=[0,1].every(i=>[0,1].every(k=>Math.abs(DA[i][k]-(i===k))<1e-9));
   math(lab.querySelector('[data-state]'),`\\(A=${tex(A)}\\), \\(A^\\dagger=${tex(D)}\\), \\(AA^\\dagger=${tex(AD)}\\), \\(A^\\dagger A=${tex(DA)}\\). The rightmost matrix acts first.`);
   math(lab.querySelector('[data-chains]'),`\\(\\ket\\psi=${col(psi)}\\xrightarrow{A^\\dagger}${col(orange[1])}\\xrightarrow{A}AA^\\dagger\\ket\\psi=${col(orange[2])}\\), and \\(\\ket\\psi\\xrightarrow{A}${col(green[1])}\\xrightarrow{A^\\dagger}A^\\dagger A\\ket\\psi=${col(green[2])}\\).`);
   lab.querySelector('[data-status]').textContent=unitary?'A is unitary: A†A = AA† = I, so both orders return ψ exactly. The adjoint undoes A.':`Angles from ψ: α ≈ ${Math.abs(alpha).toFixed(1)}° for AA†ψ, β ≈ ${Math.abs(beta).toFixed(1)}° for A†Aψ. `+([0,1].every(i=>[0,1].every(k=>Math.abs(AD[i][k]-DA[i][k])<1e-9))?'Here AA† = A†A, so both orders agree, but neither is the identity: the adjoint does not undo A.':'The two orders give different results, and neither restores ψ: A is not unitary, so A† is not its inverse.');
   entries.forEach(e=>e.previousElementSibling&&(e.previousElementSibling.textContent=r(Number(e.value))));lab.querySelector('[data-psi-out]').textContent=`${Number(angle.value).toFixed(1)}°`;
   lab.dataset.alpha=String(Math.abs(alpha));lab.dataset.beta=String(Math.abs(beta));lab.dataset.unitary=String(unitary);
  }
  const presets={shear:[1,1,0,1],rotation:[.8,-.6,.6,.8],stretch:[2,0,0,.5],squeeze:[1.5,.5,.5,.5]};
  lab.querySelectorAll('[data-preset]').forEach(b=>b.onclick=()=>{cancel();const p=b.dataset.preset==='random'?[0,0,0,0].map(()=>Math.round((Math.random()*4-2)*10)/10):presets[b.dataset.preset];entries.forEach((e,i)=>e.value=p[i]);t=2;draw()});
  lab.querySelector('[data-play]').onclick=()=>{cancel();t=0;cancel=tween(2400,s=>{t=2*s;draw()},()=>{t=2;draw()})};
  [...entries,angle].forEach(e=>e.oninput=()=>{cancel();t=2;draw()});
  draw();
 });
 document.querySelectorAll('[data-lab="parallelism"]').forEach(lab=>{
  const svg=stage(lab,640,280,'Action of U_f on a superposition of inputs');
  const dropdown=lab.querySelector('[data-function-menu]');
  const fnToggle=lab.querySelector('[data-fn-toggle]');
  const fnCurrent=lab.querySelector('[data-fn-current]');
  const fnList=lab.querySelector('[data-fn-list]');
  const select=lab.querySelector('[data-function]');
  const forwardBtn=lab.querySelector('[data-forward]');
  const parallelBtn=lab.querySelector('[data-parallel]');
  const resetBtn=lab.querySelector('[data-reset]');
  const stateEl=lab.querySelector('[data-state]');
  const statusEl=lab.querySelector('[data-status]');

  const tables={
   and: [0,0,0,1],
   xor: [0,1,1,0],
   or:  [0,1,1,1],
   nand:[1,1,1,0],
   first:[0,0,1,1],
   zero:[0,0,0,0],
   one: [1,1,1,1]
  };
  const fnDefs={
   and: 'f(x_1, x_2) = x_1 \\land x_2',
   xor: 'f(x_1, x_2) = x_1 \\oplus x_2',
   or:  'f(x_1, x_2) = x_1 \\lor x_2',
   nand:'f(x_1, x_2) = \\neg(x_1 \\land x_2)',
   first:'f(x_1, x_2) = x_1',
   zero:'f(x) = 0',
   one: 'f(x) = 1'
  };
  const fnNames={
   and: 'AND',
   xor: 'XOR',
   or:  'OR',
   nand:'NAND',
   first:'First bit',
   zero:'Constant 0',
   one: 'Constant 1'
  };
  const bits=['00','01','10','11'];
  let fName=select?.value||'and';
  let f=tables[fName]||tables.and;
  let termDone=[false,false,false,false];
  let termPos=[0,0,0,0];
  let activeTerm=null;
  let isParallel=false;
  let cancel=()=>{};

  // Typeset menu items if MathJax is available
  if(fnList && window.MathJax?.typesetPromise){
   const mj=window.MathJax;
   (mj.startup?.promise||Promise.resolve()).then(()=>{
    mj.typesetPromise([fnList]);
   }).catch(()=>{});
  }

  function selectFunction(val){
   cancel();
   fName=val;
   f=tables[fName]||tables.and;
   if(select) select.value=val;
   if(fnCurrent) math(fnCurrent, `\\(\\text{${fnNames[val]||val}: } ${fnDefs[val]||val}\\)`);
   if(fnList){
    fnList.querySelectorAll('li').forEach(li=>{
     const isSel=li.querySelector('button')?.dataset.val===val;
     li.setAttribute('aria-selected', isSel?'true':'false');
    });
   }
   if(dropdown){
    dropdown.classList.remove('open');
    fnToggle?.setAttribute('aria-expanded','false');
   }
   termPos=[0,0,0,0];
   termDone=[false,false,false,false];
   activeTerm=null;
   isParallel=false;
   draw();
   updateButtons();
   updateState();
   updateStatus(`Selected function <strong>${fnNames[val]||val}</strong>: \\(${fnDefs[val]}\\). Upper qubits in superposition \\(\\frac{1}{2}\\sum_{x}\\ket{x}\\), target in \\(\\ket{0}\\).`);
  }

  if(fnToggle && dropdown){
   fnToggle.onclick=(e)=>{
    e.stopPropagation();
    const isOpen=dropdown.classList.toggle('open');
    fnToggle.setAttribute('aria-expanded', isOpen?'true':'false');
   };
   document.addEventListener('click', (e)=>{
    if(!dropdown.contains(e.target)){
     dropdown.classList.remove('open');
     fnToggle.setAttribute('aria-expanded','false');
    }
   });
   document.addEventListener('keydown', (e)=>{
    if(e.key==='Escape' && dropdown.classList.contains('open')){
     dropdown.classList.remove('open');
     fnToggle.setAttribute('aria-expanded','false');
     fnToggle.focus();
    }
   });
  }

  if(fnList){
   fnList.querySelectorAll('button[data-val]').forEach(btn=>{
    btn.onclick=(e)=>{
     e.stopPropagation();
     selectFunction(btn.dataset.val);
    };
   });
  }

  function updateStatus(text){if(statusEl)math(statusEl,text)}
  function updateState(){
   if(!stateEl)return;
   const doneCount=termDone.filter(Boolean).length;
   if(doneCount===0 && activeTerm===null && !isParallel){
    math(stateEl,`State: \\(\\ket{\\psi} = \\left(\\frac{\\ket{00}+\\ket{01}+\\ket{10}+\\ket{11}}{2}\\right)\\ket{0} = \\frac{1}{2}\\sum_{x\\in\\{0,1\\}^2}\\ket{x}\\ket{0}\\)`);
   } else if(doneCount===4){
    math(stateEl,`State: \\(\\ket{\\psi} = \\frac{1}{2}\\bigl(\\ket{00}\\ket{${f[0]}} + \\ket{01}\\ket{${f[1]}} + \\ket{10}\\ket{${f[2]}} + \\ket{11}\\ket{${f[3]}}\\bigr) = \\frac{1}{2}\\sum_{x\\in\\{0,1\\}^2}\\ket{x}\\ket{f(x)}\\)`);
   } else {
    const terms=bits.map((b,i)=>`\\ket{${b}}\\ket{${termDone[i]?f[i]:'0'}}`);
    math(stateEl,`State: \\(\\ket{\\psi} = \\frac{1}{2}\\bigl(${terms.join(' + ')}\\bigr)\\)`);
   }
  }

  function updateButtons(){
   const doneCount=termDone.filter(Boolean).length;
   const busy=activeTerm!==null || isParallel;
   if(forwardBtn){
    forwardBtn.disabled=busy || doneCount===4;
    if(doneCount===4) forwardBtn.textContent='All 4 terms evaluated';
    else forwardBtn.textContent=`Forward term ${doneCount+1} of 4 (|${bits[doneCount]}⟩)`;
   }
   if(parallelBtn){
    parallelBtn.disabled=busy || doneCount===4;
    if(doneCount===4) parallelBtn.textContent='Parallel evaluation complete';
    else parallelBtn.textContent='Pass all terms in parallel';
   }
  }

  function draw(){
   svg.setAttribute('viewBox','0 0 640 280');
   svg.replaceChildren();

   const isBusy=activeTerm!==null || isParallel;
   const allDone=termDone.every(Boolean);

   // Wire coordinates
   const y0=75, y1=115, y2=185;

   // 1. Background Zones
   // Input superposition zone on upper qubits
   node(svg,'rect',{x:98,y:48,width:172,height:80,rx:6,class:'lf-tag',style:'fill:#f3f7f5;stroke:#cde0d7;stroke-dasharray:4 3'});
   label(svg,184,42,'Superposition on upper qubits',{'data-tex':'\\text{Superposition on upper qubits: } \\tfrac{1}{2}\\sum_x\\ket{x}',class:'lf-caption tint c-state',style:'font-size:11px;font-weight:600'});

   // Output zone on right
   node(svg,'rect',{x:388,y:48,width:224,height:156,rx:6,class:'lf-tag',style:'fill:#f5f8fa;stroke:#d0dee5;stroke-dasharray:4 3'});
   label(svg,500,42,'Output Superposition',{'data-tex':'\\text{Output Superposition: } \\tfrac{1}{2}\\sum_x\\ket{x}\\ket{f(x)}',class:'lf-caption tint c-state',style:'font-size:11px;font-weight:600'});

   // 2. Quantum Circuit Wires
   // Wire labels on left
   label(svg,18,y0+4,'|0⟩',{'data-tex':'\\ket{0}',class:'lf-caption',style:'font-weight:600'});
   label(svg,18,y1+4,'|0⟩',{'data-tex':'\\ket{0}',class:'lf-caption',style:'font-weight:600'});
   label(svg,18,y2+4,'|0⟩',{'data-tex':'\\ket{0}',class:'lf-caption',style:'font-weight:600'});

   // Wires
   node(svg,'path',{d:`M28 ${y0}H620 M28 ${y1}H620 M28 ${y2}H620`,class:'lf-wire'});

   // Wire names / register annotations
   label(svg,28,y0-14,'x₁',{'data-tex':'x_1',class:'lf-caption',style:'font-size:11px'});
   label(svg,28,y1-14,'x₂',{'data-tex':'x_2',class:'lf-caption',style:'font-size:11px'});
   label(svg,28,y2-14,'target y',{'data-tex':'y',class:'lf-caption tint c-teal',style:'font-size:11px'});

   // Hadamard Gates on upper wires
   node(svg,'rect',{x:52,y:y0-12,width:28,height:24,rx:3,class:'lf-node derived'});
   label(svg,66,y0+5,'H',{'data-tex':'H',style:'font-size:12px;font-weight:bold'});
   node(svg,'rect',{x:52,y:y1-12,width:28,height:24,rx:3,class:'lf-node derived'});
   label(svg,66,y1+5,'H',{'data-tex':'H',style:'font-size:12px;font-weight:bold'});

   // 3. Oracle U_f Block
   const ufLeft=295, ufWidth=75, ufTop=55, ufHeight=145;
   const ufMidX=ufLeft+ufWidth/2;
   const ufClass='lf-node'+(isBusy?' checking':allDone?' derived':'');
   node(svg,'rect',{x:ufLeft,y:ufTop,width:ufWidth,height:ufHeight,rx:6,class:ufClass});
   label(svg,ufMidX,y0-4,'U_f',{'data-tex':'U_f',style:'font-size:18px;font-weight:bold'});

   // Internal controls and target connection inside U_f
   node(svg,'path',{d:`M${ufMidX} ${y0}V${y2}`,class:'lf-thin c-state'});
   node(svg,'circle',{cx:ufMidX,cy:y0,r:3.5,class:'lf-dot'});
   node(svg,'circle',{cx:ufMidX,cy:y1,r:3.5,class:'lf-dot'});
   // XOR symbol on wire 2 inside U_f
   node(svg,'circle',{cx:ufMidX,cy:y2,r:8,class:'lf-thin c-state',style:'fill:white'});
   node(svg,'path',{d:`M${ufMidX-8} ${y2}H${ufMidX+8} M${ufMidX} ${y2-8}V${y2+8}`,class:'lf-thin c-state'});

   // Readout inside U_f when active
   if(activeTerm!==null){
    const actX=bits[activeTerm], actF=f[activeTerm];
    label(svg,ufMidX,150,`f(${actX})=${actF}`,{'data-tex':`f(${actX})=${actF}`,class:actF===1?'tint c-neg':'tint c-teal',style:'font-size:11px;font-weight:bold'});
   }

   // 4. Term Packets / Tokens
   for(let i=0;i<4;i++){
    const p=termPos[i];
    const xIn=118+i*38;
    const xGate=ufMidX;
    const xOut=415+i*48;

    let curX;
    if(p<=0.5) curX=xIn+(xGate-xIn)*(p/0.5);
    else curX=xGate+(xOut-xGate)*((p-0.5)/0.5);

    const isCurrentActive=activeTerm===i;
    const isDone=termDone[i];
    const inGate=p>0.35 && p<0.65;

    // Token Card
    const cardW=32;
    const cardTop=y0-14;
    const cardH=(p>0.45||isDone)?(y2-cardTop+14):(y1-cardTop+14);

    let cardClass='lf-cell';
    if(isCurrentActive || (isParallel && inGate)) cardClass+=' checking';
    else if(isDone) cardClass+=' visited';

    node(svg,'rect',{x:curX-cardW/2,y:cardTop,width:cardW,height:cardH,rx:5,class:cardClass});

    // Bit labels on upper wires
    label(svg,curX,y0+4,bits[i][0],{class:'lf-caption',style:'font-weight:bold;font-size:12px'});
    label(svg,curX,y1+4,bits[i][1],{class:'lf-caption',style:'font-weight:bold;font-size:12px'});

    // Amplitude above token
    if(p<0.3 || isDone){
     label(svg,curX,cardTop-6,'+½',{'data-tex':'+\\tfrac{1}{2}',class:'lf-caption',style:'font-size:10px'});
    }

    // Target bit on wire 2 once inside or past U_f
    if(p>0.45 || isDone){
     const targetBit=isDone || p>0.5 ? f[i] : (inGate ? f[i] : 0);
     const targetClass=targetBit===1?'tint c-neg':'tint c-teal';
     node(svg,'circle',{cx:curX,cy:y2,r:6,class:targetBit===1?'lf-tag used':'lf-tag'});
     label(svg,curX,y2+4,String(targetBit),{class:targetClass,style:'font-size:11px;font-weight:bold'});

     // Ket label below token
     const ketTex=`\\ket{${bits[i]}}\\ket{${targetBit}}`;
     label(svg,curX,cardTop+cardH+14,`|${bits[i]}⟩|${targetBit}⟩`,{'data-tex':ketTex,class:targetClass,style:'font-size:11px;font-weight:bold'});
    } else {
     // Ket label below upper-qubit token
     label(svg,curX,cardTop+cardH+14,`|${bits[i]}⟩`,{'data-tex':`\\ket{${bits[i]}}`,class:'lf-caption',style:'font-size:11px;font-weight:bold'});
    }
   }

   // 5. Bottom pedagogical banner
   node(svg,'rect',{x:28,y:248,width:584,height:24,rx:4,class:'lf-tag'});
   label(svg,320,264,'Forwarding term-by-term visualizes linearity. The physical gate U_f evaluates all 4 terms in parallel.',{class:'lf-caption tint c-state',style:'font-size:10.5px;font-style:italic;text-anchor:middle'});

   typesetSvg(svg);
  }

  function forwardOneTerm(){
   cancel();
   const idx=termDone.indexOf(false);
   if(idx===-1)return;
   activeTerm=idx;
   updateButtons();
   updateState();
   updateStatus(`Term \\(\\ket{${bits[idx]}}\\) on the upper qubits enters \\(U_f\\) with target \\(\\ket{0}\\). Computing \\(f(${bits[idx]}) = ${f[idx]}\\)...`);

   cancel=tween(900,t=>{
    termPos[idx]=t;
    draw();
   },()=>{
    termPos[idx]=1;
    termDone[idx]=true;
    activeTerm=null;
    draw();
    updateButtons();
    updateState();
    const count=termDone.filter(Boolean).length;
    if(count===4){
     updateStatus(`<strong>All 4 terms evaluated.</strong> Every input \\(x\\) on the upper qubits is now paired with its output \\(f(x)\\) on the target qubit in the parallel state \\(\\frac{1}{2}\\sum_{x}\\ket{x}\\ket{f(x)}\\).`);
    } else {
     updateStatus(`Term \\(\\ket{${bits[idx]}}\\) emerged from \\(U_f\\) as \\(\\ket{${bits[idx]}}\\ket{${f[idx]}}\\). ${f[idx]===1?'The target qubit flipped from \\(\\ket{0}\\) to \\(\\ket{1}\\) because \\(f('+bits[idx]+')=1\\).':'The target qubit remained \\(\\ket{0}\\) because \\(f('+bits[idx]+')=0\\).'}`);
    }
   });
  }

  function applyAllParallel(){
   cancel();
   isParallel=true;
   activeTerm=null;
   updateButtons();
   updateState();
   updateStatus(`<strong>Quantum parallelism:</strong> All 4 terms of the superposition pass through \\(U_f\\) simultaneously in a single unitary execution!`);

   const initialPos=[...termPos];
   cancel=tween(1000,t=>{
    for(let i=0;i<4;i++){
     if(!termDone[i]){
      termPos[i]=initialPos[i]+(1-initialPos[i])*t;
     }
    }
    draw();
   },()=>{
    termPos=[1,1,1,1];
    termDone=[true,true,true,true];
    isParallel=false;
    draw();
    updateButtons();
    updateState();
    updateStatus(`<strong>Quantum parallelism in a single step:</strong> The oracle \\(U_f\\) transformed the entire input superposition \\(\\frac{1}{2}\\sum_{x}\\ket{x}\\ket{0}\\) on the upper qubits into \\(\\frac{1}{2}\\sum_{x}\\ket{x}\\ket{f(x)}\\) simultaneously.`);
   });
  }

  function resetAll(){
   cancel();
   activeTerm=null;
   isParallel=false;
   const initialPos=[...termPos];
   cancel=tween(350,t=>{
    for(let i=0;i<4;i++) termPos[i]=initialPos[i]*(1-t);
    draw();
   },()=>{
    termPos=[0,0,0,0];
    termDone=[false,false,false,false];
    draw();
    updateButtons();
    updateState();
    updateStatus(`The upper two qubits are in the equal superposition \\(\\frac{1}{2}\\sum_x\\ket{x}\\), while the lower qubit is the target \\(\\ket{0}\\). Click <strong>Forward term through \\(U_f\\)</strong> to watch each basis term pass through the oracle one by one, or <strong>Pass all terms in parallel</strong> to evaluate the entire superposition simultaneously.`);
   });
  }

  if(forwardBtn) forwardBtn.onclick=forwardOneTerm;
  if(parallelBtn) parallelBtn.onclick=applyAllParallel;
  if(resetBtn) resetBtn.onclick=resetAll;
  if(select) select.onchange=()=>{
   selectFunction(select.value);
  };

  // Initial setup
  draw();
  updateButtons();
  updateState();
  updateStatus(`The upper two qubits are in the equal superposition \\(\\frac{1}{2}\\sum_x\\ket{x}\\), while the lower qubit is the target \\(\\ket{0}\\). Click <strong>Forward term through \\(U_f\\)</strong> to watch each basis term pass through the oracle one by one, or <strong>Pass all terms in parallel</strong> to evaluate the entire superposition simultaneously.`);
 });
 document.querySelectorAll('[data-lab="parallel"]').forEach(lab=>{
  const svg=stage(lab,600,300,'Amplitudes of input and target configurations during a parallel evaluation'),choice=lab.querySelector('[data-function]'),next=lab.querySelector('[data-next]');
  const bits=(v,n)=>v.toString(2).padStart(n,'0'),int=(lo,hi)=>lo+Math.floor(Math.random()*(hi-lo+1));
  const tables={and:[0,0,0,1],xor:[0,1,1,0],zero:[0,0,0,0],first:[0,0,1,1]};
  let f,n,stage2,amp,ampDisp=null,known,runs,note='',last=null,targetVal=null,pos=0,cancel=()=>{};
  function computeAmps(s){const N=2**n;return[...Array(N)].map((_,x)=>[s===0?(x===0?1:0):s===1?1/Math.sqrt(N):(f[x]?0:1/Math.sqrt(N)),s===2&&f[x]?1/Math.sqrt(N):0])}
  function prepare(s){stage2=s;amp=computeAmps(s);last=null;targetVal=null}
  function sample(){let r=Math.random();for(let x=0;x<amp.length;x++)for(const y of [0,1]){r-=amp[x][y]**2;if(r<=0)return[x,y]}return[amp.length-1,f[amp.length-1]]}
  function transitionTo(targetPos,targetAmp,ms,onDone){
   cancel();
   const fromPos=pos,fromAmp=ampDisp?ampDisp.map(r=>[...r]):amp.map(r=>[...r]);
   cancel=tween(ms||450,t=>{
    pos=fromPos+(targetPos-fromPos)*t;
    ampDisp=fromAmp.map((r,x)=>r.map((val,k)=>val+(targetAmp[x][k]-val)*t));
    draw();
   },()=>{
    pos=targetPos;
    ampDisp=targetAmp.map(r=>[...r]);
    onDone?.();
    draw();
   });
  }
  function draw(){
   const N=2**n,wireSpace=n>2?22:26,wireY=Array.from({length:n+1},(_,i)=>22+i*wireSpace);
   const divY=wireY[n]+16,top=divY+36,row=n>2?24:28,H=top+N*row+16;
   svg.setAttribute('viewBox',`0 0 600 ${H}`);svg.replaceChildren();
   const stageX=[46,116,204,275];
   const s0=Math.min(2,Math.floor(pos)),s1=Math.min(3,Math.ceil(pos)),frac=pos-s0;
   const curX=stageX[s0]+(stageX[s1]-stageX[s0])*frac;
   const sub=k=>['₁','₂','₃'][k-1]||String(k);
   const ufTop=wireY[0]-11,ufH=wireY[n]-wireY[0]+22;
   const ufAct=pos>=1.3&&pos<2,ufDone=pos>=2;
   const A=ampDisp||amp;
   // Circuit wires and gates
   for(let i=0;i<=n;i++){
    const y=wireY[i],isInput=i<n,isTarget=i===n,isMeasured=last!=null||(isTarget&&targetVal!=null);
    label(svg,18,y+4,'|0⟩',{'data-tex':'\\ket{0}',class:'lf-caption',style:'font-weight:600'});
    node(svg,'path',{d:`M28 ${y}H219`,class:'lf-wire'});
    const actEnd=Math.min(curX,219);
    if(actEnd>28)node(svg,'path',{d:`M28 ${y}H${actEnd}`,class:'lf-wire one'});
    if(isInput){
     const hAct=pos>=0.3&&pos<1,hDone=pos>=1;
     node(svg,'rect',{x:63,y:y-9,width:26,height:18,rx:3,class:'lf-node'+(hAct?' checking':hDone?' derived':'')});
     label(svg,76,y+4,'H',{'data-tex':'H',style:'font-size:11px;font-weight:bold'});
    }
    node(svg,'rect',{x:219,y:y-9,width:26,height:18,rx:3,class:'lf-node'+(pos>=2.4&&isMeasured?' checking':'')});
    node(svg,'path',{d:`M225 ${y+4}A6 6 0 0 1 237 ${y+4}M231 ${y+3}L236 ${y-4}`,class:'lf-thin c-state'});
    if(pos>2.2){
     const cEnd=Math.min(curX,275);
     if(cEnd>245)node(svg,'path',{d:`M245 ${y-2}H${cEnd} M245 ${y+2}H${cEnd}`,class:'lf-wire'+(pos>=2.8&&isMeasured?' one':'')});
    }
    let outTxt=isInput?`x${sub(i+1)}`:'f(x)',outTex=isInput?`x_{${i+1}}`:'f(x)',outClass='lf-caption';
    if(pos>=2.5&&last){outTxt=isInput?`x${sub(i+1)}=${bits(last[0],n)[i]}`:`f(x)=${last[1]}`;outTex=isInput?`x_{${i+1}}=${bits(last[0],n)[i]}`:`f(x)=${last[1]}`;outClass='tint c-neg'}
    else if(pos>=2.5&&isTarget&&targetVal!=null){outTxt=`f(x)=${targetVal}`;outTex=`f(x)=${targetVal}`;outClass='tint c-teal'}
    label(svg,282,y+4,outTxt,{'data-tex':outTex,'text-anchor':'start',class:outClass,style:'font-size:11px'+(isMeasured&&pos>=2.5?';font-weight:bold':'')});
   }
   node(svg,'rect',{x:138,y:ufTop,width:44,height:ufH,rx:4,class:'lf-node'+(ufAct?' checking':ufDone?' derived':'')});
   label(svg,160,(wireY[0]+wireY[n])/2+5,'U_f',{'data-tex':'U_f',style:'font-size:14px;font-weight:bold'});
   node(svg,'path',{d:`M${curX} ${ufTop}V${ufTop+ufH}`,class:'lf-thin lf-dash c-neg'});
   // Circuit stage readout card
   node(svg,'rect',{x:360,y:ufTop,width:225,height:ufH,rx:5,class:'lf-track'});
   label(svg,472,ufTop+13,'Circuit State',{class:'lf-caption'});
   let stName='',stTex='',stSub='',stClass='tint c-state';
   if(pos>=2.5&&last){stName=`Collapsed: |${bits(last[0],n)}⟩|${last[1]}⟩`;stTex=`\\ket{${bits(last[0],n)}}\\ket{${last[1]}}`;stSub=`Observed x=${bits(last[0],n)}, f(x)=${last[1]}`;stClass='tint c-neg'}
   else if(pos>=2.5&&targetVal!=null){stName=`Target: |${targetVal}⟩`;stTex=`\\text{target } \\ket{${targetVal}}`;stSub=`Superposition with f(x)=${targetVal}`;stClass='tint c-teal'}
   else if(pos<0.6){stName='|0...0⟩ |0⟩';stTex=`\\ket{${'0'.repeat(n)}}\\ket{0}`;stSub='Inputs and target initialized to |0⟩'}
   else if(pos<1.6){stName=`(1/√${N}) ∑ |x⟩ |0⟩`;stTex=`\\tfrac{1}{\\sqrt{${N}}}\\sum_x \\ket{x}\\ket{0}`;stSub='Superposition of all inputs'}
   else{stName=`(1/√${N}) ∑ |x⟩ |f(x)⟩`;stTex=`\\tfrac{1}{\\sqrt{${N}}}\\sum_x \\ket{x}\\ket{f(x)}`;stSub='Parallel evaluation state'}
   label(svg,472,ufTop+(ufH>55?30:26),stName,{'data-tex':stTex,'data-max-width':210,class:stClass,style:'font-weight:bold;font-size:13px'});
   if(ufH>55)label(svg,472,ufTop+46,stSub,{class:'lf-caption',style:'font-size:10.5px'});
   // Divider between circuit and amplitudes
   node(svg,'path',{d:`M18 ${divY}H582`,class:'lf-thin lf-dash c-faint'});
   // Lower section: amplitudes and truth table
   label(svg,65,top-14,'register |x⟩',{'data-tex':'\\ket{x}',class:'lf-caption'});
   label(svg,175,top-14,'target 0',{'data-tex':'\\text{target } \\ket{0}',class:'lf-caption'});
   label(svg,295,top-14,'target 1',{'data-tex':'\\text{target } \\ket{1}',class:'lf-caption'});
   label(svg,485,top-24,'truth table learned',{class:'lf-caption'});
   label(svg,440,top-10,'x',{'data-tex':'x',class:'lf-caption'});
   label(svg,530,top-10,'f(x)',{'data-tex':'f(x)',class:'lf-caption'});
   for(let x=0;x<N;x++){const y=top+x*row;label(svg,65,y+17,`|${bits(x,n)}⟩`,{'data-tex':`\\ket{${bits(x,n)}}`});
    [0,1].forEach(t=>{const a=A[x][t],p=a*a,cx=120+t*120,hit=pos>=2.7&&last&&last[0]===x&&last[1]===t;
     node(svg,'rect',{x:cx,y:y+2,width:110,height:row-5,rx:3,class:'lf-track'});
     node(svg,'rect',{x:cx,y:y+2,width:Math.max(0,Math.min(110,110*Math.sqrt(p))),height:row-5,rx:3,class:'lf-bar'+(hit?' c-neg':''),style:hit?'fill:currentColor':''});
     if(Math.abs(a)>0.01)label(svg,cx+55,y+17,(Math.round(a*1000)/1000).toString(),{style:'font-size:12px'+(Math.abs(a)>.6?';fill:white':'')})});
    label(svg,440,y+17,bits(x,n),{class:'lf-caption'});label(svg,530,y+17,known[x]==null?'?':String(known[x]),known[x]==null?{class:'lf-caption'}:{class:'tint c-state',style:'font-weight:bold'})}
   const learned=known.filter(v=>v!=null).length,status=lab.querySelector('[data-status]');
   let mathState='';
   if(pos>=2.5&&last){mathState=`\\text{State collapsed to } \\ket{${bits(last[0],n)}}\\ket{${last[1]}} \\quad \\bigl(x = ${bits(last[0],n)},\\; f(x) = ${last[1]}\\bigr)`}
   else if(pos>=2.5&&targetVal!=null){
    const left=amp.filter(r=>r[targetVal]>0).length;
    mathState=`\\text{Target } y = ${targetVal} \\implies \\tfrac{1}{\\sqrt{${left}}}\\sum_{x:\\,f(x)=${targetVal}} \\ket{x}\\ket{${targetVal}}`;
   }
   else if(pos<0.6){mathState=`\\ket{\\psi_0} = \\ket{${'0'.repeat(n)}}\\ket{0}`}
   else if(pos<1.6){mathState=`\\ket{\\psi_1} = \\tfrac{1}{\\sqrt{${N}}}\\sum_{x\\in\\{0,1\\}^${n}} \\ket{x}\\ket{0}`}
   else{mathState=`\\ket{\\psi_f} = \\tfrac{1}{\\sqrt{${N}}}\\sum_{x\\in\\{0,1\\}^${n}} \\ket{x}\\ket{f(x)}`}
   math(lab.querySelector('[data-state]'),`Runs so far: ${runs}. Values learned: ${learned} of ${N}. Current state: \\(${mathState}\\). Classical deterministic evaluation requires exactly \\(${N}\\) queries.`);
   const defaultNotes=[
    'All qubits start in \\(\\ket{0}\\). Click "Apply H to the inputs" to prepare the uniform superposition.',
    `Every input configuration \\(\\ket{x}\\) now has amplitude \\(1/\\sqrt{${N}}\\); the target is still \\(\\ket{0}\\). Click "Apply \\(U_f\\)" to evaluate all inputs in parallel.`,
    `Parallel evaluation complete: \\(\\ket{\\psi_f} = \\tfrac{1}{\\sqrt{${N}}}\\sum_x \\ket{x}\\ket{f(x)}\\). Each input sits entangled with its function value. Measure every qubit, or only the target.`
   ];
   math(status,note||defaultNotes[stage2]);
   next.disabled=stage2===2;next.textContent=['Apply H to the inputs','Apply U_f','Applied'][stage2];
   typesetSvg(svg);
   lab.dataset.runs=String(runs);lab.dataset.learned=String(learned);lab.dataset.table=JSON.stringify(f);lab.dataset.amps=JSON.stringify(amp);
  }
  function measureAll(){
   cancel();
   if(stage2<2)prepare(2);
   const [x,y]=sample();
   runs++;known[x]=y;last=[x,y];targetVal=null;stage2=2;
   note=`This run returned input \\(x = ${bits(x,n)}\\) with value \\(f(x) = ${y}\\), collapsing the register to \\(\\ket{${bits(x,n)}}\\ket{${y}}\\). The other \\(${2**n}-1\\) pairs vanish; learning another value requires a fresh preparation.`;
   const targetAmp=amp.map((r,i)=>r.map((_,t)=>i===x&&t===y?1:0));
   amp=targetAmp;
   transitionTo(3,targetAmp,450);
   return[x,y];
  }
  function measureTarget(){
   cancel();
   if(stage2<2)prepare(2);
   const p1=amp.reduce((s,r)=>s+r[1]**2,0),y=Math.random()<p1?1:0,p=y?p1:1-p1,keep=amp.map(r=>r[y]).map(a=>a/Math.sqrt(p));
   runs++;
   const targetAmp=keep.map(a=>y?[0,a]:[a,0]);
   amp=targetAmp;last=null;targetVal=y;stage2=2;
   const inputs=keep.map((a,x)=>a?bits(x,n):null).filter(Boolean);
   note=`The target gave \\(y = ${y}\\) (probability \\(p = ${(Math.round(p*1000)/1000)}\\)), projecting the register onto pre-images \\(\\{x \\mid f(x) = ${y}\\}\\): \\(${inputs.map(s=>`\\ket{${s}}`).join(',\\;')}\\). We learn that \\(f\\) takes value \\(${y}\\), but individual inputs remain unread.`;
   if(inputs.length===1)known[parseInt(inputs[0],2)]=y;
   transitionTo(3,targetAmp,450);
  }
  function load(table){cancel();f=table;n=Math.log2(table.length);known=Array(table.length).fill(null);runs=0;note='';pos=0;ampDisp=null;prepare(0);draw()}
  next.onclick=()=>{note='';const nextStage=stage2+1;prepare(nextStage);transitionTo(nextStage,amp,450)};
  lab.querySelector('[data-all]').onclick=measureAll;lab.querySelector('[data-target]').onclick=measureTarget;
  lab.querySelector('[data-again]').onclick=()=>{cancel();note='A fresh preparation: restored the coherent parallel superposition \\(\\ket{\\psi_f} = \\tfrac{1}{\\sqrt{' + (2**n) + '}}\\sum_x \\ket{x}\\ket{f(x)}\\).';prepare(2);transitionTo(2,amp,450)};
  lab.querySelector('[data-reset]').onclick=()=>{cancel();known=Array(2**n).fill(null);runs=0;note='';last=null;targetVal=null;prepare(0);transitionTo(0,amp,400)};
  lab.querySelector('[data-collect]').onclick=()=>{
   cancel();const start=runs;
   while(known.some(v=>v==null)){prepare(2);const [x,y]=sample();runs++;known[x]=y;last=[x,y];targetVal=null}
   note=`Every value is now known after ${runs-start} more runs (${runs} in all) via coupon-collector sampling, compared with exactly \\(${f.length}\\) queries for deterministic classical evaluation.`;
   const targetAmp=amp.map((r,i)=>r.map((_,t)=>i===last[0]&&t===last[1]?1:0));
   amp=targetAmp;
   transitionTo(3,targetAmp,450);
  };
  choice.onchange=()=>{cancel();pos=0;ampDisp=null;load(choice.value==='random'?Array.from({length:2**int(2,3)},()=>int(0,1)):tables[choice.value])};
  load(tables.and);
 });
 document.querySelectorAll('[data-lab="teleportation"]').forEach(lab=>{
  const svg=stage(lab,680,425,'Animated quantum teleportation circuit with three-qubit amplitudes and Alice and Bob state vectors');
  const angleIn=lab.querySelector('[data-angle]'),outcomeSel=lab.querySelector('[data-outcome]'),nextBtn=lab.querySelector('[data-next]');
  const stageX=[56,195,260,330,405,495,565],wireY=[56,112,196];
  let stepIndex=0,pos=0,mn='11',cancel=()=>{},lastMath='';
  const pickOutcome=()=>outcomeSel.value==='random'?['00','01','10','11'][Math.floor(Math.random()*4)]:outcomeSel.value;
  const ampsAt=(s,a,b,bits)=>{
   const s2=Math.SQRT1_2,m=Number(bits[0]),n=Number(bits[1]);
   if(s===0)return[a,0,0,0,b,0,0,0];
   if(s===1)return[a*s2,0,0,a*s2,b*s2,0,0,b*s2];
   if(s===2)return[a*s2,0,0,a*s2,0,b*s2,b*s2,0];
   if(s===3)return[.5*a,.5*b,.5*b,.5*a,.5*a,-.5*b,-.5*b,.5*a];
   const idx=(m<<1)|n,b0=s===4?(n?b:a):a,b1=s===4?(n?a:b)*(m?-1:1):s===5?b*(m?-1:1):b;
   return[...Array(8)].map((_,k)=>(k>>1)===idx?(k&1?b1:b0):0);
  };
  const bobVec=(s,a,b,bits)=>{
   const m=Number(bits[0]),n=Number(bits[1]);
   if(s<4)return null;
   if(s===4)return[n?b:a,(n?a:b)*(m?-1:1)];
   if(s===5)return[a,b*(m?-1:1)];
   return[a,b];
  };
  const pathPoint=(pts,f)=>{
   const segs=[];let total=0;
   for(let i=0;i<pts.length-1;i++){const l=Math.hypot(pts[i+1][0]-pts[i][0],pts[i+1][1]-pts[i][1]);segs.push(l);total+=l}
   let d=Math.max(0,Math.min(1,f))*total;
   for(let i=0;i<segs.length;i++){if(d<=segs[i]||i===segs.length-1){const t=segs[i]?d/segs[i]:0;return[pts[i][0]+(pts[i+1][0]-pts[i][0])*t,pts[i][1]+(pts[i+1][1]-pts[i][1])*t]}d-=segs[i]}
   return pts.at(-1);
  };
  function draw(){
   const th=Number(angleIn.value)*DEG,a=Math.cos(th),b=Math.sin(th),m=Number(mn[0]),n=Number(mn[1]);
   const s0=Math.min(6,Math.floor(pos)),s1=Math.min(6,Math.ceil(pos)),f=pos-s0;
   const A0=ampsAt(s0,a,b,mn),A1=ampsAt(s1,a,b,mn),amps=A0.map((v,i)=>v+(A1[i]-v)*f);
   const curX=stageX[s0]+(stageX[s1]-stageX[s0])*f;
   svg.replaceChildren();
   // Lab divider between Alice (top two wires) and Bob (bottom wire).
   node(svg,'path',{d:'M18 148H662',class:'lf-thin lf-dash c-faint'});
   label(svg,18,22,'Alice’s laboratory',{'text-anchor':'start',class:'lf-caption'});
   label(svg,18,168,'Bob’s laboratory',{'text-anchor':'start',class:'lf-caption'});
   // Quantum wires and active progress highlight.
   const wireEnd=[405,405,606];
   wireY.forEach((y,w)=>{
    node(svg,'path',{d:`M56 ${y}H${wireEnd[w]}`,class:'lf-wire'});
    const activeEnd=Math.min(curX,wireEnd[w]);
    if(activeEnd>56)node(svg,'path',{d:`M56 ${y}H${activeEnd}`,class:'lf-wire one'});
   });
   label(svg,32,wireY[0]+5,'|ψ⟩',{'data-tex':'\\ket{\\psi}',class:'tint c-state'});
   label(svg,32,wireY[1]+5,'|0⟩',{'data-tex':'\\ket{0}'});
   label(svg,32,wireY[2]+5,'|0⟩',{'data-tex':'\\ket{0}'});
   // Entanglement link indicator once Bell pair is prepared (pos >= 1, before measurement collapse pos < 4).
   if(pos>=.6&&pos<4){
    node(svg,'path',{d:`M194 ${wireY[1]+6}Q208 ${(wireY[1]+wireY[2])/2} 194 ${wireY[2]-6}`,class:'lf-thin lf-dash c-teal'});
    label(svg,195,22,'shared |Φ⁺⟩',{'data-tex':'\\text{shared } \\ket{\\Phi^+}',class:'lf-caption tint c-teal'});
   }
   // Time cursor bar.
   node(svg,'path',{d:`M${curX} 34V218`,class:'lf-thin lf-dash c-neg'});
   const gateBox=(x,y,text,active,done)=>{
    node(svg,'rect',{x:x-18,y:y-15,width:36,height:30,rx:4,class:'lf-node'+(active?' checking':done?' derived':'')});
    label(svg,x,y+5,text);
   };
   const cnotGate=(x,cy,ty,active,done)=>{
    node(svg,'path',{d:`M${x} ${Math.min(cy,ty)}V${Math.max(cy,ty)}`,class:'lf-thin '+(active?'c-neg':'c-state'),style:'stroke-width:1.8'});
    node(svg,'circle',{cx:x,cy,r:5,class:'lf-dot'});
    node(svg,'circle',{cx:x,cy:ty,r:10,class:'lf-node'+(active?' checking':done?' derived':'')});
    node(svg,'path',{d:`M${x-10} ${ty}H${x+10}M${x} ${ty-10}V${ty+10}`,class:'lf-thin c-state',style:'stroke-width:1.6'});
   };
   // Stage 1: Bell pair preparation (H on wire 2 at x=112, CNOT 2->3 at x=165).
   gateBox(112,wireY[1],'H',s1===1&&f>0||stepIndex===1&&f===0,pos>=1);
   cnotGate(165,wireY[1],wireY[2],s1===1&&f>0||stepIndex===1&&f===0,pos>=1);
   // Stage 2: Alice CNOT 1->2 at x=255.
   cnotGate(255,wireY[0],wireY[1],s1===2&&f>0||stepIndex===2&&f===0,pos>=2);
   // Stage 3: Alice H on wire 1 at x=330.
   gateBox(330,wireY[0],'H',s1===3&&f>0||stepIndex===3&&f===0,pos>=3);
   // Stage 4: Alice measurements on wires 1 and 2 at x=405.
   [0,1].forEach(w=>{
    const y=wireY[w],act=s1===4&&f>0||stepIndex===4&&f===0,done=pos>=4;
    node(svg,'rect',{x:387,y:y-15,width:36,height:30,rx:4,class:'lf-node'+(act?' checking':done?' derived':'')});
    node(svg,'path',{d:`M394 ${y+7}A11 11 0 0 1 416 ${y+7}M405 ${y+6}L412 ${y-7}`,class:'lf-thin c-state'});
   });
   // Classical channels from detectors to Bob's X^n (x=495) and Z^m (x=565).
   const pathN=[[423,wireY[1]],[495,wireY[1]],[495,wireY[2]-15]];
   const pathM=[[423,wireY[0]],[565,wireY[0]],[565,wireY[2]-15]];
   node(svg,'path',{d:`M423 ${wireY[1]}H495V${wireY[2]-15}`,class:'lf-thin lf-dash '+(pos>=4&&n?'c-teal':'c-axis')});
   node(svg,'path',{d:`M423 ${wireY[0]}H565V${wireY[2]-15}`,class:'lf-thin lf-dash '+(pos>=4&&m?'c-neg':'c-axis')});
   label(svg,458,wireY[1]-8,pos>=4?`n = ${n}`:'bit n',{class:'lf-caption'+(pos>=4?' tint c-teal':'')});
   label(svg,494,wireY[0]-8,pos>=4?`m = ${m}`:'bit m',{class:'lf-caption'+(pos>=4?' tint c-neg':'')});
   // Animated classical bit pulses traveling along the dashed channels.
   if(pos>=4){
    const progN=Math.min(1,Math.max(0,pos-4)),[nx,ny]=pathPoint(pathN,progN);
    node(svg,'circle',{cx:nx,cy:ny,r:8,class:'lf-node checking'});
    label(svg,nx,ny+4,String(n),{style:'font-size:11px'});
    const progM=Math.min(1,Math.max(0,(pos-4)/2)),[mx,my]=pathPoint(pathM,progM);
    node(svg,'circle',{cx:mx,cy:my,r:8,class:'lf-node checking'});
    label(svg,mx,my+4,String(m),{style:'font-size:11px'});
   }
   // Stage 5 & 6: Bob's conditional gates X^n (x=495) and Z^m (x=565).
   gateBox(495,wireY[2],pos>=4?`X^${n}`:'Xⁿ',s1===5&&f>0||stepIndex===5&&f===0,pos>=5);
   gateBox(565,wireY[2],pos>=4?`Z^${m}`:'Zᵐ',s1===6&&f>0||stepIndex===6&&f===0,pos>=6);
   label(svg,614,wireY[2]+5,pos>=6?'|ψ⟩':pos>=5?(m?'Z|ψ⟩':'|ψ⟩'):pos>=4?`${n?'X':''}${m?'Z':''}|ψ⟩`:'?',{'data-tex':pos>=6?'\\ket{\\psi}':pos>=5?(m?'Z\\ket{\\psi}':'\\ket{\\psi}'):pos>=4?`${n?'X':''}${m?'Z':''}\\ket{\\psi}`:'?','text-anchor':'start',class:'tint '+(pos>=6?'c-state':'c-teal')});
   // Bottom panel (y = 232..418): Left = Alice input |ψ⟩ circle, Center = 8 basis amplitudes grouped by mn, Right = Bob's state circle.
   node(svg,'path',{d:'M18 232H662',class:'lf-thin c-faint'});
   const drawDial=(cx,cy,vec,title,tint)=>{
    const R=38;
    label(svg,cx,254,title,{class:'lf-caption'});
    node(svg,'circle',{cx,cy,r:R,class:'lf-ring'});
    node(svg,'path',{d:`M${cx-R-5} ${cy}H${cx+R+5}M${cx} ${cy+R+5}V${cy-R-5}`,class:'lf-thin c-axis'});
    label(svg,cx+R+8,cy+4,'|0⟩',{'data-tex':'\\ket{0}','text-anchor':'start',class:'lf-caption'});
    label(svg,cx,cy-R-9,'|1⟩',{'data-tex':'\\ket{1}',class:'lf-caption'});
    if(vec){
     arrow(svg,cx,cy,cx+R*vec[0],cy-R*vec[1],tint,2.8);
    }else{
     label(svg,cx,cy+5,'entangled',{class:'lf-caption'});
    }
   };
   drawDial(66,344,[a,b],'Alice’s |ψ⟩','c-state');
   const b0=bobVec(s0,a,b,mn),b1=bobVec(s1,a,b,mn);
   const bVec=b0&&b1?[b0[0]+(b1[0]-b0[0])*f,b0[1]+(b1[1]-b0[1])*f]:b1||b0;
   drawDial(604,344,bVec,pos>=6?'Bob’s |ψ⟩':'Bob’s wire 3',pos>=6?'c-state':'c-teal');
   // Center: 8 three-qubit basis amplitudes |mn⟩|b⟩.
   label(svg,344,254,'Three-qubit amplitudes  |mn⟩ ⊗ |Bob⟩',{class:'lf-caption'});
   ['00','01','10','11'].forEach((pair,g)=>{
    const gx=156+g*96,chosen=pos>=4&&pair===mn;
    node(svg,'rect',{x:gx,y:268,width:88,height:138,rx:4,class:'lf-rule'+(chosen?' current':'')});
    label(svg,gx+44,286,`mn = ${pair}`,{class:'lf-caption'+(chosen?' tint c-neg':'')});
    [0,1].forEach(bit=>{
     const idx=g*2+bit,val=amps[idx],y=302+bit*52,w=Math.min(44,Math.abs(val)*44);
     label(svg,gx+18,y+13,`|${bit}⟩`,{'data-tex':`\\ket{${bit}}`,class:'lf-caption'});
     node(svg,'rect',{x:gx+34,y,width:46,height:15,rx:2,class:'lf-track'});
     if(w>.5)node(svg,'rect',{x:gx+34,y,width:w,height:15,rx:2,class:val<0?'c-neg':'c-teal',style:'fill:currentColor'});
     label(svg,gx+57,y+30,(val<0?'−':'')+fmt(Math.abs(val)),{class:'lf-caption',style:'font-size:12px'});
    });
   });
   const states=[
    `Stage 0 (Input): \\(\\ket{\\psi}\\otimes\\ket{00} = ${fmt(a)}\\ket{000} ${b<0?'-':'+'} ${fmt(Math.abs(b))}\\ket{100}\\), with \\(\\alpha=\\cos ${angleIn.value}^\\circ=${fmt(a)}\\) and \\(\\beta=\\sin ${angleIn.value}^\\circ=${fmt(b)}\\).`,
    `Stage 1 (Shared Bell pair): \\(H\\) and CNOT on wires 2–3 prepare \\(\\ket{\\Phi^+}\\), giving \\(\\ket{\\psi}\\otimes\\ket{\\Phi^+} = \\tfrac{1}{\\sqrt2}(\\alpha\\ket{000}+\\alpha\\ket{011}+\\beta\\ket{100}+\\beta\\ket{111})\\).`,
    `Stage 2 (Alice’s CNOT): Alice couples wire 1 to wire 2, flipping wire 2 when wire 1 is \\(\\ket1\\): \\(\\tfrac{1}{\\sqrt2}(\\alpha\\ket{000}+\\alpha\\ket{011}+\\beta\\ket{110}+\\beta\\ket{101})\\).`,
    `Stage 3 (Alice’s Hadamard): \\(H\\) on wire 1 spreads \\(\\alpha,\\beta\\) across all four branches: \\(\\tfrac{1}{2}\\bigl(\\ket{00}\\ket{\\psi}+\\ket{01}X\\ket{\\psi}+\\ket{10}Z\\ket{\\psi}+\\ket{11}XZ\\ket{\\psi}\\bigr)\\).`,
    `Stage 4 (Alice’s measurement): Alice measures \\(mn=${mn}\\) (probability \\(1/4\\)), collapsing Bob’s wire to \\(X^{${n}}Z^{${m}}\\ket{\\psi}\\) and sending bits \\((m,n)=(${m},${n})\\) over the classical channels.`,
    `Stage 5 (Bob’s \\(X^n\\) correction): Bit \\(n=${n}\\) arrives; Bob applies \\(X^{${n}}\\), ${n?'swapping his \\(\\ket0\\) and \\(\\ket1\\) amplitudes':'leaving his wire unchanged'} so Bob holds \\(Z^{${m}}\\ket{\\psi}\\).`,
    `Stage 6 (Bob’s \\(Z^m\\) correction): Bit \\(m=${m}\\) arrives; Bob applies \\(Z^{${m}}\\), ${m?'flipping the phase on \\(\\ket1\\)':'completing the identity correction'} and recovering \\(\\ket{\\psi} = ${fmt(a)}\\ket0 ${b<0?'-':'+'} ${fmt(Math.abs(b))}\\ket1\\) on wire 3.`
   ];
   if(states[stepIndex]!==lastMath){lastMath=states[stepIndex];math(lab.querySelector('[data-state]'),states[stepIndex])}
   const notes=[
    'Start: Alice holds the unknown state \\(\\ket{\\psi}\\) on wire 1; wires 2 and 3 start in \\(\\ket{00}\\).',
    'Bell pair ready: Alice and Bob now share \\(\\ket{\\Phi^+} = \\tfrac{1}{\\sqrt2}(\\ket{00} + \\ket{11})\\) across laboratories.',
    'Alice’s CNOT entangles her input qubit with the shared Bell pair.',
    'Alice’s Hadamard creates four equally likely branches \\(mn \\in \\{00, 01, 10, 11\\}\\), each holding a Pauli-rotated copy of \\(\\ket{\\psi}\\) on Bob’s wire.',
    `Alice measures \\((m,n) = (${m},${n})\\). Her input state is destroyed (respecting no-cloning), and the two classical bits travel along the dashed lines to Bob.`,
    `Bob receives \\(n = ${n}\\) and applies \\(X^{${n}}\\). Next, bit \\(m = ${m}\\) selects \\(Z^{${m}}\\).`,
    'Teleportation complete! Bob’s wire now holds the exact state \\(\\ket{\\psi}\\) without any quantum state ever crossing the laboratory boundary.'
   ];
   math(lab.querySelector('[data-status]'),notes[stepIndex]);
   typesetSvg(svg);
   lab.querySelector('[data-angle-out]').value=`${angleIn.value}°`;
   nextBtn.disabled=stepIndex===6;
   lab.dataset.step=String(stepIndex);lab.dataset.outcome=mn;
  }
  function goTo(target){
   cancel();const from=pos;stepIndex=target;
   if(target===4&&outcomeSel.value==='random')mn=pickOutcome();
   cancel=tween(600,t=>{pos=from+(target-from)*t;draw()},()=>{pos=target;draw()});
  }
  function reset(){stop();cancel();if(outcomeSel.value!=='random')mn=outcomeSel.value;stepIndex=0;pos=0;draw()}
  const stop=runner(lab.querySelector('[data-run]'),()=>{if(stepIndex>=6){stepIndex=0;pos=0;draw();return true}goTo(stepIndex+1);return stepIndex<6},1100);
  nextBtn.onclick=()=>{stop();if(stepIndex<6)goTo(stepIndex+1)};
  lab.querySelector('[data-reset]').onclick=reset;
  angleIn.oninput=()=>{cancel();pos=stepIndex;draw()};
  outcomeSel.onchange=()=>{if(outcomeSel.value!=='random')mn=outcomeSel.value;else mn=pickOutcome();cancel();pos=stepIndex;draw()};
  reset();
 });
 document.querySelectorAll('[data-lab="no-signalling"]').forEach(lab=>{
  const svg=stage(lab,680,360,'Interactive demonstration of no-signalling with Alice and Bob');
  const stateSelect=lab.querySelector('[data-state-select]'),aliceButtons=lab.querySelectorAll('[data-alice]'),bobButtons=lab.querySelectorAll('[data-bob]'),measureOpt=lab.querySelector('[data-measure-opt]'),aliceOutcomeSelect=lab.querySelector('[data-alice-outcome]'),resetBtn=lab.querySelector('[data-reset]'),stateEl=lab.querySelector('[data-state]'),statusEl=lab.querySelector('[data-status]');
  let stateType='bell',aliceOp='I',bobBasis='Z',aliceOutcome='avg',cancel=()=>{},lastMath='';
  let curA=[.5,.5],curB=[.5,.5],targetA=[.5,.5],targetB=[.5,.5];
  function calculate(){
   let c=stateType==='bell'?[1/Math.SQRT2,0,0,1/Math.SQRT2]:[1/Math.sqrt(3),1/Math.sqrt(3),0,1/Math.sqrt(3)];
   if(aliceOp==='H'){const s2=Math.SQRT2;c=[(c[0]+c[2])/s2,(c[1]+c[3])/s2,(c[0]-c[2])/s2,(c[1]-c[3])/s2]}
   else if(aliceOp==='X'){c=[c[2],c[3],c[0],c[1]]}
   else if(aliceOp==='Z'){c=[c[0],c[1],-c[2],-c[3]]}
   const pA0=clean(c[0]*c[0]+c[1]*c[1]),pA1=clean(c[2]*c[2]+c[3]*c[3]);
   let pB0,pB1;
   if(aliceOp==='M'){
    const pA0_orig=clean(c[0]*c[0]+c[1]*c[1]),pA1_orig=clean(c[2]*c[2]+c[3]*c[3]);
    let pB0_g0,pB1_g0,pB0_g1,pB1_g1;
    if(bobBasis==='Z'){
     pB0_g0=pA0_orig>0?(c[0]*c[0])/pA0_orig:0;pB1_g0=pA0_orig>0?(c[1]*c[1])/pA0_orig:0;
     pB0_g1=pA1_orig>0?(c[2]*c[2])/pA1_orig:0;pB1_g1=pA1_orig>0?(c[3]*c[3])/pA1_orig:0;
    }else{
     const s2=Math.SQRT2;
     pB0_g0=pA0_orig>0?((c[0]+c[1])/s2)**2/pA0_orig:0;pB1_g0=pA0_orig>0?((c[0]-c[1])/s2)**2/pA0_orig:0;
     pB0_g1=pA1_orig>0?((c[2]+c[3])/s2)**2/pA1_orig:0;pB1_g1=pA1_orig>0?((c[2]-c[3])/s2)**2/pA1_orig:0;
    }
    if(aliceOutcome==='0'){pB0=pB0_g0;pB1=pB1_g0}
    else if(aliceOutcome==='1'){pB0=pB0_g1;pB1=pB1_g1}
    else{pB0=pA0_orig*pB0_g0+pA1_orig*pB0_g1;pB1=pA0_orig*pB1_g0+pA1_orig*pB1_g1}
   }else{
    if(bobBasis==='X'){
     const s2=Math.SQRT2,cb=[(c[0]+c[1])/s2,(c[0]-c[1])/s2,(c[2]+c[3])/s2,(c[2]-c[3])/s2];
     pB0=clean(cb[0]*cb[0]+cb[2]*cb[2]);pB1=clean(cb[1]*cb[1]+cb[3]*cb[3]);
    }else{
     pB0=clean(c[0]*c[0]+c[2]*c[2]);pB1=clean(c[1]*c[1]+c[3]*c[3]);
    }
   }
   return{pA0,pA1,pB0,pB1,c};
  }
  function render(interpA,interpB){
   svg.replaceChildren();
   node(svg,'rect',{x:16,y:14,width:305,height:130,rx:6,class:'lf-cell'});
   label(svg,30,36,'ALICE’S LABORATORY',{'text-anchor':'start',class:'lf-caption tint c-state',style:'font-weight:700;font-size:11px;letter-spacing:0.04em'});
   node(svg,'rect',{x:359,y:14,width:305,height:130,rx:6,class:'lf-cell'});
   label(svg,373,36,'BOB’S LABORATORY',{'text-anchor':'start',class:'lf-caption tint c-state',style:'font-weight:700;font-size:11px;letter-spacing:0.04em'});
   node(svg,'path',{d:'M337.5 14 V346',class:'lf-thin lf-dash c-faint'});
   label(svg,337.5,30,'NO SIGNAL',{class:'lf-caption tint c-neg',style:'font-size:10px;font-weight:700;letter-spacing:0.06em'});
   node(svg,'path',{d:'M168 76 Q337.5 125 507 76',class:'lf-thin lf-dash c-teal',style:'stroke-width:1.6'});
   node(svg,'rect',{x:260,y:98,width:155,height:20,rx:10,fill:'#fff',stroke:'#377e80','stroke-width':'1.2'});
   label(svg,337.5,112,stateType==='bell'?'Shared |Φ⁺⟩':'Shared |Ψ⟩',{class:'tint c-teal',style:'font-size:11px;font-weight:600'});
   node(svg,'path',{d:'M30 76 H300',class:'lf-wire'});
   label(svg,45,81,'Q₁');
   if(aliceOp==='M'){
    node(svg,'rect',{x:146,y:58,width:44,height:36,rx:4,class:'lf-node checking'});
    node(svg,'path',{d:'M153 82 A11 11 0 0 1 175 82 M164 81 L171 68',class:'lf-thin c-neg'});
    label(svg,168,50,'Measure Z',{class:'lf-caption tint c-neg',style:'font-size:11px;font-weight:600'});
   }else{
    node(svg,'rect',{x:150,y:58,width:36,height:36,rx:4,class:'lf-node'+(aliceOp!=='I'?' derived':'')});
    label(svg,168,81,aliceOp);
    label(svg,168,50,aliceOp==='I'?'Idle':`Gate ${aliceOp}`,{class:'lf-caption',style:'font-size:11px'});
   }
   node(svg,'path',{d:'M375 76 H645',class:'lf-wire'});
   label(svg,390,81,'Q₂');
   if(bobBasis==='X'){
    node(svg,'rect',{x:452,y:58,width:36,height:36,rx:4,class:'lf-node derived'});
    label(svg,470,81,'H');
    label(svg,470,50,'X basis',{class:'lf-caption',style:'font-size:11px'});
   }
   node(svg,'rect',{x:522,y:58,width:44,height:36,rx:4,class:'lf-node'});
   node(svg,'path',{d:'M529 82 A11 11 0 0 1 551 82 M540 81 L547 68',class:'lf-thin c-state'});
   label(svg,544,50,'Readout',{class:'lf-caption',style:'font-size:11px'});
   node(svg,'rect',{x:16,y:160,width:305,height:185,rx:6,class:'lf-node',fill:'#fff'});
   label(svg,30,184,'Alice’s Local Measurement',{'text-anchor':'start',class:'lf-caption',style:'font-weight:600'});
   const aChanged=aliceOp!=='I';
   label(svg,30,202,aChanged?(aliceOp==='M'?'Collapsed by local measurement':'Local distribution modified by gate!'):'Baseline distribution (idle)',{
    'text-anchor':'start',class:'lf-caption '+(aChanged?'tint c-neg':''),style:'font-size:11px'+(aChanged?';font-weight:600':'')
   });
   ['0','1'].forEach((lbl,i)=>{
    const y=224+i*46;
    label(svg,42,y+14,`|${lbl}⟩`,{class:'lf-caption',style:'font-weight:600'});
    node(svg,'rect',{x:65,y,width:175,height:20,rx:3,class:'lf-track'});
    node(svg,'rect',{x:65,y,width:Math.max(0,175*interpA[i]),height:20,rx:3,class:'lf-bar'+(aChanged?' c-neg':''),style:aChanged?'fill:currentColor':''});
    label(svg,280,y+15,`${(interpA[i]*100).toFixed(1)}%`,{'text-anchor':'end',style:'font-size:12px;font-variant-numeric:tabular-nums'});
   });
   label(svg,30,328,`p_A(0) = ${(interpA[0]*100).toFixed(1)}%,  p_A(1) = ${(interpA[1]*100).toFixed(1)}%`,{'text-anchor':'start',class:'lf-caption',style:'font-size:11px'});
   node(svg,'rect',{x:359,y:160,width:305,height:185,rx:6,class:'lf-node',fill:'#fff'});
   label(svg,373,184,'Bob’s Remote Measurement',{'text-anchor':'start',class:'lf-caption',style:'font-weight:600'});
   const isCond=aliceOp==='M'&&aliceOutcome!=='avg';
   if(!isCond){
    node(svg,'rect',{x:373,y:194,width:235,height:20,rx:4,fill:'#edf7ed',stroke:'#2e7d32','stroke-width':'1'});
    label(svg,490,208,'✓ UNCHANGED · NO SIGNAL TRANSMITTED',{class:'tint c-green',style:'font-size:10px;font-weight:700;letter-spacing:0.04em'});
   }else{
    node(svg,'rect',{x:373,y:194,width:250,height:20,rx:4,fill:'#fdf7f2',stroke:'#b27142','stroke-width':'1'});
    label(svg,498,208,`Conditioned on Alice’s result: ${aliceOutcome}`,{class:'tint c-neg',style:'font-size:10.5px;font-weight:600'});
   }
   const bLabels=bobBasis==='Z'?['0','1']:['+','−'];
   bLabels.forEach((lbl,i)=>{
    const y=224+i*46;
    label(svg,385,y+14,`|${lbl}⟩`,{class:'lf-caption',style:'font-weight:600'});
    node(svg,'rect',{x:408,y,width:175,height:20,rx:3,class:'lf-track'});
    node(svg,'rect',{x:408,y,width:Math.max(0,175*interpB[i]),height:20,rx:3,class:'lf-bar',style:!isCond?'fill:#246593':''});
    label(svg,622,y+15,`${(interpB[i]*100).toFixed(1)}%`,{'text-anchor':'end',style:'font-size:12px;font-variant-numeric:tabular-nums'});
   });
   label(svg,373,328,`p_B(${bLabels[0]}) = ${(interpB[0]*100).toFixed(1)}%,  p_B(${bLabels[1]}) = ${(interpB[1]*100).toFixed(1)}%`,{
    'text-anchor':'start',class:'lf-caption tint '+(!isCond?'c-green':'c-neg'),style:'font-size:11px;font-weight:600'
   });
  }
  function update(){
   const {pA0,pA1,pB0,pB1,c}=calculate();
   const prevA=[...curA],prevB=[...curB];
   targetA=[pA0,pA1];targetB=[pB0,pB1];
   let stFormula=stateType==='bell'?'\\(\\ket{\\Phi^+} = \\tfrac{1}{\\sqrt2}(\\ket{00}+\\ket{11})\\)':'\\(\\ket{\\Psi} = \\tfrac{1}{\\sqrt3}(\\ket{00}+\\ket{01}+\\ket{11})\\)';
   let mathDesc='';
   if(aliceOp==='M'){
    if(aliceOutcome==='avg'){mathDesc=`Alice measured her qubit without transmitting the result. Bob’s unconditioned probability is the weighted mixture \\(\\sum_a p_A(a)p(b\\mid a) = ${fmt(pB0)}\\), perfectly matching his original marginal.`}
    else{mathDesc=`Alice measured outcome \\(${aliceOutcome}\\) and relayed it over a classical channel. Conditioned on this classical message, Bob observes \\(p(0\\mid ${aliceOutcome}) = ${fmt(pB0)}\\).`}
   }else if(aliceOp==='H'){mathDesc=`Alice applied \\(H\\). Alice’s local probability shifted to \\(p_A(0) = ${fmt(pA0)}\\), but Bob’s probability is strictly invariant at \\(p_B(${bobBasis==='Z'?'0':'+'}) = ${fmt(pB0)}\\).`}
   else if(aliceOp==='X'){mathDesc=`Alice applied bit-flip \\(X\\). Alice’s local outcomes swapped (\\(p_A(0) = ${fmt(pA0)}\\)), but Bob’s statistics remain identical at \\(p_B(${bobBasis==='Z'?'0':'+'}) = ${fmt(pB0)}\\).`}
   else if(aliceOp==='Z'){mathDesc=`Alice applied phase-flip \\(Z\\). Bob’s statistics remain identical at \\(p_B(${bobBasis==='Z'?'0':'+'}) = ${fmt(pB0)}\\).`}
   else{mathDesc=`Baseline state ${stFormula}. Alice observes \\(p_A(0) = ${fmt(pA0)}\\); Bob observes \\(p_B(${bobBasis==='Z'?'0':'+'}) = ${fmt(pB0)}\\).`}
   if(mathDesc!==lastMath){lastMath=mathDesc;math(stateEl,mathDesc)}
   const notes={
    I:'No local gate applied. Both laboratories observe their baseline marginal distributions.',
    H:'Alice applied H: notice her local bars shift, but Bob’s bars do not budge by even 0.1%. Local unitaries cannot transfer amplitude across Bob’s basis sectors.',
    X:'Alice flipped her qubit with X: her local probabilities inverted, but Bob’s remote detector rates remain completely unchanged.',
    Z:'Alice applied Z: only relative phase changed on her qubit, leaving Bob’s local measurement statistics invariant.',
    M:aliceOutcome==='avg'
     ?'Alice measured but kept the result secret. Bob’s detectors sample the unconditioned average, which is identical to his pre-measurement statistics. Zero signal is sent.'
     :'Conditional correlation: Bob can only filter his runs by Alice’s outcome after receiving a classical phone call or radio message travelling at or below the speed of light.'
   };
   statusEl.textContent=notes[aliceOp];
   lab.dataset.alice=aliceOp;lab.dataset.bob=bobBasis;lab.dataset.state=stateType;lab.dataset.pb0=fmt(pB0);
   cancel();
   cancel=tween(350,t=>{
    curA=[prevA[0]+(targetA[0]-prevA[0])*t,prevA[1]+(targetA[1]-prevA[1])*t];
    curB=[prevB[0]+(targetB[0]-prevB[0])*t,prevB[1]+(targetB[1]-prevB[1])*t];
    render(curA,curB);
   },()=>{curA=[...targetA];curB=[...targetB];render(curA,curB)});
  }
  stateSelect.onchange=()=>{stateType=stateSelect.value;update()};
  aliceButtons.forEach(btn=>{btn.onclick=()=>{aliceButtons.forEach(b=>b.classList.remove('active'));btn.classList.add('active');aliceOp=btn.dataset.alice;if(measureOpt)measureOpt.hidden=aliceOp!=='M';update()}});
  bobButtons.forEach(btn=>{btn.onclick=()=>{bobButtons.forEach(b=>b.classList.remove('active'));btn.classList.add('active');bobBasis=btn.dataset.bob;update()}});
  if(aliceOutcomeSelect){aliceOutcomeSelect.onchange=()=>{aliceOutcome=aliceOutcomeSelect.value;update()}}
  resetBtn.onclick=()=>{stateType='bell';stateSelect.value='bell';aliceOp='I';bobBasis='Z';aliceOutcome='avg';if(aliceOutcomeSelect)aliceOutcomeSelect.value='avg';aliceButtons.forEach(b=>b.classList.toggle('active',b.dataset.alice==='I'));bobButtons.forEach(b=>b.classList.toggle('active',b.dataset.bob==='Z'));if(measureOpt)measureOpt.hidden=true;update()};
  update();
 });
 /* Circuit practice: a random two-qubit start, a random sequence of H, X, Z and CNOT gates,
    and four candidate end states. The wrong candidates come from common slips. */
 document.querySelectorAll('[data-lab="circuit-quiz"]').forEach(lab=>{
  const svg=stage(lab,400,120,'A random two-qubit circuit'),optionsBox=lab.querySelector('[data-options]'),status=lab.querySelector('[data-status]'),trace=lab.querySelector('[data-trace]');
  const R=Math.SQRT1_2,pick=a=>a[Math.floor(Math.random()*a.length)];
  const starts={'0':[1,0],'1':[0,1],'+':[R,R],'-':[R,-R]};
  const bitOf=w=>w===0?2:1;
  function gate(v,g){
   v=[...v];
   if(g.kind==='CNOT'){const cb=bitOf(g.c),tb=bitOf(g.t);for(let i=0;i<4;i++)if(i&cb&&!(i&tb))[v[i],v[i|tb]]=[v[i|tb],v[i]];return v}
   const b=bitOf(g.wire);
   for(let i=0;i<4;i++)if(!(i&b)){const a=v[i],c=v[i|b];v[i]=g.kind==='H'?(a+c)*R:g.kind==='X'?c:a;v[i|b]=g.kind==='H'?(a-c)*R:g.kind==='X'?a:-c}
   return v;
  }
  const run=(v,gates)=>gates.reduce(gate,v);
  // Write a state as a common factor times a signed sum of basis kets, first sign positive.
  function tex(v){
   const on=[0,1,2,3].filter(i=>Math.abs(v[i])>1e-9);
   const m=Math.abs(v[on[0]]),flip=v[on[0]]<0?-1:1;
   const factor=Math.abs(m-1)<1e-9?'':Math.abs(m-R)<1e-9?'\\tfrac{1}{\\sqrt2}':Math.abs(m-.5)<1e-9?'\\tfrac12':fmt(m);
   const sum=on.map((i,k)=>(flip*v[i]<0?'-':k?'+':'')+`\\ket{${i.toString(2).padStart(2,'0')}}`).join('');
   return on.length>1&&factor?`${factor}(${sum})`:factor+sum;
  }
  const name=g=>g.kind==='CNOT'?`CNOT with control ${g.c+1} and target ${g.t+1}`:`\\(${g.kind}\\) on qubit ${g.wire+1}`;
  function randomGate(prev){
   for(;;){
    const g=Math.random()<.35?(c=>({kind:'CNOT',c,t:1-c}))(pick([0,1])):{kind:pick(['H','X','Z']),wire:pick([0,1])};
    if(!prev||JSON.stringify(g)!==JSON.stringify(prev))return g;
   }
  }
  let puzzle,tally={right:0,tries:0};
  function make(){
   for(;;){
    const start=[pick(Object.keys(starts)),pick(Object.keys(starts))],n=3+Math.floor(Math.random()*3),gates=[];
    for(let k=0;k<n;k++)gates.push(randomGate(gates[k-1]));
    if(!gates.some(g=>g.kind==='CNOT'))continue;
    const s0=[0,1,2,3].map(i=>starts[start[0]][i>>1]*starts[start[1]][i&1]),end=run(s0,gates),answer=tex(end);
    if(answer===tex(s0))continue;
    // Each slip is a plausible way to misread or mis-trace the circuit.
    const slips=[
     [run(s0,gates.map(g=>g.kind==='CNOT'?{kind:'CNOT',c:g.t,t:g.c}:g)),'This is the result with control and target of the CNOT exchanged. The dot marks the control; the \\(\\oplus\\) marks the target.'],
     [run(s0,[...gates].reverse()),'This is the result of applying the gates from right to left. A circuit is read left to right, in the order the gates act.'],
     [run(s0,gates.map(g=>g.kind==='CNOT'?g:{...g,wire:1-g.wire})),'This is the result of applying each single-qubit gate to the other wire.'],
     [[end[0],end[2],end[1],end[3]],'This is the right state with the two qubits read in the opposite order. In \\(\\ket{ab}\\), \\(a\\) is the top qubit.'],
     ...gates.map((g,k)=>[run(s0,gates.filter((_,j)=>j!==k)),`This is the result if ${name(g)} is skipped.`]),
     ...[0,1,2,3].filter(i=>Math.abs(end[i])>1e-9).map(i=>[end.map((a,j)=>j===i?-a:a),'This state has the right terms, but one relative sign is wrong. Track the minus signs that \\(H\\) and \\(Z\\) produce on \\(\\ket1\\).'])
    ];
    const seen=new Set([answer]),wrong=[];
    for(const [v,why] of slips.sort(()=>Math.random()-.5).sort((a,b)=>(a[1].includes('relative sign'))-(b[1].includes('relative sign')))){const t=tex(v);if(!seen.has(t)){seen.add(t);wrong.push({t,why})}if(wrong.length===3)break}
    if(wrong.length<3)continue;
    const choices=[{t:answer,right:true},...wrong].sort(()=>Math.random()-.5);
    return {start,gates,s0,end,choices};
   }
  }
  function drawCircuit(){
   const {start,gates}=puzzle,W=96+gates.length*62+44,ys=[38,92];
   svg.setAttribute('viewBox',`0 0 ${W} 120`);svg.replaceChildren();
   ys.forEach((y,w)=>{
    node(svg,'path',{d:`M64 ${y}H${W-20}`,class:'lf-thin'});
    label(svg,30,y+5,`|${start[w]}⟩`,{'data-tex':`\\ket{${start[w]}}`});
   });
   gates.forEach((g,k)=>{
    const x=110+k*62;
    if(g.kind==='CNOT'){
     const cy=ys[g.c],ty=ys[g.t];
     node(svg,'path',{d:`M${x} ${Math.min(cy,ty)}V${Math.max(cy,ty)}`,class:'lf-thin',style:'stroke-width:1.8'});
     node(svg,'circle',{cx:x,cy,r:5,class:'lf-dot'});
     node(svg,'circle',{cx:x,cy:ty,r:11,class:'lf-node'});
     node(svg,'path',{d:`M${x-11} ${ty}H${x+11}M${x} ${ty-11}V${ty+11}`,class:'lf-thin',style:'stroke-width:1.6'});
    }else{
     node(svg,'rect',{x:x-16,y:ys[g.wire]-16,width:32,height:32,rx:3,class:'lf-node'});
     label(svg,x,ys[g.wire]+5,g.kind,{'data-tex':g.kind});
    }
   });
   svg.setAttribute('aria-label',`Start in |${start[0]}⟩ on the top qubit and |${start[1]}⟩ on the bottom qubit, then apply, in order: `+gates.map(g=>g.kind==='CNOT'?`CNOT with control on qubit ${g.c+1}`:`${g.kind} on qubit ${g.wire+1}`).join(', ')+'.');
   typesetSvg(svg);
  }
  function answer(choice,button){
   const buttons=[...optionsBox.querySelectorAll('button')];
   buttons.forEach((b,i)=>{b.disabled=true;if(puzzle.choices[i].right)b.classList.add('quiz-right')});
   tally.tries++;
   if(choice.right){tally.right++;math(status,`Correct. ${tally.right} of ${tally.tries} right so far.`)}
   else{button.classList.add('quiz-wrong');math(status,`Not this one. ${choice.why} ${tally.right} of ${tally.tries} right so far.`)}
   let v=puzzle.s0;
   const rows=[`<li>Start: \\(\\ket{${puzzle.start[0]}}\\otimes\\ket{${puzzle.start[1]}}=${tex(v)}\\)</li>`];
   puzzle.gates.forEach(g=>{v=gate(v,g);rows.push(`<li>${name(g)}: \\(${tex(v)}\\)</li>`)});
   math(trace,`<p>Trace, one gate at a time:</p><ol>${rows.join('')}</ol>`);
   trace.hidden=false;
  }
  function fresh(){
   puzzle=make();drawCircuit();
   optionsBox.replaceChildren();
   puzzle.choices.forEach((c,i)=>{const b=document.createElement('button');b.type='button';math(b,`<span class="quiz-letter">${'ABCD'[i]}</span> \\(${c.t}\\)`);b.onclick=()=>answer(c,b);optionsBox.append(b)});
   math(status,'Choose the state the register is in after the last gate. States that differ only by an overall sign are the same state, so each is written with its first term positive.');
   trace.hidden=true;trace.replaceChildren();
   lab.dataset.answer=puzzle.choices.find(c=>c.right).t;
  }
  lab.querySelector('[data-random]').onclick=fresh;
  fresh();
 });
 // Chapter 7 practice: draw an oracle for a random function and a one-query circuit that reveals its global property.
 document.querySelectorAll('[data-lab="oracle-builder"]').forEach(lab=>{
  lab.querySelector('.lab-fallback').hidden=true;lab.querySelectorAll('[data-live]').forEach(e=>e.hidden=false);
  const int=(lo,hi)=>lo+Math.floor(Math.random()*(hi-lo+1)),pick=a=>a[int(0,a.length-1)],shuffle=a=>{a=[...a];for(let i=a.length-1;i>0;i--){const j=int(0,i);[a[i],a[j]]=[a[j],a[i]]}return a};
  const pop=v=>{let c=0;for(;v;v>>=1)c+=v&1;return c},dot=(a,b)=>pop(a&b)&1,bits=(v,n)=>v.toString(2).padStart(n,'0'),range=k=>[...Array(k).keys()];
  const holder=lab.querySelector('[data-stage]'),task=lab.querySelector('[data-task]'),table=lab.querySelector('[data-table]'),report=lab.querySelector('[data-report]'),bars=lab.querySelector('[data-bars]');
  let tool='H',p,grid,regions;
  // f(x)=s·x⊕b for some s and b, or null.
  function affine(f){const b=f[0];for(let s=0;s<f.length;s++)if(f.every((v,x)=>v===(dot(s,x)^b)))return {s,b};return null}
  // Reference oracle as grid columns. Wires 0..n-1 are x_1..x_n; wire n is the target.
  function reference(g,n){
   const aff=affine(g),cols=[],col=()=>Array(n+1).fill(null),flip=ctrl=>{const c=col();ctrl.forEach(j=>c[j]='C');c[n]='T';return c},xs=ws=>{const c=col();ws.forEach(j=>c[j]='X');return c};
   if(aff){range(n).forEach(j=>{if(aff.s>>(n-1-j)&1)cols.push(flip([j]))});if(aff.b)cols.push(xs([n]));return cols}
   g.forEach((v,a)=>{if(!v)return;const m=range(n).filter(j=>!(a>>(n-1-j)&1));if(m.length)cols.push(xs(m));cols.push(flip(range(n)));if(m.length)cols.push(xs(m))});
   return cols;
  }
  function make(){
   const n=pick([2,3]),N=2**n,kind=pick(['dj','bv']);let f,s=0;
   if(kind==='bv'){s=int(1,N-1);f=range(N).map(x=>dot(s,x))}
   else if(Math.random()<.3)f=Array(N).fill(int(0,1));
   else{const on=new Set(shuffle(range(N)).slice(0,N/2));f=range(N).map(x=>on.has(x)?1:0)}
   return {n,N,kind,f,s};
  }
  // Simulation on n+1 qubits; the target is the least significant bit of the index.
  const bit=(i,w,n)=>i>>(n-w)&1;
  function valid(col){const t=col.filter(v=>v==='T').length,c=col.filter(v=>v==='C').length,g=col.filter(v=>v==='H'||v==='X').length;return !t&&!c||t===1&&!g}
  function apply(v,col,n){
   v=[...v];const D=v.length;
   if(col.includes('T')){const tb=1<<(n-col.indexOf('T')),cs=range(n+1).filter(w=>col[w]==='C');for(let i=0;i<D;i++)if(!(i&tb)&&cs.every(w=>bit(i,w,n)))[v[i],v[i|tb]]=[v[i|tb],v[i]];return v}
   col.forEach((g,w)=>{if(g!=='H'&&g!=='X')return;const b=1<<(n-w);for(let i=0;i<D;i++)if(!(i&b)){const a=v[i],c=v[i|b];v[i]=g==='H'?(a+c)*Math.SQRT1_2:c;v[i|b]=g==='H'?(a-c)*Math.SQRT1_2:a}});
   return v;
  }
  const runCols=(v,cols,n)=>cols.reduce((u,col)=>apply(u,col,n),v);
  const query=(v,g)=>{const u=Array(v.length).fill(0);v.forEach((a,i)=>{u[(i>>1)*2+((i&1)^g[i>>1])]+=a});return u};
  const basis=(i,D)=>{const v=Array(D).fill(0);v[i]=1;return v};
  const probs=v=>{const P=Array(v.length/2).fill(0);v.forEach((a,i)=>P[i>>1]+=a*a);return P};
  const tuple=g=>`(${g.join(',')})`;
  // Drawing
  const colW=36,gap=18,left=72,top=40,rowH=44;
  const cx=c=>left+18+c*colW+gap*regions.findIndex(r=>c>=r.from&&c<r.to);
  const wy=w=>top+24+w*rowH;
  function draw(focus){
   const {n}=p,C=grid.length,W=cx(C-1)+18+64,H=wy(n)+30;
   const svg=document.createElementNS(NS,'svg');svg.setAttribute('viewBox',`0 0 ${W} ${H}`);svg.setAttribute('role','group');svg.setAttribute('aria-label','Circuit editor: choose a gate, then a place on a wire');svg.style.cssText='width:100%;height:auto';
   regions.forEach(r=>{const x0=cx(r.from)-22,x1=cx(r.to-1)+22;node(svg,'rect',{x:x0,y:top,width:x1-x0,height:H-top-6,rx:6,class:'gq-region'+(r.name==='Oracle'?' oracle':'')});label(svg,(x0+x1)/2,top-10,r.name,{class:'lf-caption'})});
   grid.forEach((col,c)=>{if(!valid(col))node(svg,'rect',{x:cx(c)-17,y:top+2,width:34,height:H-top-10,class:'gq-invalid'})});
   range(n+1).forEach(w=>{node(svg,'path',{d:`M${left-6} ${wy(w)}H${w<n?W-46:W-20}`,class:'lf-thin'});label(svg,14,wy(w)+5,w<n?`x${w+1}`:'y',{'data-tex':w<n?`x_${w+1}`:'y','text-anchor':'start'});label(svg,left-12,wy(w)+5,'|0⟩',{'data-tex':'\\ket{0}','text-anchor':'end'})});
   range(n).forEach(w=>{const x=W-44,y=wy(w);node(svg,'rect',{x,y:y-13,width:32,height:26,rx:3,class:'lf-node'});node(svg,'path',{d:`M${x+7} ${y+7}A9 9 0 0 1 ${x+25} ${y+7}M${x+16} ${y+7}l6 -12`,class:'lf-thin'})});
   grid.forEach((col,c)=>{
    const x=cx(c),link=range(n+1).filter(w=>col[w]==='C'||col[w]==='T');
    if(link.length>1)node(svg,'path',{d:`M${x} ${wy(Math.min(...link))}V${wy(Math.max(...link))}`,class:'lf-thin',style:'stroke-width:1.8'});
    col.forEach((g,w)=>{const y=wy(w);
     if(g==='C')node(svg,'circle',{cx:x,cy:y,r:5,class:'lf-dot'});
     else if(g==='T'){node(svg,'circle',{cx:x,cy:y,r:10,class:'lf-node'});node(svg,'path',{d:`M${x-10} ${y}H${x+10}M${x} ${y-10}V${y+10}`,class:'lf-thin',style:'stroke-width:1.6'})}
     else if(g){node(svg,'rect',{x:x-13,y:y-13,width:26,height:26,rx:3,class:'lf-node'});label(svg,x,y+5,g,{'data-tex':g})}
    });
   });
   grid.forEach((col,c)=>range(n+1).forEach(w=>{
    const r=regions.find(r=>c>=r.from&&c<r.to),name=w<n?`x${w+1}`:'target y',what={H:'H',X:'X',C:'control',T:'target flip'}[col[w]]||'empty';
    const cell=node(svg,'rect',{x:cx(c)-18,y:wy(w)-21,width:36,height:42,class:'gq-cell',tabindex:0,role:'button','aria-label':`${r.name} step ${c-r.from+1}, wire ${name}: ${what}`,'data-cell':`${c},${w}`});
    const act=()=>place(c,w);cell.addEventListener('click',act);cell.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();act()}});
   }));
   holder.replaceChildren(svg);typesetSvg(svg);
   if(focus)svg.querySelector(`[data-cell="${focus}"]`)?.focus();
  }
  function place(c,w){const v=grid[c][w];grid[c][w]=tool==='E'||v===tool?null:tool;stale();draw(`${c},${w}`)}
  function stale(){report.replaceChildren();bars.hidden=true;bars.replaceChildren();lab.dataset.result=''}
  lab.querySelectorAll('[data-tool]').forEach(b=>b.onclick=()=>{tool=b.dataset.tool;lab.querySelectorAll('[data-tool]').forEach(o=>o.setAttribute('aria-pressed',String(o===b)))});
  // Checking
  function oracleProblems(cols){
   const {n,N,f}=p,D=2*N,out=[];
   for(const x of range(N)){
    let msg=null;
    for(const y of [0,1]){
     const i=2*x+y,v=runCols(basis(i,D),cols,n),j=v.findIndex(a=>Math.abs(Math.abs(a)-1)<1e-9),a=bits(x,n);
     if(j<0)msg=`it turns \\(\\ket{${a}}\\ket{${y}}\\) into a superposition, but an oracle sends each basis state to a basis state`;
     else if(j>>1!==x)msg=`it changes the input \\(${a}\\) into \\(${bits(j>>1,n)}\\); the oracle must leave the input unchanged`;
     else if((j&1)!==(y^f[x]))msg=f[x]?`it does not flip the target on input \\(${a}\\), where \\(f=1\\)`:`it flips the target on input \\(${a}\\), where \\(f=0\\)`;
     else if(v[j]<0)msg=`it gives \\(\\ket{${a}}\\ket{${y}}\\) a minus sign`;
     if(msg)break;
    }
    if(msg)out.push(msg);
   }
   return out;
  }
  function detection(pre,post){
   const {n,N,kind}=p,D=2*N,start=runCols(basis(0,D),pre,n),dist=g=>probs(runCols(query(start,g),post,n));
   if(kind==='bv'){
    const seen=new Map;
    for(let s=0;s<N;s++){
     const P=dist(range(N).map(x=>dot(s,x))),z=P.findIndex(q=>q>1-1e-9);
     if(z<0)return {ok:false,msg:`For the hidden string \\(s=${bits(s,n)}\\), the measurement has no certain outcome, so one run cannot name \\(s\\).`};
     if(seen.has(z))return {ok:false,msg:`The hidden strings \\(s=${bits(seen.get(z),n)}\\) and \\(s=${bits(s,n)}\\) both give outcome \\(${bits(z,n)}\\), so that outcome cannot name \\(s\\).`};
     seen.set(z,s);
    }
    const plain=[...seen].every(([z,s])=>z===s);
    return {ok:true,msg:plain?'Every hidden string \\(s\\) gives a certain outcome, and that outcome is \\(s\\) itself.':'Every hidden string \\(s\\) gives its own certain outcome, so one run names \\(s\\).'};
   }
   const fns=range(2**N).map(m=>range(N).map(x=>m>>x&1)).filter(g=>{const w=g.reduce((a,b)=>a+b,0);return w===0||w===N||w===N/2});
   const cons=fns.filter(g=>g.every(v=>v===g[0])),bal=fns.filter(g=>!g.every(v=>v===g[0]));
   const sup=g=>new Set(dist(g).map((q,z)=>q>1e-9?z:-1).filter(z=>z>=0));
   const cs=cons.map(g=>[g,sup(g)]),constOut=new Set(cs.flatMap(([,S])=>[...S]));
   for(const h of bal){const S=sup(h);for(const z of S)if(constOut.has(z)){const g=cs.find(([,T])=>T.has(z))[0];return {ok:false,msg:`The constant function \\(${tuple(g)}\\) and the balanced function \\(${tuple(h)}\\) can both give outcome \\(${bits(z,n)}\\), so that outcome cannot tell them apart.`}}}
   const list=[...constOut].sort((a,b)=>a-b).map(z=>bits(z,n));
   return {ok:true,msg:`Outcome ${list.map(z=>`\\(${z}\\)`).join(' or ')} means constant; every other outcome means balanced. This holds for all ${cons.length+bal.length} functions the promise allows, not only this one.`};
  }
  function check(){
   const {n,N,f,kind,s}=p,[pre,ora,post]=regions.map(r=>grid.slice(r.from,r.to));
   const bad=grid.findIndex(col=>!valid(col));
   if(bad>=0){const r=regions.find(r=>bad>=r.from&&bad<r.to);math(report,`<p>${r.name} step ${bad-r.from+1} (shaded) is not a gate. A column holds either single-qubit gates or one controlled flip: exactly one target \\(\\oplus\\) and any number of controls.</p>`);lab.dataset.result='invalid';return}
   const op=oracleProblems(ora),allWrong=op.length===N&&op.every(m=>m.includes('target on input'));
   const det=detection(pre,post);
   const parts=[];
   parts.push(op.length?`<p><strong>Oracle: not yet.</strong> ${allWrong?'It computes \\(1\\oplus f(x)\\) instead of \\(f(x)\\): every target flip is reversed.':`On ${op.length} input${op.length>1?'s':''}, ${op.slice(0,3).join('; ')}${op.length>3?'; …':''}.`}</p>`:`<p><strong>Oracle: correct.</strong> It sends every \\(\\ket{x}\\ket{y}\\) to \\(\\ket{x}\\ket{y\\oplus f(x)}\\).</p>`);
   parts.push(det.ok?`<p><strong>Detection: correct.</strong> ${det.msg}</p>`:`<p><strong>Detection: not yet.</strong> ${det.msg} Check that the target enters the oracle as \\(\\ket{-}\\) and that each input passes through \\(H\\) before and after the query.</p>`);
   const P=probs(runCols(basis(0,2*N),grid,n));
   if(!op.length&&det.ok){const z=P.findIndex(q=>q>1e-9),C=f.every(v=>v===f[0]);parts.push(`<p>For this \\(f\\) your circuit gives ${P.filter(q=>q>1e-9).length===1?`\\(${bits(z,n)}\\) with certainty`:'the outcomes shown below'}, so ${kind==='bv'?`\\(s=${bits(s,n)}\\)`:`\\(f\\) is ${C?'constant':'balanced'}`}, after a single query.</p>`)}
   math(report,parts.join(''));
   bars.replaceChildren();bars.hidden=false;chart(lab,range(N).map(z=>bits(z,n)))(P.map(Math.sqrt));
   lab.dataset.result=!op.length&&det.ok?'pass':'fail';
  }
  function blank(){grid=range(regions.at(-1).to).map(()=>Array(p.n+1).fill(null))}
  function solution(){
   blank();const {n,f}=p,o=regions[1];
   grid[0][n]='X';range(n+1).forEach(w=>grid[1][w]='H');
   reference(f,n).forEach((col,k)=>grid[o.from+k]=col);
   range(n).forEach(w=>grid[regions[2].from][w]='H');
   draw();check();
  }
  function fresh(){
   p=make();const {n,N,f,kind}=p,k=n===2?9:12;
   regions=[{name:'Prepare',from:0,to:2},{name:'Oracle',from:2,to:2+k},{name:'Interfere',from:2+k,to:4+k}];
   blank();stale();
   math(task,kind==='bv'?`\\(f(x)=s\\cdot x\\) for a hidden string \\(s\\in\\{0,1\\}^{${n}}\\). Draw a circuit for its oracle \\(U_f\\) in the Oracle region, then add gates in the other two regions so that measuring the inputs after one query reveals \\(s\\).`:`\\(f:\\{0,1\\}^{${n}}\\to\\{0,1\\}\\) is promised to be constant or balanced. Draw a circuit for its oracle \\(U_f\\) in the Oracle region, then add gates in the other two regions so that measuring the inputs after one query decides which it is.`);
   math(table,`<table><tr><th scope="row">\\(x\\)</th>${f.map((_,x)=>`<td>${bits(x,n)}</td>`).join('')}</tr><tr><th scope="row">\\(f(x)\\)</th>${f.map(v=>`<td>${v}</td>`).join('')}</tr></table>`);
   lab.dataset.kind=kind;lab.dataset.table=f.join('');
   draw();
  }
  lab.querySelector('[data-check]').onclick=check;
  lab.querySelector('[data-clear]').onclick=()=>{blank();stale();draw()};
  lab.querySelector('[data-solution]').onclick=solution;
  lab.querySelector('[data-random]').onclick=fresh;
  fresh();
 });
 // Chapter 8 practice: a short circuit hidden inside a longer one by identities; identify or simplify it.
 document.querySelectorAll('[data-lab="identities"]').forEach(lab=>{
  lab.querySelector('.lab-fallback').hidden=true;lab.querySelectorAll('[data-live]').forEach(e=>e.hidden=false);
  const R=Math.SQRT1_2,rnd=k=>Math.floor(Math.random()*k),pick=a=>a[rnd(a.length)],shuffle=a=>{a=[...a];for(let i=a.length-1;i>0;i--){const j=rnd(i+1);[a[i],a[j]]=[a[j],a[i]]}return a};
  const q=sel=>lab.querySelector(sel),stage=q('[data-stage]'),options=q('[data-options]'),palette=q('[data-palette]'),answerBox=q('[data-answer]'),status=q('[data-status]'),trace=q('[data-trace]'),prompt=q('[data-prompt]');
  // Two qubits; qubit 0 is the top wire and the more significant bit.
  const G={H:w=>({g:'H',w}),X:w=>({g:'X',w}),Z:w=>({g:'Z',w}),CX:(c,t)=>({g:'CX',c,t}),CZ:()=>({g:'CZ'})},other=w=>1-w;
  const singles=[G.H(0),G.H(1),G.X(0),G.X(1),G.Z(0),G.Z(1),G.CX(0,1),G.CX(1,0),G.CZ()];
  function apply(v,x){
   v=[...v];
   if(x.g==='CX'){const cb=x.c===0?2:1,tb=x.t===0?2:1;for(let i=0;i<4;i++)if(i&cb&&!(i&tb))[v[i],v[i|tb]]=[v[i|tb],v[i]];return v}
   if(x.g==='CZ'){v[3]=-v[3];return v}
   const b=x.w===0?2:1;
   for(let i=0;i<4;i++)if(!(i&b)){const a=v[i],c=v[i|b];v[i]=x.g==='H'?(a+c)*R:x.g==='X'?c:a;v[i|b]=x.g==='H'?(a-c)*R:x.g==='X'?a:-c}
   return v;
  }
  const run=(circ,v)=>circ.reduce(apply,v),basis=i=>[0,1,2,3].map(j=>j===i?1:0),outputs=circ=>[0,1,2,3].map(i=>run(circ,basis(i)));
  // The sign s with A = s·B on every input, or 0 if there is none. All gates here are real, so s is ±1.
  function sign(A,B){const a=outputs(A).flat(),b=outputs(B).flat(),i=b.findIndex(x=>Math.abs(x)>1e-9),s=a[i]/b[i];return Math.abs(Math.abs(s)-1)<1e-9&&a.every((x,k)=>Math.abs(x-s*b[k])<1e-9)?s:0}
  const same=(A,B)=>sign(A,B)!==0;
  const qb=w=>`qubit ${w+1}`,name=x=>x.g==='CX'?`a CNOT from ${qb(x.c)} to ${qb(x.t)}`:x.g==='CZ'?'CZ':`\\(${x.g}\\) on ${qb(x.w)}`;
  function at(c,test,make){const ks=c.map((x,k)=>test(x)?k:-1).filter(k=>k>=0);if(!ks.length)return null;const k=pick(ks),r=make(c[k]);return {circ:[...c.slice(0,k),...r.seq,...c.slice(k+1)],why:r.why}}
  // Each rule lengthens a circuit without changing it; "why" describes the reverse simplification.
  const pair=c=>{const k=rnd(c.length+1),x=pick(singles);return {circ:[...c.slice(0,k),x,x,...c.slice(k)],why:`Delete the adjacent pair ${name(x)}, ${name(x)}: the gate is its own inverse.`}};
  const rules=[
   c=>at(c,x=>x.g==='X'||x.g==='Z',x=>{const y=x.g==='X'?'Z':'X';return {seq:[G.H(x.w),G[y](x.w),G.H(x.w)],why:`Replace \\(H\\), \\(${y}\\), \\(H\\) on ${qb(x.w)} by \\(${x.g}\\), since \\(H${y}H=${x.g}\\).`}}),
   c=>at(c,x=>x.g==='CX',x=>({seq:[G.H(x.t),G.CZ(),G.H(x.t)],why:`Replace \\(H\\) on ${qb(x.t)}, CZ, \\(H\\) on ${qb(x.t)} by ${name(x)}: Hadamards on the target turn the controlled sign into a controlled flip.`})),
   c=>at(c,x=>x.g==='CZ',()=>{const t=rnd(2),y=G.CX(other(t),t);return {seq:[G.H(t),y,G.H(t)],why:`Replace \\(H\\) on ${qb(t)}, ${name(y)}, \\(H\\) on ${qb(t)} by CZ.`}}),
   c=>at(c,x=>x.g==='CX',x=>({seq:[G.H(0),G.H(1),G.CX(x.t,x.c),G.H(0),G.H(1)],why:`Hadamards on both qubits before and after a CNOT reverse its direction, so these five gates are ${name(x)}.`})),
   c=>at(c,x=>x.g==='X',x=>{const t=other(x.w),y=G.CX(x.w,t);return {seq:[y,G.X(x.w),G.X(t),y],why:`An \\(X\\) on the control passes through a CNOT as \\(X\\) on both qubits. So ${name(y)}, \\(X\\) on both qubits, and the same CNOT again equal \\(X\\) on ${qb(x.w)}.`}}),
   c=>at(c,x=>x.g==='Z',x=>{const s=other(x.w),y=G.CX(s,x.w);return {seq:[y,G.Z(s),G.Z(x.w),y],why:`A \\(Z\\) on the target passes through a CNOT as \\(Z\\) on both qubits. So ${name(y)}, \\(Z\\) on both qubits, and the same CNOT again equal \\(Z\\) on ${qb(x.w)}.`}}),
   c=>at(c,x=>x.g==='X',x=>({seq:[G.Z(x.w),G.X(x.w),G.Z(x.w)],why:`\\(ZXZ=-X\\) on ${qb(x.w)}. The sign is global, so the three gates equal \\(X\\).`})),
   c=>at(c,x=>x.g==='X',x=>{const o=other(x.w);return {seq:[G.CZ(),G.X(x.w),G.Z(o),G.CZ()],why:`An \\(X\\) passes through CZ by leaving \\(Z\\) on the other qubit. So CZ, \\(X\\) on ${qb(x.w)}, \\(Z\\) on ${qb(o)}, CZ equal \\(X\\) on ${qb(x.w)}.`}})
  ];
  function target(){
   for(;;){const t=Array.from({length:Math.random()<.5?1:2},()=>pick(singles));
    if(same(t,[])||t.length===2&&singles.some(x=>same(t,[x])))continue;return t}
  }
  function make(){
   for(;;){
    const T=target(),want=2+rnd(2),steps=[];let c=T,paired=false;
    for(let tries=0;tries<40&&steps.length<want;tries++){
     const usePair=!paired&&Math.random()<.2,out=usePair?pair(c):pick(rules)(c);
     if(!out||out.circ.length>9)continue;
     if(!same(out.circ,c))throw Error('identity rule changed the circuit');
     if(usePair)paired=true;c=out.circ;steps.push({circ:c,why:out.why});
    }
    if(steps.length<2||c.length<4)continue;
    return {T,C:c,steps};
   }
  }
  // Slips: a gate on the wrong qubit, the wrong gate, a reversed CNOT, a dropped gate, a stray Z, or the wrong order.
  function choices(){
   const {T,C}=p,cands=[];
   T.forEach((x,k)=>{
    const put=y=>cands.push([...T.slice(0,k),y,...T.slice(k+1)]);
    if(x.g==='CX'){put(G.CX(x.t,x.c));put(G.CZ());put(G.X(x.t))}
    else if(x.g==='CZ'){put(G.CX(0,1));put(G.CX(1,0));put(G.Z(rnd(2)))}
    else{put(G[x.g](other(x.w)));['H','X','Z'].filter(g=>g!==x.g).forEach(g=>put(G[g](x.w)))}
    cands.push([...T.slice(0,k),...T.slice(k+1)]);
    cands.push([...T.slice(0,k+1),G.Z(rnd(2)),...T.slice(k+1)]);
   });
   if(T.length===2)cands.push([T[1],T[0]]);
   for(let i=0;i<30;i++)cands.push(target());
   const picked=[];
   for(const d of [...shuffle(cands.slice(0,cands.length-30)),...cands.slice(-30)]){if(picked.length===3)break;if(!same(d,C)&&!picked.some(e=>same(e,d)))picked.push(d)}
   return shuffle([{circ:T,right:true},...picked.map(circ=>({circ}))]);
  }
  function draw(circ,scale=1){
   const W=Math.max(150,62+circ.length*44+16),ys=[24,70],svg=document.createElementNS(NS,'svg');
   svg.setAttribute('viewBox',`0 0 ${W} 94`);svg.setAttribute('role','img');svg.style.cssText=`width:100%;max-width:${Math.round(W*scale)}px;height:auto`;
   ys.forEach((y,w)=>{node(svg,'path',{d:`M38 ${y}H${W-8}`,class:'lf-thin'});label(svg,18,y+5,`q${w+1}`,{'data-tex':`q_${w+1}`})});
   if(!circ.length)label(svg,(38+W)/2,52,'no gates',{class:'lf-caption'});
   circ.forEach((x,k)=>{
    const X=66+k*44;
    if(x.g==='CX'||x.g==='CZ'){
     node(svg,'path',{d:`M${X} ${ys[0]}V${ys[1]}`,class:'lf-thin',style:'stroke-width:1.8'});
     if(x.g==='CZ')ys.forEach(y=>node(svg,'circle',{cx:X,cy:y,r:5,class:'lf-dot'}));
     else{const ty=ys[x.t];node(svg,'circle',{cx:X,cy:ys[x.c],r:5,class:'lf-dot'});node(svg,'circle',{cx:X,cy:ty,r:11,class:'lf-node'});node(svg,'path',{d:`M${X-11} ${ty}H${X+11}M${X} ${ty-11}V${ty+11}`,class:'lf-thin',style:'stroke-width:1.6'})}
    }else{const y=ys[x.w];node(svg,'rect',{x:X-15,y:y-15,width:30,height:30,rx:3,class:'lf-node'});label(svg,X,y+5,x.g,{'data-tex':x.g})}
   });
   svg.setAttribute('aria-label',circ.length?'Circuit: '+circ.map(x=>name(x).replace(/\\\(|\\\)/g,'')).join(', then ')+'.':'A circuit with no gates.');
   return svg;
  }
  const show=(box,svg)=>{box.append(svg);typesetSvg(svg);return svg};
  // A real two-qubit state as a common factor times a signed sum of kets.
  function tex(v){
   const on=[0,1,2,3].filter(i=>Math.abs(v[i])>1e-9),m=Math.abs(v[on[0]]),f=v[on[0]]<0?-1:1;
   const factor=Math.abs(m-1)<1e-9?'':Math.abs(m-R)<1e-9?'\\tfrac{1}{\\sqrt2}':Math.abs(m-.5)<1e-9?'\\tfrac12':m.toFixed(3);
   const sum=on.map((i,k)=>(f*v[i]<0?'-':k?'+':'')+`\\ket{${i.toString(2).padStart(2,'0')}}`).join('');
   return (f<0?'-':'')+(on.length>1&&factor?`${factor}(${sum})`:factor+sum);
  }
  function explain(){
   trace.replaceChildren();
   const head=document.createElement('p');math(head,'One way to simplify it, undoing one identity at a time:');
   const ol=document.createElement('ol');
   for(let i=p.steps.length-1;i>=0;i--){const li=document.createElement('li'),t=document.createElement('p');math(t,p.steps[i].why);li.append(t);show(li,draw(i?p.steps[i-1].circ:p.T,.8));ol.append(li)}
   trace.append(head,ol);trace.hidden=false;
  }
  let p,mode='identify',ans=[],tally={right:0,tries:0};
  function score(ok){tally.tries++;if(ok)tally.right++;return ` ${tally.right} of ${tally.tries} right so far.`}
  function renderAnswer(){answerBox.replaceChildren();show(answerBox,draw(ans));lab.dataset.answer=JSON.stringify(ans)}
  function render(){
   lab.querySelectorAll('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mode===mode)));
   q('[data-identify]').hidden=mode!=='identify';q('[data-simplify]').hidden=mode!=='simplify';
   trace.hidden=true;trace.replaceChildren();
   if(mode==='identify'){
    math(prompt,'Which circuit below equals the circuit above, up to a global sign?');
    options.replaceChildren();
    p.choices.forEach((c,i)=>{const b=document.createElement('button');b.type='button';const tag=document.createElement('span');tag.className='quiz-letter';tag.textContent='ABCD'[i];b.append(tag);show(b,draw(c.circ));
     b.onclick=()=>{options.querySelectorAll('button').forEach((o,j)=>{o.disabled=true;if(p.choices[j].right)o.classList.add('quiz-right')});
      if(c.right)math(status,'Correct.'+score(true));
      else{b.classList.add('quiz-wrong');const i=[0,1,2,3].find(k=>{const u=run(c.circ,basis(k)),v=run(p.C,basis(k)),s=sign(c.circ,p.C)||1;return u.some((x,m)=>Math.abs(x-s*v[m])>1e-9)})??0;
       math(status,`Not this one. On \\(\\ket{${i.toString(2).padStart(2,'0')}}\\) it gives \\(${tex(run(c.circ,basis(i)))}\\), but the circuit above gives \\(${tex(run(p.C,basis(i)))}\\).`+score(false))}
      explain()};
     options.append(b)});
    math(status,'Choose the short circuit. Check a candidate on the four basis states, or simplify the long circuit with identities.');
   }else{
    const k=p.T.length;
    math(prompt,`Build a circuit equal to the one above, up to a global sign, with as few gates as you can. ${k===1?'One gate':'Two gates'} suffice${k===1?'s':''}.`);
    renderAnswer();math(status,'Add gates in time order, left to right.');
   }
  }
  function check(){
   const k=p.T.length;
   if(same(ans,p.C)){
    if(ans.length<=k)math(status,`Correct: your circuit equals the one above${sign(ans,p.C)<0?', up to the global sign \\(-1\\)':''}, with ${ans.length} gate${ans.length===1?'':'s'}.`+score(true));
    else math(status,`Your circuit is equal to the one above, but it can be shortened to ${k} gate${k===1?'':'s'}.`+score(false));
   }else{
    const s0=outputs(ans),s1=outputs(p.C);let s=0;
    for(let i=0;i<4&&!s;i++){const m=s1[i].findIndex(x=>Math.abs(x)>1e-9);if(Math.abs(s0[i][m])>1e-9)s=Math.sign(s0[i][m]/s1[i][m])}
    s=s||1;const i=[0,1,2,3].find(k=>s0[k].some((x,m)=>Math.abs(x-s*s1[k][m])>1e-9));
    const rel=s0[i].every((x,m)=>Math.abs(x+s*s1[i][m])<1e-9)?' The two differ only by a sign on this input but not on the others, so the sign is relative, not global.':'';
    math(status,`Not equal. On \\(\\ket{${i.toString(2).padStart(2,'0')}}\\) your circuit gives \\(${ans.length?tex(s0[i]):`\\ket{${i.toString(2).padStart(2,'0')}}`}\\), but the circuit above gives \\(${tex(s1[i])}\\).${rel}`+score(false));
   }
   lab.dataset.result=same(ans,p.C)&&ans.length<=k?'pass':'fail';
   explain();
  }
  singles.forEach(x=>{const b=document.createElement('button');b.type='button';math(b,x.g==='CX'?`CNOT \\(${x.c+1}\\to${x.t+1}\\)`:x.g==='CZ'?'CZ':`\\(${x.g}\\) on \\(${x.w+1}\\)`);b.onclick=()=>{if(ans.length<9){ans.push(x);renderAnswer()}};palette.append(b)});
  q('[data-undo]').onclick=()=>{ans.pop();renderAnswer()};
  q('[data-clear]').onclick=()=>{ans=[];renderAnswer()};
  q('[data-check]').onclick=check;
  lab.querySelectorAll('[data-mode]').forEach(b=>b.onclick=()=>{mode=b.dataset.mode;ans=[];render()});
  function fresh(){p=make();p.choices=choices();ans=[];stage.replaceChildren();show(stage,draw(p.C));lab.dataset.target=JSON.stringify(p.T);lab.dataset.result='';render()}
  q('[data-random]').onclick=fresh;
  fresh();
 });
 // Chapter 8 sandbox: build two circuits on two qubits and compare them on every basis input.
 document.querySelectorAll('[data-lab="circuit-sandbox"]').forEach(lab=>{
  lab.querySelector('.lab-fallback').hidden=true;lab.querySelectorAll('[data-live]').forEach(e=>e.hidden=false);
  const NQ=2,NC=6,R=Math.SQRT1_2,result=lab.querySelector('[data-result]'),verdict=lab.querySelector('[data-verdict]'),preset=lab.querySelector('[data-preset]');
  let tool='H';
  const blank=()=>Array.from({length:NC},()=>Array(NQ).fill(null));
  const eds={A:blank(),B:blank()};
  // A column holds single-qubit gates, or controls with one target: a flip (⊕) or a Z.
  function valid(col){const c=col.filter(v=>v==='C').length,rest=col.filter(v=>v&&v!=='C');return !c||rest.length===1&&(rest[0]==='T'||rest[0]==='Z')}
  const bit=w=>w===0?2:1;
  function apply(v,col){
   v=[...v];
   if(col.includes('C')){
    const cs=[0,1].filter(w=>col[w]==='C'),t=col.findIndex(x=>x==='T'||x==='Z'),tb=bit(t),on=i=>cs.every(w=>i&bit(w));
    for(let i=0;i<4;i++){if(!on(i))continue;if(col[t]==='Z'){if(i&tb)v[i]=-v[i]}else if(!(i&tb))[v[i],v[i|tb]]=[v[i|tb],v[i]]}
    return v;
   }
   col.forEach((g,w)=>{if(!g)return;const b=bit(w);for(let i=0;i<4;i++)if(!(i&b)){const a=v[i],c=v[i|b];if(g==='H'){v[i]=(a+c)*R;v[i|b]=(a-c)*R}else if(g==='X'||g==='T'){v[i]=c;v[i|b]=a}else if(g==='Z')v[i|b]=-c}});
   return v;
  }
  const run=(grid,i)=>grid.reduce(apply,[0,1,2,3].map(j=>j===i?1:0));
  const mag=m=>Math.abs(m-1)<1e-9?'':Math.abs(m-R)<1e-9?'\\tfrac{1}{\\sqrt2}':Math.abs(m-.5)<1e-9?'\\tfrac12':Math.abs(m-R/2)<1e-9?'\\tfrac{1}{2\\sqrt2}':m.toFixed(3);
  const ket=i=>`\\ket{${i.toString(2).padStart(2,'0')}}`;
  // A real two-qubit state: a common factor when all amplitudes have one size, otherwise term by term.
  function tex(v){
   const on=[0,1,2,3].filter(i=>Math.abs(v[i])>1e-9),ms=on.map(i=>Math.abs(v[i]));
   if(!ms.every(m=>Math.abs(m-ms[0])<1e-9))return on.map((i,j)=>(v[i]<0?'-':j?'+':'')+mag(Math.abs(v[i]))+ket(i)).join('');
   const f=v[on[0]]<0?-1:1,factor=mag(ms[0]),sum=on.map((i,k)=>(f*v[i]<0?'-':k?'+':'')+ket(i)).join('');
   return (f<0?'-':'')+(on.length>1&&factor?`${factor}(${sum})`:factor+sum);
  }
  // The chosen product input.
  const one={'0':[1,0],'1':[0,1],'+':[R,R],'-':[R,-R]},pickers=[...lab.querySelectorAll('[data-input]')];
  const inputs=()=>pickers.map(x=>x.value);
  const inputState=()=>{const [a,b]=inputs().map(k=>one[k]);return [a[0]*b[0],a[0]*b[1],a[1]*b[0],a[1]*b[1]]};
  const inKet=k=>`\\ket{${k==='-'?'-':k}}`;
  function showStates(){
   for(const k of ['A','B']){
    const box=lab.querySelector(`[data-states="${k}"]`),rows=[];let v=inputState();
    rows.push(`<li>Input: \\(${inKet(inputs()[0])}${inKet(inputs()[1])}=${tex(v)}\\)</li>`);
    let broken=false;
    eds[k].forEach((col,c)=>{if(broken||!col.some(Boolean))return;if(!valid(col)){broken=true;rows.push(`<li>Step ${c+1} is not a gate.</li>`);return}v=apply(v,col);rows.push(`<li>After step ${c+1}: \\(${tex(v)}\\)</li>`)});
    if(!broken)rows.push(`<li><strong>Output:</strong> \\(${tex(v)}\\)</li>`);
    math(box,`<ol class="sandbox-states">${rows.join('')}</ol>`);
   }
  }
  pickers.forEach(x=>x.onchange=()=>{['A','B'].forEach(draw);showStates()});
  const colX=c=>58+c*44,wy=w=>30+w*48,W=colX(NC-1)+40;
  function draw(k){
   const grid=eds[k],box=lab.querySelector(`[data-editor="${k}"]`),svg=document.createElementNS(NS,'svg');
   svg.setAttribute('viewBox',`0 0 ${W} 104`);svg.setAttribute('role','group');svg.setAttribute('aria-label',`Circuit ${k} editor`);svg.style.cssText=`width:100%;max-width:${W}px;height:auto`;
   grid.forEach((col,c)=>{if(!valid(col))node(svg,'rect',{x:colX(c)-20,y:6,width:40,height:92,class:'gq-invalid'})});
   [0,1].forEach(w=>{node(svg,'path',{d:`M36 ${wy(w)}H${W-6}`,class:'lf-thin'});label(svg,16,wy(w)+5,`|${inputs()[w]}⟩`,{'data-tex':inKet(inputs()[w])})});
   grid.forEach((col,c)=>{
    const x=colX(c),link=[0,1].filter(w=>col[w]);
    if(col.includes('C')&&link.length>1)node(svg,'path',{d:`M${x} ${wy(0)}V${wy(1)}`,class:'lf-thin',style:'stroke-width:1.8'});
    col.forEach((g,w)=>{const y=wy(w);
     if(g==='C')node(svg,'circle',{cx:x,cy:y,r:5,class:'lf-dot'});
     else if(g==='T'){node(svg,'circle',{cx:x,cy:y,r:11,class:'lf-node'});node(svg,'path',{d:`M${x-11} ${y}H${x+11}M${x} ${y-11}V${y+11}`,class:'lf-thin',style:'stroke-width:1.6'})}
     else if(g){node(svg,'rect',{x:x-14,y:y-14,width:28,height:28,rx:3,class:'lf-node'});label(svg,x,y+5,g,{'data-tex':g})}
    });
    [0,1].forEach(w=>{
     const what={H:'H',X:'X',Z:'Z',C:'control',T:'target flip'}[col[w]]||'empty';
     const cell=node(svg,'rect',{x:x-22,y:wy(w)-24,width:44,height:48,class:'gq-cell',tabindex:0,role:'button','aria-label':`Circuit ${k}, step ${c+1}, qubit ${w+1}: ${what}`,'data-cell':`${k}${c}${w}`});
     const act=()=>{const v=grid[c][w];grid[c][w]=tool==='E'||v===tool?null:tool;draw(k);stale();box.querySelector(`[data-cell="${k}${c}${w}"]`)?.focus()};
     cell.addEventListener('click',act);cell.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();act()}});
    });
   });
   box.replaceChildren(svg);typesetSvg(svg);
  }
  function compare(){
   const bad=['A','B'].filter(k=>!eds[k].every(valid));
   if(bad.length){result.replaceChildren();math(verdict,`Circuit ${bad.join(' and ')} has a shaded step that is not a gate. A step with controls needs exactly one target: \\(\\oplus\\) for a controlled flip, or \\(Z\\) for controlled-\\(Z\\). A controlled \\(H\\) is not available here.`);lab.dataset.verdict='invalid';return}
   const a=[0,1,2,3].map(i=>run(eds.A,i)),b=[0,1,2,3].map(i=>run(eds.B,i));
   const rowSign=i=>{const m=b[i].findIndex(x=>Math.abs(x)>1e-9),s=a[i][m]/b[i][m];return Math.abs(Math.abs(s)-1)<1e-9&&a[i].every((x,k)=>Math.abs(x-s*b[i][k])<1e-9)?Math.sign(s):0};
   const signs=[0,1,2,3].map(rowSign);
   const rows=[0,1,2,3].map(i=>{const l=i.toString(2).padStart(2,'0'),mark=signs[i]===1?'same':signs[i]===-1?'opposite sign':'different';return `<tr><td>\\(\\ket{${l}}\\)</td><td>\\(${tex(a[i])}\\)</td><td>\\(${tex(b[i])}\\)</td><td>${mark}</td></tr>`}).join('');
   math(result,`<table><tr><th scope="col">Input</th><th scope="col">Circuit A</th><th scope="col">Circuit B</th><th scope="col">Outputs</th></tr>${rows}</table>`);
   let v;
   if(signs.every(s=>s===1)){v='equal';math(verdict,'<strong>A and B are equal.</strong> They agree on every basis input, so by linearity they agree on every state.')}
   else if(signs.every(s=>s===-1)){v='global';math(verdict,'<strong>A and B are equal up to the global sign \\(-1\\).</strong> Every output differs by the same factor, which no measurement can detect unless the circuit is placed under a control.')}
   else if(signs.every(s=>s!==0)){v='relative';math(verdict,'<strong>A and B differ by a relative sign.</strong> Each output matches up to a sign, but the signs are not the same on every input. Applied to a superposition of those inputs, the two circuits give different states.')}
   else{v='different';const i=signs.indexOf(0);math(verdict,`<strong>A and B differ.</strong> On \\(\\ket{${i.toString(2).padStart(2,'0')}}\\) they give different states.`)}
   lab.dataset.verdict=v;
  }
  const _=null;
  const presets={
   hzh:{A:[['H',_],['Z',_],['H',_]],B:[['X',_]],hint:'Three gates on one wire. Which single gate does the same?'},
   cnot2:{A:[['C','T'],['C','T']],B:[],hint:'Two CNOTs in a row. What remains?'},
   xc:{A:[['X',_],['C','T']],B:[['C','T'],['X','X']],hint:'Rebuild A with the CNOT first. Which gates must follow it?'},
   zt:{A:[[_,'Z'],['C','T']],B:[['C','T'],['Z','Z']],hint:'Rebuild A with the CNOT first. Which gates must follow it?'},
   xt:{A:[[_,'X'],['C','T']],B:[['C','T'],[_,'X']],hint:'Does an X on the target change when it moves past the CNOT?'},
   cz:{A:[[_,'H'],['C','T'],[_,'H']],B:[['C','Z']],hint:'Hadamards around the target of a CNOT. Which two-qubit gate is this?'},
   czsym:{A:[['C','Z']],B:[['Z','C']],hint:'Controlled-Z with the control on qubit 1. Build it with the control on qubit 2.'},
   rev:{A:[['H','H'],['C','T'],['H','H']],B:[['T','C']],hint:'Hadamards on both qubits around a CNOT. Which single gate is this?'},
   xcz:{A:[['X',_],['C','Z']],B:[['C','Z'],['X','Z']],hint:'Rebuild A with the controlled-Z first. Which gates must follow it?'},
   zxz:{A:[['Z',_],['X',_],['Z',_]],B:[['X',_]],hint:'Three gates on one wire, equal to one gate up to a sign. Which gate, and which sign?'}
  };
  const load=(k,cols)=>{eds[k]=blank();cols.forEach((col,c)=>eds[k][c]=[...col]);draw(k)};
  function stale(){showStates();result.replaceChildren();math(verdict,'Predict how A and B compare, then press Compare.');lab.dataset.verdict=''}
  function choose(){const pr=presets[preset.value];load('A',pr.A);load('B',[]);math(lab.querySelector('[data-hint]'),pr.hint);stale()}
  lab.querySelector('[data-compare]').onclick=compare;
  preset.onchange=choose;
  lab.querySelector('[data-reveal]').onclick=()=>{load('B',presets[preset.value].B);showStates();compare()};
  lab.querySelector('[data-copy]').onclick=()=>{eds.B=eds.A.map(c=>[...c]);draw('B');stale()};
  lab.querySelectorAll('[data-clear-editor]').forEach(b=>b.onclick=()=>{eds[b.dataset.clearEditor]=blank();draw(b.dataset.clearEditor);stale()});
  lab.querySelectorAll('[data-tool]').forEach(b=>b.onclick=()=>{tool=b.dataset.tool;lab.querySelectorAll('[data-tool]').forEach(o=>o.setAttribute('aria-pressed',String(o===b)))});
  choose();
 });
})();
