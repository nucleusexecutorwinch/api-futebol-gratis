// Баннеры в слотах .promo-slot. Что показывать — в banners.json рядом с этим файлом.
// Формат banners.json:
// {"geo_endpoint": "https://ipapi.co/json/",            // необязательно; без него страны не проверяются
//  "banners": [{"slot": "in-article", "img": "promo/coinplay-1.webp", "href": "https://...",
//               "alt": "...", "w": 1200, "h": 400, "countries": ["CA", "MX"], "exclude_regions": ["ON", "AB"]}]}
// Пустой список — слоты ничего не показывают.
(function () {
  var slots = document.querySelectorAll('.promo-slot');
  if (!slots.length) return;
  var base = document.currentScript ? document.currentScript.src.replace(/promo\.js.*$/, '') : '';
  fetch(base + 'banners.json', {cache: 'no-cache'}).then(function (r) { return r.json(); }).then(function (cfg) {
    var list = (cfg && cfg.banners) || [];
    if (!list.length) return;
    var geo = cfg.geo_endpoint ? fetch(cfg.geo_endpoint).then(function (r) { return r.json(); }).catch(function () { return null; }) : Promise.resolve(null);
    geo.then(function (g) {
      var cc = g && (g.country_code || g.country), rc = g && (g.region_code || '');
      slots.forEach(function (slot) {
        var b = list.filter(function (x) {
          if (x.slot !== slot.getAttribute('data-slot')) return false;
          if (x.countries && x.countries.length) {
            if (!cc || x.countries.indexOf(cc) < 0) return false;
            if (x.exclude_regions && x.exclude_regions.indexOf(rc) >= 0) return false;
          }
          return true;
        });
        if (!b.length) return;
        b = b[Math.floor(Math.random() * b.length)];
        var a = document.createElement('a');
        a.href = b.href; a.rel = 'sponsored noopener'; a.className = 'promo';
        var img = document.createElement('img');
        img.src = base + b.img; img.alt = b.alt || ''; img.loading = 'lazy';
        if (b.w) img.width = b.w; if (b.h) img.height = b.h;
        a.appendChild(img);
        var note = document.createElement('small');
        note.textContent = '18+ · Gambling involves risk. Play responsibly.';
        slot.appendChild(a); slot.appendChild(note);
      });
    });
  }).catch(function () {});
})();
