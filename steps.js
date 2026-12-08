// Step strips (.loop): each step with a data-detail opens a short explanation under the strip.
(function () {
  document.querySelectorAll('.loop').forEach(function (list, n) {
    var items = [].slice.call(list.querySelectorAll('li[data-detail]'));
    if (!items.length) return;
    list.classList.add('live');
    var panel = document.createElement('div');
    panel.className = 'loop-detail';
    panel.id = 'loop-detail-' + n;
    panel.setAttribute('aria-live', 'polite');
    // A long list keeps its detail on top, where it stays in view while you click around
    var long = items.length > 8;
    if (long) {
      panel.classList.add('top');
      var head = document.querySelector('.site-head');
      var place = function () { panel.style.top = ((head ? head.offsetHeight : 0) + 8) + 'px'; };
      place();
      window.addEventListener('resize', place);
    }
    list.insertAdjacentElement(long ? 'beforebegin' : 'afterend', panel);
    function show(li) {
      items.forEach(function (x) { x.setAttribute('aria-pressed', x === li ? 'true' : 'false'); });
      panel.innerHTML = '';
      var h = document.createElement('strong');
      h.textContent = li.firstChild.textContent.trim();
      var p = document.createElement('span');
      p.textContent = li.getAttribute('data-detail');
      panel.appendChild(h);
      panel.appendChild(p);
    }
    items.forEach(function (li) {
      li.setAttribute('role', 'button');
      li.setAttribute('tabindex', '0');
      li.setAttribute('aria-controls', panel.id);
      li.addEventListener('click', function () { show(li); });
      li.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); show(li); }
        var i = items.indexOf(li);
        if (e.key === 'ArrowRight' && items[i + 1]) { items[i + 1].focus(); show(items[i + 1]); }
        if (e.key === 'ArrowLeft' && items[i - 1]) { items[i - 1].focus(); show(items[i - 1]); }
      });
    });
    show(items[0]);
  });
})();
