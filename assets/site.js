// SEU Studios: small helpers. The site works without JavaScript.
(function () {
  var root = document.documentElement;
  root.classList.add('js');
  var here = root.lang === 'en' ? 'en' : 'tr';

  function store(key, value) { try { localStorage.setItem(key, value); } catch (e) {} }
  function load(key) { try { return localStorage.getItem(key); } catch (e) { return null; } }

  // Old shared links such as /makas/?lang=en go to the English page.
  var asked = new URLSearchParams(location.search).get('lang');
  if (asked === 'en' && here === 'tr') {
    location.replace('/en' + location.pathname + location.hash);
    return;
  }

  // Remember the visitor's choice when they use the TR / EN switch.
  document.addEventListener('click', function (e) {
    var a = e.target.closest('.lang a[hreflang]');
    if (a) store('seu-lang', a.getAttribute('hreflang'));
    var go = e.target.closest('[data-lang-go]');
    if (go) store('seu-lang', go.getAttribute('data-lang-go'));
    if (e.target.closest('[data-lang-close]')) {
      store('seu-lang', here);
      var bar = document.getElementById('lang-bar');
      if (bar) bar.hidden = true;
    }
  });

  // Offer the other language once, only if the browser asks for it and no choice was made yet.
  var bar = document.getElementById('lang-bar');
  var wanted = (navigator.language || 'tr').toLowerCase().indexOf('tr') === 0 ? 'tr' : 'en';
  var saved = load('seu-lang');
  if (bar && !saved && wanted !== here) {
    bar.hidden = false;
    var link = bar.querySelector('a');
    if (link) link.setAttribute('href', (wanted === 'en' ? '/en' : '') + (location.pathname.replace(/^\/en(?=\/|$)/, '') || '/'));
  }

  // The line draws itself once, when the app list comes into view.
  var lists = document.querySelectorAll('.stops');
  if (!('IntersectionObserver' in window)) {
    lists.forEach(function (el) { el.classList.add('in'); });
    return;
  }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) {
      if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); }
    });
  }, { rootMargin: '0px 0px -10% 0px' });
  lists.forEach(function (el) { io.observe(el); });
})();
