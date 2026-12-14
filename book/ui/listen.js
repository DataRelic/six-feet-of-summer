/* The same performance clock drives the cursor, the photograph and both stereo stems. */
(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const {sections,rate,fps,peaks,time,violin,bass,tea}=window.summerMusic;
  const plates=window.summerPlates, sound=window.summerSound;
  const play=$('play-audio'), loop=$('loop-passage'), cue=$('cue'), seek=$('seek'), state=$('audio-state');
  const modes=[...document.querySelectorAll('[data-mix]')];
  const starts=sections.map(s=>s.start/fps);
  const finish=sections.at(-1).end/fps;
  const stopAt=i=>sections[i].end/fps;
  const passage=t=>Math.max(0,starts.findLastIndex(s=>s<=t));
  const clock=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0');
  const bars=time.filter((_,i)=>i%12===0);
  const pitch=n=>['C','C♯','D','E♭','E','F','F♯','G','A♭','A','B♭','B'][n%12]+(Math.floor(n/12)-1);
  const markEnd=time.at(-1)+.16;
  const gold='#edc570', aqua='#93d0c2', ink='#10342f', warm='#fff2cc';
  let selected=-1, image, position=0, mix='mix', looping=false;
  let ctx, gains, recording, playing=false, running=false, epoch=0, animation, base, origin, end;
  const voices=new Set();
  const status=sound.hasMixer?state.textContent:'16 passages · Stereo listening copies · 48 kHz';
  state.textContent=status;
  function rect(canvas) {
    const {clientWidth:w,clientHeight:h}=canvas;
    const scale=Math.min(devicePixelRatio||1,2.5);
    const W=Math.round(w*scale),H=Math.round(h*scale);
    if (canvas.width!==W || canvas.height!==H) {canvas.width=W;canvas.height=H;}
    const pen=canvas.getContext('2d');
    pen.setTransform(scale,0,0,scale,0,0);
    pen.clearRect(0,0,w,h);
    return {pen,w,h};
  }
  function waveform(t) {
    const {pen,w,h}=rect($('waveform'));
    const middle=h/2, step=w/finish, x=t*step;
    pen.fillStyle='#23463f';
    pen.fillRect(starts[selected]*step,0,(stopAt(selected)-starts[selected])*step,h);
    peaks.forEach((values,i)=>{
      const mute=(mix==='rain'&&!i)||(mix==='strings'&&i);
      const dx=w/values.length;
      pen.fillStyle=i?aqua:gold;
      for(let j=0;j<values.length;j++) {
        pen.globalAlpha=mute?.15:(j*dx<x?1:.61);
        pen.fillRect(j*dx,middle,Math.max(1,dx),Math.max(1,values[j]*middle/260)*(i?1:-1));
      }
    });
    pen.globalAlpha=1;
    pen.fillStyle=warm;
    pen.fillRect(Math.min(w-2,x),0,2,h);
  }
  function chart(t) {
    const {pen,w,h}=rect($('score'));
    const scale=Math.max(64, w/9.5), middle=w*.4;
    const at=s=>middle+(s-t)*scale, y=n=>h*.72-((n-54)/40)*h*.64;
    pen.font='13px Source, sans-serif';
    for(let n=55;n<=91;n+=12){
      pen.fillStyle='#fbf4cc16';pen.fillRect(0,y(n),w,1);
    }
    pen.fillStyle='#abc9bc44';pen.fillRect(0,h*.81,w,1);
    for(let i=0;i<time.length;i++){
      const x=at(time[i]);
      if(x<-36) continue;
      if(x>w+2) break;
      const next=at(time[i+1]||markEnd);
      if(i%12===0){
        pen.fillStyle='#abc9bc4a';pen.fillRect(x,0,1,h);
        pen.fillStyle='#b8cec4';
        if(x>=0 && x<w-27)pen.fillText(i/12+1,x+4,15);
      }
      if(violin[i]){
        pen.fillStyle=time[i]<=t && (time[i+1]||markEnd)>t ? warm : gold;
        pen.fillRect(x,y(violin[i]),Math.max(2,next-x-1),4);
      }
      if(bass[i]){pen.fillStyle=aqua;pen.fillRect(x,h*.86,3,h*.11);}
    }
    // The unscored parts show the real garden waveform and the four notes on the cup.
    pen.fillStyle='#84b5a7a1';
    for(let i=0;i<peaks[1].length;i++){
      const s=i/8, x=at(s);
      if(x<-scale/8 || x>w || (s>=time[0] && s<markEnd)) continue;
      const length=peaks[1][i]*h/750;
      pen.fillRect(x,h*.53-length, Math.max(1,scale/8-1),length*2);
    }
    tea.forEach(([s,n])=>{
      pen.fillStyle=(t>=s && t<s+.35)?warm:gold;
      pen.fillRect(at(s),y(n+24),scale*.24,5);
      pen.fillText(pitch(n+24),at(s),y(n+24)-6);
    });
    pen.fillStyle=gold;pen.fillRect(middle,0,1.5,h);
    const slot=time.findLastIndex(s=>s<=t);
    let bar, note;
    if(slot<0 || t>=markEnd){
      bar=slot<0?'Before the first entry':'After the last bar';
      const drop=tea.find(([s])=>s<=t && s+.5>t);
      note=drop?'Bubble · '+pitch(drop[1]+24):t<8.83 || t>=166?'Garden alone':'Room sound';
    } else {
      bar='Bar '+(Math.floor(slot/12)+1)+' / 130';
      note=(violin[slot]?'Violin · '+pitch(violin[slot]):'Rest')+(bass[slot]?'   /   Bass':'');
    }
    if($('bar-no').textContent!==bar)$('bar-no').textContent=bar;
    if($('pitch').textContent!==note)$('pitch').textContent=note;
  }
  function draw(t) {
    position=Math.max(0,Math.min(finish,t));
    const next=passage(position);
    if (next!==selected){
      selected=next;
      cue.selectedIndex=next;
      $('listening-note').textContent=sections[next].note;
      $('rewind').disabled=next===0;
      $('forward').disabled=next===sections.length-1;
      document.title=sections[next].title+' · Listening room · Six Feet of Summer';
    }
    const plate=plates.findLast(p=>p.first-1<=position*fps+.00001);
    if(plate!==image) {
      image=plate;
      $('cue-photo').src='../camera/'+plate.slug+'.webp';
      $('cue-photo').alt=plate.alt;
      $('cue-caption').href='../camera-book/index.html#'+plate.slug;
      $('cue-caption').textContent=String(plate.number).padStart(2,'0')+' · '+plate.title+' ↗';
    }
    $('prior-bar').disabled=position<=bars[0];
    $('next-bar').disabled=position>=bars.at(-1);
    const label=clock(position);
    if($('time').value!==label) {
      $('time').value=label;
      seek.setAttribute('aria-valuetext',label+' of 3:00');
    }
    seek.value=position;
    waveform(position);
    chart(position);
  }
  function mixTo(value) {
    const changed=value!==mix;
    mix=value;
    modes.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mix===value)));
    if(gains) gains.forEach((node,i)=>{
      const on=(mix==='mix'||(i?mix==='rain':mix==='strings'))?1:0;
      node.gain.setTargetAtTime(on,ctx.currentTime,.008);
    });
    $('mix-tip').textContent=({mix:'Change tracks while the passage plays.',rain:'Garden only. The gold line still follows the violin.',strings:'Orchestra only. The first attack is at 0:10.'})[mix];
    waveform(position);
    if(recording && changed)start(current());
  }
  function stop() {
    epoch++;
    playing=running=false;
    cancelAnimationFrame(animation);
    voices.forEach(v=>{v.onended=null;v.stop();v.disconnect();});
    voices.clear();
    sound.unload(recording);
    recording=null;
    play.textContent='Play';
    play.setAttribute('aria-pressed','false');
    state.textContent=status;
  }
  function current() {
    if (!running) return position;
    if (recording) return recording.currentTime;
    const elapsed=Math.max(0,ctx.currentTime-origin);
    if (!looping) return Math.min(base+elapsed,end);
    const first=starts[selected];
    return first+(base-first+elapsed)%(end-first);
  }
  function pause(){const at=current();stop();draw(at);}
  function tick(){
    if(!running) return;
    if(recording && looping && recording.currentTime>=end){
      recording.currentTime=starts[selected];
    }
    draw(current());
    animation=requestAnimationFrame(tick);
  }
  function read(i){
    const part=sections[i];
    return sound.pair(i,(part.end-part.start)*rate/fps);
  }
  function launch(i,tracks,when,offset,token) {
    end=stopAt(i);
    const last=i===sections.length-1;
    const group=tracks.map((buffer,k)=>{
      const voice=ctx.createBufferSource();
      voice.buffer=buffer;
      voice.connect(gains[k]);
      voice.loop=looping;
      voice.start(when,offset);
      voices.add(voice);
      return voice;
    });
    if(looping) return;
    // Decode one passage ahead and schedule both voices on the same audio clock.
    // If the network falls behind, hold at the exact cut and restart there.
    const boundary=origin+stopAt(i)-base;
    let queueFollowing;
    group[0].onended=()=>{
      group.forEach(v=>{voices.delete(v);v.disconnect();});
      if (token!==epoch) return;
      if(queueFollowing){queueFollowing();return;}
      if(last){stop();draw(finish);}
      else start(starts[i+1]);
    };
    return () => {
      if (last || token!==epoch) return;
      read(i+1).then(next=>{
        if(token!==epoch || ctx.currentTime+.012>=boundary) return;
        queueFollowing=launch(i+1,next,boundary,0,token);
      }).catch(()=>{}); // Retry at the cut and report the error if the retry also fails.
    };
  }
  async function start(at) {
    stop();
    if(at>=finish)at=looping?starts[selected]:0;
    draw(at);
    const token=epoch, i=selected;
    playing=true;
    play.textContent='Pause';
    play.setAttribute('aria-pressed','true');
    state.textContent=sound.hasMixer?'Opening the two tracks…':'Opening the listening copy…';
    try {
      if(!sound.hasMixer) {
        end=stopAt(i);
        const track=sound.recording(mix);
        recording=track;
        track.onended=()=>{
          if (epoch!==token)return;
          if (looping)start(starts[i]);
          else {stop();draw(finish);}
        };
        track.currentTime=at;
        await track.play();
        if (epoch!==token)return;
        running=true;
        state.textContent=status;
        tick();
        return;
      }
      if(!ctx){
        ctx=sound.audio();
        gains=[0,1].map(k=>{
          const g=ctx.createGain();
          g.connect(ctx.destination);
          g.gain.value=mix==='mix'||(k?mix==='rain':mix==='strings')?1:0;
          return g;
        });
      }
      await ctx.resume();
      const buffers=await read(i);
      if(token!==epoch)return;
      origin=ctx.currentTime+.04;
      base=at;
      const queueNext=launch(i,buffers,origin,at-starts[i],token);
      queueNext?.();
      running=true;
      state.textContent=status;
      tick();
    } catch(e) {
      if(token!==epoch)return;
      stop();
      state.textContent='This audio could not be opened. Try the standalone listening copies below.';
    }
  }
  function go(t,hash) {
    if(hash) history.replaceState(null,'','#'+hash);
    if (playing) start(t); else draw(t);
  }
  function choose(i){if(sections[i])go(starts[i],sections[i].slug);}
  function fromHash(){
    const h=location.hash.slice(1), i=sections.findIndex(s=>s.slug===h);
    if(i>=0){go(starts[i]);return;}
    if(/^frame-\d+$/.test(h)){
      const f=Number(h.slice(6));
      if (f>=1 && f<=finish*fps){go((f-1)/fps);return;}
    }
    go(0);
  }
  $('rewind').onclick=()=>choose(selected-1);
  $('forward').onclick=()=>choose(selected+1);
  cue.onchange=()=>choose(cue.selectedIndex);
  $('prior-bar').onclick=()=>go(bars.findLast(t=>t<position-.04)??bars[0]);
  $('next-bar').onclick=()=>go(bars.find(t=>t>position+.04)??bars.at(-1));
  modes.forEach(b=>b.onclick=()=>mixTo(b.dataset.mix));
  loop.onclick=()=>{
    const at=current();
    looping=!looping;
    loop.setAttribute('aria-pressed',String(looping));
    if (playing) start(at);
  };
  let restart=false;
  seek.oninput=()=>{
    if(playing){restart=true;stop();}
    draw(Number(seek.value));
  };
  seek.onchange=()=>{
    if(restart) start(position);
    restart=false;
  };
  play.onclick=()=>playing?pause():start(position);
  const quiet=()=>{restart=false;if(playing)pause();};
  document.addEventListener('summer:quiet',quiet);
  window.addEventListener('pagehide',quiet);
  window.addEventListener('hashchange',fromHash);
  window.addEventListener('resize',()=>draw(position));
  fromHash();
})();
