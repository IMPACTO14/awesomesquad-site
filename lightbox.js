// Screenshot viewer for any page with a .gallery: tap a picture to open it
// full size; close with the ✕, a tap outside the picture, Esc, or the phone's
// back button/gesture. Arrows (or a swipe) step through the page's pictures.
(function () {
  const items = [...document.querySelectorAll('.gallery a')];
  if (!items.length) return;
  let lb = document.getElementById('lb');
  if (!lb) {
    lb = document.createElement('div');
    lb.className = 'lightbox';
    lb.id = 'lb';
    lb.setAttribute('role', 'dialog');
    lb.setAttribute('aria-modal', 'true');
    lb.innerHTML = '<button aria-label="Close">✕</button><img alt=""><p></p>';
    document.body.appendChild(lb);
  }
  const img = lb.querySelector('img'), cap = lb.querySelector('p'), btn = lb.querySelector('button');
  let cur = 0, pushed = false;

  function show(i) {
    cur = (i + items.length) % items.length;
    img.src = items[cur].href;
    cap.textContent = items[cur].dataset.cap || '';
    if (!lb.classList.contains('open')) {
      lb.classList.add('open');
      document.body.style.overflow = 'hidden';
      // So the phone's back button closes the picture instead of leaving the page.
      history.pushState({ lightbox: true }, '');
      pushed = true;
    }
  }
  function hide() {
    lb.classList.remove('open');
    document.body.style.overflow = '';
  }
  function close() {
    if (!lb.classList.contains('open')) return;
    if (pushed) { pushed = false; history.back(); } // popstate hides it
    else hide();
  }

  items.forEach((a, i) => a.addEventListener('click', e => { e.preventDefault(); show(i); }));
  btn.addEventListener('click', e => { e.stopPropagation(); close(); });
  lb.addEventListener('click', e => { if (e.target !== img) close(); });
  window.addEventListener('popstate', () => { pushed = false; hide(); });
  document.addEventListener('keydown', e => {
    if (!lb.classList.contains('open')) return;
    if (e.key === 'Escape') close();
    if (e.key === 'ArrowRight') show(cur + 1);
    if (e.key === 'ArrowLeft') show(cur - 1);
  });
  // Swipe left/right on the picture to step through.
  let x0 = null;
  img.addEventListener('touchstart', e => { x0 = e.touches[0].clientX; }, { passive: true });
  img.addEventListener('touchend', e => {
    if (x0 === null) return;
    const dx = e.changedTouches[0].clientX - x0;
    x0 = null;
    if (Math.abs(dx) > 50) show(cur + (dx < 0 ? 1 : -1));
  });
})();
