/* The local screening print has an intra frame at every cut. Video, frames and scrubber
   refer to the same one-based edit list. */
(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const separate = document.body.hasAttribute('data-stream');
  const shots=window.summerPlates;
  const lightTable=document.querySelector('.light-table');
  const pickers=[...document.querySelectorAll('.light-table a,#all-shots a')];
  const faces=[...document.querySelectorAll('[data-split]')];
  const proof=$('camera-proof');
  const slider=proof.querySelector('input');
  const grid=$('all-shots');
  const gridToggle=$('grid-toggle');
  const strip=$('frame-strip');
  const play=$('loop');
  const sound=$('sound');
  const pause=$('pause-loop');
  const range=$('frame');
  const instruction=$('instruction');
  const fmt=n=>String(n).padStart(2,'0');
  const code=n=>[Math.floor((n-1)/1440),Math.floor((n-1)/24)%60,(n-1)%24].map(fmt).join(':');
  const label=(target,value)=>$(target).textContent=value;
  let shot,index,video,raf=0,frameId=0;
  let silent=true;
  function setGrid(open) {
    grid.hidden=!open;
    gridToggle.setAttribute('aria-expanded',String(open));
    gridToggle.textContent=open?'Close index':'Shot index';
  }
  gridToggle.onclick=()=>setGrid(grid.hidden);
  function changeSplit() {
    const v=Number(slider.value);
    faces.forEach((b,i)=>b.setAttribute('aria-pressed',String([v===100,v>0&&v<100,v===0][i])));
    const model=v===100;
    $('full-frame').href=(model ? $('model') : $('original')).src;
    $('full-frame').dataset.alt=(model ? $('model') : $('original')).alt;
    instruction.textContent='Drag across the picture to reveal the set.';
  }
  slider.addEventListener('input',changeSplit);
  function stopLoop() {
    if (video) {
      video.pause();
      cancelAnimationFrame(raf);
      if (video.cancelVideoFrameCallback) video.cancelVideoFrameCallback(frameId);
      const old=video;
      video=null;
      old.removeAttribute('src');
      old.load();
      old.remove();
    }
    proof.hidden=false;
    strip.hidden=sound.hidden=$('loop-stage').hidden=true;
    play.setAttribute('aria-pressed','false');
    play.textContent='Loop shot';
    changeSplit();
  }
  function setFrame(f) {
    range.value=String(f);
    $('at-frame').value=String(f).padStart(5,'0');
    range.setAttribute('aria-valuetext','Frame '+f);
  }
  function firstFrame() {return separate?shot.first:1;}
  function frameTime(n) {return (n-firstFrame()+.15)/24;}
  function seek(f) {
    f=Math.max(shot.first,Math.min(f,shot.last));
    setFrame(f);
    video.currentTime=frameTime(f);
  }
  function watch(m) {
    if (video!==m) return;
    const paint=t=>{
      if (video!==m||m.seeking||m.paused) return;
      const f=firstFrame()+Math.floor(t*24+.001);
      if (!separate && f>=shot.last) {
        setFrame(shot.last);
        m.currentTime=(shot.first-1)/24;
      } else if (f>=shot.first) setFrame(Math.min(shot.last,f));
    };
    if (m.requestVideoFrameCallback) {
      const next=(_,meta)=>{
        if (video!==m) return;
        paint(meta.mediaTime);
        frameId=m.requestVideoFrameCallback(next);
      };
      frameId=m.requestVideoFrameCallback(next);
    } else {
      const next=()=>{
        if(video!==m) return;
        paint(m.currentTime);
        raf=requestAnimationFrame(next);
      };
      next();
    }
  }
  function resume() {
    const m=video;
    if(!m) return;
    m.play().catch(err=>{
      if(video===m&&err.name!=='AbortError'){
        pause.textContent='Play';
        instruction.textContent='Press Play to start this take.';
      }
    });
  }
  function quiet() {
    if(!video) return;
    video.pause();
    pause.textContent='Play';
  }
  function startLoop() {
    const m=document.createElement('video');
    video=m;
    m.playsInline=true;
    m.loop=separate;
    m.muted=silent;
    m.setAttribute('aria-label','Loop of '+shot.title);
    m.poster=$('original').src;
    m.preload='metadata';
    proof.hidden=true;
    strip.hidden=sound.hidden=$('loop-stage').hidden=false;
    play.setAttribute('aria-pressed','true');
    play.textContent='Show still';
    pause.textContent='Pause';
    instruction.textContent='Step through the take one frame at a time.';
    faces.forEach(b=>b.setAttribute('aria-pressed','false'));
    range.min=shot.first;
    range.max=shot.last;
    setFrame(shot.first);
    m.onended=()=>{ if(video===m){seek(shot.first);resume();} };
    m.onerror=()=>{
      if(video!==m) return;
      stopLoop();
      instruction.textContent='The local print is unavailable. Use the stills or open the film on YouTube.';
    };
    m.onplay=()=>pause.textContent='Pause';
    if(!separate)m.onloadedmetadata=()=>{
      if(video===m && Math.abs(m.currentTime-(shot.first-1)/24)>.12) m.currentTime=(shot.first-1)/24;
    };
    m.src=separate?'../cuts/'+shot.slug+'.mp4':'../media/SixFeetOfSummer.mp4';
    $('loop-stage').append(m);
    if(!separate)m.currentTime=(shot.first-1)/24;
    watch(m);
    resume();
  }
  play.onclick=()=>video?stopLoop():startLoop();
  sound.onclick=()=>{
    silent=!silent;
    if(video) video.muted=silent;
    sound.setAttribute('aria-pressed',String(!silent));
    sound.textContent=silent?'Sound off':'Sound on';
  };
  pause.onclick=()=>{if(video?.paused)resume();else quiet();};
  for(const [id,dir] of [['frame-back',-1],['frame-next',1]]){
    $(id).onclick=()=>{quiet();seek(Number(range.value)+dir);};
  }
  range.oninput=()=>{quiet();seek(Number(range.value));};
  for(const b of faces)b.onclick=()=>{
    stopLoop();
    slider.value=b.dataset.split;
    slider.dispatchEvent(new Event('input'));
  };
  function choose(i,update=true) {
    if(!shots[i]) return;
    if (video) stopLoop();
    shot=shots[i];
    index=i;
    if(update) history.replaceState(null,'','#'+shot.slug);
    $('original').src='../camera/'+shot.slug+'.webp';
    $('original').alt=shot.alt;
    $('model').src='../camera/'+shot.slug+'-model.webp';
    $('model').alt='Matte study of the same frame. '+shot.alt;
    changeSplit();
    setGrid(false);
    label('position',fmt(i+1)+' / '+shots.length);
    label('shot-count','Shot '+fmt(i+1)+'   /   '+shot.duration.toFixed(2)+' s');
    label('shot-title',shot.title);
    label('shot-note',shot.note);
    label('objects',shot.objects.toLocaleString('en-GB')+' objects · '+shot.actions.toLocaleString('en-GB')+' actions · '+shot.materials+' materials');
    const values=[['Frame',String(shot.frame).padStart(5,'0')],['Timecode',code(shot.frame)],
      ['Lens',shot.lens.toFixed(1)+' mm'],['Aperture','ƒ/'+shot.aperture.toFixed(1)],
      ['Focus',shot.focus.toFixed(2)+' mm'],['Music',shot.bar===null?'After the music':shot.bar?'Bar '+shot.bar:'Before entry']];
    $('shot-facts').replaceChildren(...values.map(([key,val])=>{
      const d=document.createElement('div'),dt=document.createElement('dt'),dd=document.createElement('dd');
      dt.textContent=key;dd.textContent=val;d.append(dt,dd);return d;
    }));
    $('listen-cue').href='../listen/index.html#frame-'+shot.frame;
    const second=Math.floor((shot.first-1)/24);
    $('screen-shot').dataset.at=String(second);
    $('screen-shot').href=$('external').href.split('?')[0]+'?t='+second;
    label('shot-start',Math.floor(second/60)+':'+fmt(second%60));
    $('set-file').hidden=!['jewel','lanterns','eclipse'].includes(shot.slug);
    if(!$('set-file').hidden) $('set-file').href='../sets/'+shot.slug+'.blend';
    $('prev').disabled=i===0;
    $('next').disabled=i===shots.length-1;
    for(const a of pickers){
      if (a.hash==='#'+shot.slug) a.setAttribute('aria-current','page');
      else a.removeAttribute('aria-current');
    }
    const picked=lightTable.querySelector('[aria-current]');
    lightTable.scrollLeft=picked.offsetLeft-lightTable.offsetLeft-(lightTable.clientWidth-picked.offsetWidth)/2;
    document.title=shot.title+' · Camera book · Six Feet of Summer';
  }
  function fromHash(){choose(Math.max(0,shots.findIndex(s=>'#'+s.slug===location.hash)),false);}
  for(const a of pickers) a.onclick=e=>{
    if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
    e.preventDefault();
    const inGrid=grid.contains(a);
    choose(shots.findIndex(s=>'#'+s.slug===a.hash));
    if (inGrid) {gridToggle.focus({preventScroll:true});gridToggle.scrollIntoView({block:'nearest'});}
  };
  $('prev').onclick=()=>choose(index-1);
  $('next').onclick=()=>choose(index+1);
  window.addEventListener('hashchange',fromHash);
  window.addEventListener('pagehide',stopLoop);
  window.addEventListener('keydown',e=>{
    if(document.querySelector('dialog[open]')||e.target.matches('input,select')||e.altKey||e.ctrlKey||e.metaKey) return;
    if(e.key==='Escape'&&!grid.hidden) {setGrid(false);gridToggle.focus();}
    const delta={ArrowLeft:-1,ArrowRight:1}[e.key];
    if (delta) {e.preventDefault();choose(index+delta);}
  });
  document.addEventListener('summer:quiet',quiet);
  fromHash();
})();
