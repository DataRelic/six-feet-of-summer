(() => {
  const book=document.querySelector('.story-pages');
  const pages=[...book.querySelectorAll('figure')];
  const links=[...document.querySelectorAll('.page-positions a')];
  const arrows=[document.getElementById('page-back'),document.getElementById('page-next')];
  const counter=document.querySelector('.figure-no');
  let index=0;
  function open() {
    index=Math.max(0,pages.findIndex(p=>'#'+p.id===location.hash));
    pages.forEach((p,i)=>{
      p.hidden=i!==index;
      if (i===index) links[i].setAttribute('aria-current','page');
      else links[i].removeAttribute('aria-current');
    });
    counter.textContent=(index+1)+' / '+pages.length;
    counter.setAttribute('aria-label','Picture '+(index+1)+' of '+pages.length);
    arrows[0].disabled=index===0;
    arrows[1].disabled=index===pages.length-1;
    pages[index].querySelector('img').loading='eager';
    if (pages[index+1]) pages[index+1].querySelector('img').loading='eager';
  }
  function turn(i) {
    if (!pages[i]) return;
    history.replaceState(null,'','#'+pages[i].id);
    open();
  }
  links.forEach((a,i)=>a.addEventListener('click',e=>{
    if (e.ctrlKey||e.metaKey||e.shiftKey) return;
    e.preventDefault();
    turn(i);
  }));
  arrows[0].onclick=()=>turn(index-1);
  arrows[1].onclick=()=>turn(index+1);
  window.addEventListener('keydown',e=>{
    if (document.querySelector('dialog[open]')||e.metaKey||e.ctrlKey||e.altKey) return;
    const d={ArrowLeft:-1,ArrowRight:1}[e.key];
    if (d) {e.preventDefault();turn(index+d);}
  });
  let start;
  book.addEventListener('touchstart',e=>{
    start=e.touches.length===1?e.touches[0]:null;
  },{passive:true});
  book.addEventListener('touchend',e=>{
    if(!start) return;
    const x=start.clientX-e.changedTouches[0].clientX;
    const y=start.clientY-e.changedTouches[0].clientY;
    if(Math.abs(x)>Math.max(35,Math.abs(y)*1.5)) turn(index+Math.sign(x));
    start=null;
  },{passive:true});
  window.addEventListener('hashchange',open);
  open();
  document.querySelector('.story-nav').hidden=false;
})();
