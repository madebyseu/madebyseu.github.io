// SEU Studios: language switch (TR/EN) and gentle reveal on scroll.
(function () {
  var root = document.documentElement;
  root.classList.add('js');

  function setLang(lang, save) {
    root.classList.toggle('en', lang === 'en');
    root.lang = lang;
    document.querySelectorAll('[data-set-lang]').forEach(function (b) {
      b.setAttribute('aria-pressed', String(b.getAttribute('data-set-lang') === lang));
    });
    var t = document.querySelector('meta[name="title-' + lang + '"]');
    if (t) document.title = t.content;
    if (save) { try { localStorage.setItem('seu-lang', lang); } catch (e) {} }
  }

  var saved = null;
  try { saved = localStorage.getItem('seu-lang'); } catch (e) {}
  var query = new URLSearchParams(location.search).get('lang');
  var start = query || saved || ((navigator.language || 'tr').toLowerCase().indexOf('tr') === 0 ? 'tr' : 'en');
  setLang(start === 'en' ? 'en' : 'tr', false);

  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-set-lang]');
    if (b) setLang(b.getAttribute('data-set-lang'), true);
  });

  var items = document.querySelectorAll('.rv');
  if (!('IntersectionObserver' in window)) { items.forEach(function (el) { el.classList.add('in'); }); return; }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } });
  }, { rootMargin: '0px 0px -8% 0px' });
  items.forEach(function (el) { io.observe(el); });
})();
