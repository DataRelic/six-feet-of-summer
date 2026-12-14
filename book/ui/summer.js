/* The cover, watch page and archive all enter the same projection room. */
(() => {
  'use strict';
  const $ = (s, root = document) => root.querySelector(s);
  const all = (s, root = document) => [...root.querySelectorAll(s)];
  const root = document.body.dataset.root;
  const id = document.body.dataset.video;
  const offline = location.protocol === 'file:';
  const ordinaryClick = e => !(e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button > 0 || e.defaultPrevented);
  document.documentElement.classList.add('js');

  const trigger = $('.menu-trigger');
  const menu = $('#navigation');
  const setMenu = (show) => {
    trigger.setAttribute('aria-expanded', String(show));
    menu.classList.toggle('shown', show);
  };
  trigger.hidden = false;
  trigger.onclick = () => setMenu(!menu.classList.contains('shown'));
  document.addEventListener('click', e => {
    if (!trigger.contains(e.target)) setMenu(false);
  });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && menu.classList.contains('shown')) {
      setMenu(false);
      trigger.focus();
    }
  });
  $('.mast').addEventListener('focusout', e => {
    if (e.relatedTarget && !$('.mast').contains(e.relatedTarget)) setMenu(false);
  });
  const small = matchMedia('(max-width:960px)');
  const register = $('.register details');
  const adjust = () => {
    setMenu(false);
    if (register) register.open = !small.matches;
  };
  small.addEventListener('change', adjust);
  adjust();
  if (register) {
    const links = all('nav a', register);
    const article = links.map(link => $(link.hash));
    const line = $('.read-line');
    let previous = -1;
    const onRead = () => {
      const height = document.documentElement.scrollHeight - innerHeight;
      line.style.transform = 'scaleX(' + Math.min(1, Math.max(0, scrollY / Math.max(height, 1))) + ')';
      const i = article.findLastIndex(n => n.getBoundingClientRect().top < innerHeight * .36);
      if (previous !== i) {
        links[previous]?.removeAttribute('aria-current');
        links[i]?.setAttribute('aria-current', 'location');
        previous = i;
        if (!small.matches && i >= 0) {
          const aside = $('.register');
          const dy = links[i].getBoundingClientRect().top - aside.getBoundingClientRect().top;
          if (dy > aside.clientHeight - 48 || dy < 0) aside.scrollTop += dy - aside.clientHeight*.38;
        }
      }
    };
    register.onclick = e => { if (small.matches && e.target.closest('a')) register.open = false; };
    window.addEventListener('scroll', onRead, {passive:true});
    window.addEventListener('resize', onRead);
    onRead();
  }

  for (const box of all('.comparison')) {
    const slider = $('input',box);
    const set = () => {
      box.style.setProperty('--split', slider.value+'%');
      box.classList.toggle('limit', ['0','100'].includes(slider.value));
      slider.setAttribute('aria-valuetext', slider.value+'% '+(box.closest('#camera-proof') ? 'model' : 'first test'));
    };
    slider.addEventListener('input', set);
    set();
  }

  const dialog = $('#theatre');
  const screen = $('#screen');
  const swap = $('#switch');
  const external = $('#external');
  const captions = $('#captions');
  const note = $('#screen-note');
  const fullFilm = external.href;
  let current = '', vtt = '', at = 0;
  function clear() {
    const video = $('video', screen);
    if (video) {
      video.pause();
      video.removeAttribute('src');
      video.load();
    }
    screen.replaceChildren();
    screen.removeAttribute('data-source');
    if (vtt) {
      URL.revokeObjectURL(vtt);
      vtt = '';
    }
  }

  function show(player) {
    clear();
    const main = current === 'feature';
    const name = main ? 'SixFeetOfSummer' : current;
    captions.href = root+'media/'+name+'.en.vtt';
    swap.hidden = !main || offline;
    swap.textContent = player === 'youtube' ? 'Play MP4' : 'Use YouTube';
    external.hidden = !main;
    external.href = fullFilm + (at ? '?t='+at : '');
    screen.dataset.source = player;
    if (player === 'youtube') {
      const frame = document.createElement('iframe');
      frame.title = 'Six Feet of Summer by Astra on YouTube';
      frame.allow = 'autoplay; encrypted-media; fullscreen; picture-in-picture; web-share';
      frame.allowFullscreen = true;
      frame.referrerPolicy = 'strict-origin-when-cross-origin';
      frame.src = 'https://www.youtube-nocookie.com/embed/'+id+'?autoplay=1&playsinline=1&rel=0'+(at ? '&start='+at : '');
      screen.append(frame);
      note.textContent = 'Choose CC for captions. If the player is blocked, choose Play MP4.';
    } else {
      const video = document.createElement('video');
      video.controls = true;
      video.playsInline = true;
      video.setAttribute('aria-label', $('#screen-name').textContent);
      const track = document.createElement('track');
      track.kind = 'captions';
      track.label = 'English · sounds and music';
      track.srclang = 'en';
      if (offline) {
        vtt = URL.createObjectURL(new Blob([window.summerCaptions[name]], {type:'text/vtt'}));
      }
      track.src = vtt || captions.href;
      video.append(track);
      video.src = root+'media/'+name+'.mp4';
      video.addEventListener('error', () => {
        note.textContent = 'This browser cannot play the file. Open the MP4 in a media player.';
        const file = document.createElement('a');
        file.href = root+'media/'+name+'.mp4';
        file.textContent = ' Save MP4';
        file.download = name+'.mp4';
        note.append(file);
      });
      screen.append(video);
      if (at) video.currentTime = at;
      note.textContent = 'Select CC for English sound captions.';
      video.play().catch(() => {}); // The native play control remains available.
    }
  }

  all('[data-film]').forEach(link => {
    link.setAttribute('aria-haspopup','dialog');
    link.addEventListener('click', e => {
      if (!ordinaryClick(e)) return;
      e.preventDefault();
      current = link.dataset.film;
      at = Number(link.dataset.at || 0);
      if (current !== 'feature' && !Object.hasOwn(window.summerCaptions,current)) return;
      document.dispatchEvent(new Event('summer:quiet'));
      $('#screen-name').textContent = link.dataset.title || 'Six Feet of Summer';
      show(current === 'feature' && !offline && !link.hasAttribute('data-local') ? 'youtube' : 'mp4');
      dialog.showModal();
    });
  });
  swap.onclick = () => show(screen.dataset.source === 'youtube' ? 'mp4' : 'youtube');
  dialog.addEventListener('close', () => { if (!dialog.open) clear(); });

  const loupe = $('#loupe');
  const pan = $('.loupe-scroll');
  const size = $('#detail-size');
  size.onclick = () => {
    size.textContent = pan.classList.toggle('actual') ? 'Fit picture' : 'Actual size';
    pan.scrollTo((pan.scrollWidth-pan.clientWidth)/2, (pan.scrollHeight-pan.clientHeight)/2);
  };
  for (const a of all('a[data-photo]')) {
    a.setAttribute('aria-haspopup', 'dialog');
    a.addEventListener('click', e => {
      if (!ordinaryClick(e)) return;
      e.preventDefault();
      const img = new Image();
      img.src = a.href;
      img.alt = a.dataset.alt || $('img',a)?.alt || 'Camera study';
      $('#detail-name').textContent = img.alt;
      $('#detail-file').href = a.href;
      pan.classList.remove('actual');
      pan.replaceChildren(img);
      size.textContent = 'Actual size';
      img.onclick = size.onclick;
      loupe.showModal();
    });
  }
  loupe.addEventListener('close', () => pan.replaceChildren());
  for (const d of [loupe,dialog]) {
    $('[data-close]',d).onclick = () => d.close();
    d.addEventListener('click',e => {
      if (e.target !== d) return;
      const r = d.getBoundingClientRect();
      if (e.clientX<r.left || e.clientX>r.right || e.clientY<r.top || e.clientY>r.bottom) d.close();
    });
  }
  function close() {
    if (loupe.open) loupe.close();
    if (dialog.open) dialog.close();
    clear();
  }
  window.addEventListener('pagehide',close);
  window.addEventListener('popstate',close);
})();
