/* Grafici degli articoli: una sola resa, cartapesta (SVG nativo di brand).
   CG.barre: barre come placche di cartapesta; CG.trend: linee come nastri di carta. */
(function () {
  var NS = 'http://www.w3.org/2000/svg';
  var INK = 'var(--text,#16333B)', MUT = 'var(--muted,#51666C)', LINE = 'var(--border,#EAE4D6)';
  function el(tag, attrs, parent, style) {
    var e = document.createElementNS(NS, tag);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (style) e.setAttribute('style', style);
    if (parent) parent.appendChild(e);
    return e;
  }
  function txt(parent, x, y, s, cls, anchor, size, fill, weight) {
    var t = el('text', { x: x, y: y, 'class': cls, 'text-anchor': anchor || 'start' }, parent,
      'font-size:' + size + 'px;fill:' + (fill || INK) + (weight ? ';font-weight:' + weight : ''));
    t.textContent = s;
    return t;
  }
  function wobble(seed) { var s = seed; return function () { s = (s * 9301 + 49297) % 233280; return s / 233280 - 0.5; }; }
  function blob(x, y, w, h, rnd, amp) {
    var p = [];
    function seg(x1, y1, x2, y2, n) {
      for (var j = 0; j <= n; j++) {
        var t = j / n;
        p.push([x1 + (x2 - x1) * t + (j && j < n ? rnd() * amp : 0),
                y1 + (y2 - y1) * t + (j && j < n ? rnd() * amp : 0)]);
      }
    }
    seg(x, y, x + w, y, 6); seg(x + w, y, x + w, y + h, 5);
    seg(x + w, y + h, x, y + h, 6); seg(x, y + h, x, y, 5);
    var d = 'M' + p[0][0].toFixed(1) + ',' + p[0][1].toFixed(1);
    for (var i = 1; i < p.length; i++) {
      d += ' Q' + ((p[i - 1][0] + p[i][0]) / 2 + rnd() * amp).toFixed(1) + ',' +
           ((p[i - 1][1] + p[i][1]) / 2 + rnd() * amp).toFixed(1) + ' ' +
           p[i][0].toFixed(1) + ',' + p[i][1].toFixed(1);
    }
    return d + ' Z';
  }
  function defsBase(svg, id) {
    var defs = el('defs', {}, svg);
    [['cgAqua', '#93dde0', '#4FB5BC', '#2f8a90'], ['cgSand', '#dcc9ab', '#C1A58D', '#99765a']].forEach(function (c) {
      var g = el('linearGradient', { id: c[0] + id, x1: 0, y1: 0, x2: 0, y2: 1 }, defs);
      el('stop', { offset: 0, 'stop-color': c[1] }, g);
      el('stop', { offset: 0.55, 'stop-color': c[2] }, g);
      el('stop', { offset: 1, 'stop-color': c[3] }, g);
    });
    var f = el('filter', { id: 'cgGrain' + id, x: '-8%', y: '-8%', width: '116%', height: '116%' }, defs);
    el('feTurbulence', { type: 'fractalNoise', baseFrequency: '0.6', numOctaves: '3', seed: '7', result: 'n' }, f);
    el('feColorMatrix', { 'in': 'n', type: 'matrix', values: '0 0 0 0 0.13  0 0 0 0 0.10  0 0 0 0 0.06  0 0 0 0.5 0', result: 'g' }, f);
    el('feComposite', { operator: 'in', 'in': 'g', in2: 'SourceGraphic', result: 'm' }, f);
    var mg = el('feMerge', {}, f);
    el('feMergeNode', { 'in': 'SourceGraphic' }, mg);
    el('feMergeNode', { 'in': 'm' }, mg);
    return defs;
  }

  /* barre cartapesta (con etichette "ricerca IT" tra virgolette) */
  function barre(target, cfg) {
    var W = 620, rowH = 40, padT = 50, padB = 34, padL = 176, padR = 60;
    var H = padT + padB + cfg.rows.length * rowH;
    var svg = el('svg', { viewBox: '0 0 ' + W + ' ' + H, role: 'img', 'aria-label': cfg.title }, target);
    defsBase(svg, cfg.uid);
    txt(svg, 0, 18, cfg.title, 'cg-title', 'start', 15.5, INK, '700');
    var max = Math.max.apply(null, cfg.rows.map(function (r) { return r.v; }));
    cfg.rows.forEach(function (r, i) {
      var bw = Math.max((r.v / max) * (W - padL - padR), 8);
      var by = padT + i * rowH, bh = rowH - 13;
      var g = el('g', {}, svg);
      el('path', { d: blob(padL + 2, by + 2.6, bw, bh, wobble(i * 17 + 5), 1.5) }, g, 'fill:' + LINE);
      el('path', { d: blob(padL, by, bw, bh, wobble(i * 29 + 3), 1.3), 'stroke-width': '1.1',
        'stroke-linejoin': 'round', filter: 'url(#cgGrain' + cfg.uid + ')' }, g,
        'fill:url(#' + (r.generic ? 'cgSand' : 'cgAqua') + cfg.uid + ');stroke:' + INK);
      el('line', { x1: padL + 4, x2: padL + bw - 4, y1: by + bh / 2, y2: by + bh / 2 + 1.1,
        'stroke-dasharray': '9 6', 'stroke-linecap': 'round' }, g, 'stroke:#ffffff;stroke-opacity:.5;stroke-width:1.4');
      txt(g, padL - 8, by + bh / 2 + 4, r.label, 'cg-lab', 'end', 12.5, MUT);
      txt(g, padL + bw + 7, by + bh / 2 + 4, String(r.v), 'cg-val', 'start', 13, INK, '700');
    });
    txt(svg, 0, H - 8, cfg.src, 'cg-src', 'start', 10, MUT);
  }

  /* trend cartapesta: nastri di carta ondulati */
  function trend(target, cfg) {
    var W = 660, H = 380, padL = 46, padR = 190, padT = 52, padB = 40;
    var svg = el('svg', { viewBox: '0 0 ' + W + ' ' + H, role: 'img', 'aria-label': cfg.title }, target);
    defsBase(svg, cfg.uid);
    var n = cfg.months.length, max = 100;
    var X = function (i) { return padL + (W - padL - padR) * i / (n - 1); };
    var Y = function (v) { return padT + (H - padT - padB) * (1 - v / max); };
    txt(svg, 0, 18, cfg.title, 'cg-title', 'start', 15.5, INK, '700');
    // griglia anni
    cfg.months.forEach(function (m, i) {
      if (!m.endsWith('-01')) return;
      el('line', { x1: X(i), x2: X(i), y1: padT - 8, y2: H - padB }, svg, 'stroke:' + LINE + ';stroke-width:1;stroke-dasharray:1 4');
      txt(svg, X(i), H - padB + 16, m.slice(0, 4), 'cg-lab', 'middle', 10.5, MUT);
    });
    el('line', { x1: padL - 6, x2: W - padR, y1: H - padB, y2: H - padB }, svg, 'stroke:' + INK + ';stroke-opacity:.5;stroke-width:1.4');
    var labs = [];
    cfg.series.forEach(function (s, si) {
      var rnd = wobble(21 + si * 13);
      var pts = s.values.map(function (v, i) { return [X(i), Y(v) + (i ? rnd() * 1.8 : 0)]; });
      var d = 'M' + pts.map(function (p) { return p[0].toFixed(1) + ',' + p[1].toFixed(1); }).join(' L');
      el('path', { d: d, fill: 'none', stroke: INK, 'stroke-width': '8.5', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-opacity': '.92' }, svg);
      el('path', { d: d, fill: 'none', stroke: s.color, 'stroke-width': '5.6', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', filter: 'url(#cgGrain' + cfg.uid + ')' }, svg);
      var last = pts[pts.length - 1];
      el('circle', { cx: last[0], cy: last[1], r: 6.4 }, svg, 'fill:' + s.color + ';stroke:' + INK + ';stroke-width:2');
      labs.push({ x: last[0] + 11, y: last[1], s: s, si: si });
    });
    labs.sort(function (a, b) { return a.y - b.y; });
    for (var li = 1; li < labs.length; li++) {
      if (labs[li].y < labs[li - 1].y + 26) labs[li].y = labs[li - 1].y + 26;
    }
    labs.forEach(function (L) {
      txt(svg, L.x, L.y - 4, L.s.name, 'cg-lab', 'start', 12, INK, '700');
      txt(svg, L.x, L.y + 11, (L.si === 0 ? 'picco ' + L.s.peak[1] + ' ' + fmtM(L.s.peak[0]) : 'oggi ' + L.s.values[L.s.values.length - 1]), 'cg-src', 'start', 10.5, MUT);
    });
    txt(svg, 0, H - 8, cfg.src, 'cg-src', 'start', 10, MUT);
    // asse y: 50 e 100
    [50, 100].forEach(function (v) {
      txt(svg, padL - 10, Y(v) + 3, String(v), 'cg-lab', 'end', 10, MUT);
    });
  }
  function fmtM(ym) { return ym.replace('-', '/'); }

  /* Cinque placche sovrapposte, come strati di cartapesta: una chip numerata, il titolo e la nota. */
  function strati(target, cfg) {
    var W = 620, rowH = 58, padT = 58, padB = 30;
    var n = cfg.layers.length;
    var H = padT + n * rowH + padB;
    var svg = el('svg', { viewBox: '0 0 ' + W + ' ' + H, role: 'img', 'aria-label': cfg.title }, target);
    defsBase(svg, cfg.uid);
    txt(svg, 0, 20, cfg.title, 'cg-title', 'start', 15.5, INK, '700');
    if (cfg.sub) txt(svg, 0, 38, cfg.sub, 'cg-lab', 'start', 11.5, MUT);
    cfg.layers.forEach(function (L, i) {
      var y = padT + i * rowH, h = rowH - 13, cy = y + h / 2;
      var g = el('g', {}, svg);
      el('path', { d: blob(3, y + 3.2, W - 26, h, wobble(i * 17 + 5), 1.6) }, g, 'fill:' + LINE);
      el('path', { d: blob(0, y, W - 28, h, wobble(i * 29 + 3), 1.4), 'stroke-width': '1.1', 'stroke-linejoin': 'round',
        filter: 'url(#cgGrain' + cfg.uid + ')' }, g,
        'fill:url(#' + (i % 2 ? 'cgSand' : 'cgAqua') + cfg.uid + ');stroke:' + INK);
      el('path', { d: 'M14 ' + (y + 10) + ' Q ' + (W / 2) + ' ' + (y + 5.5) + ' ' + (W - 36) + ' ' + (y + 10), fill: 'none' }, g, 'stroke:#fff;stroke-opacity:.45;stroke-width:1.6;stroke-linecap:round');
      el('ellipse', { cx: 36, cy: cy + 1, rx: 17, ry: 14.5 }, g,
        'fill:#F7F1E6;stroke:' + INK + ';stroke-width:1.2');
      txt(g, 36, cy + 5, L.n, 'cg-val', 'middle', 12.5, INK, '700');
      txt(g, 74, cy - 2, L.title, 'cg-title', 'start', 14, '#082028', '700');
      txt(g, 74, cy + 16, L.desc, 'cg-lab', 'start', 11.3, '#12343c');
    });
    if (cfg.src) txt(svg, 0, H - 8, cfg.src, 'cg-src', 'start', 10, MUT);
  }

  var DATA = {"k1-trend": {"type": "trend", "title": "Si cerca il nome dello strumento, non il tema", "src": "Google Trends Italia, gen 2022 - dic 2026, indice medio mensile 0-100 sul periodo", "months": ["2022-01", "2022-02", "2022-03", "2022-04", "2022-05", "2022-06", "2022-07", "2022-08", "2022-09", "2022-10", "2022-11", "2022-12", "2023-01", "2023-02", "2023-03", "2023-04", "2023-05", "2023-06", "2023-07", "2023-08", "2023-09", "2023-10", "2023-11", "2023-12", "2024-01", "2024-02", "2024-03", "2024-04", "2024-05", "2024-06", "2024-07", "2024-08", "2024-09", "2024-10", "2024-11", "2024-12", "2025-01", "2025-02", "2025-03", "2025-04", "2025-05", "2025-06", "2025-07", "2025-08", "2025-09", "2025-10", "2025-11", "2025-12", "2026-01", "2026-02", "2026-03", "2026-04", "2026-05", "2026-06", "2026-07", "2026-08", "2026-09", "2026-10", "2026-11", "2026-12"], "series": [{"name": "chatgpt", "color": "#4FB5BC", "values": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.4, 6.0, 6.2, 9.5, 12.0, 19.5, 17.0, 11.2, 7.2, 11.8, 15.5, 17.2, 17.4, 17.2, 18.2, 19.2, 17.0, 21.5, 22.2, 15.2, 13.6, 23.5, 37.2, 48.0, 51.2, 59.0, 62.8, 63.8, 73.8, 80.4, 79.8, 66.8, 58.0, 78.2, 93.5, 97.0, 79.5, 83.0, 81.8, 87.5, 83.8, 86.6, 77.2, 67.8, 56.8, 62.2, 73.8, 76.2, 56.8], "peak": ["2025-11", 97.0]}, {"name": "intelligenza artificiale", "color": "#5586A4", "values": [0.0, 0.0, 0.0, 0.0, 0.5, 0.8, 0.0, 0.2, 0.5, 1.0, 0.8, 1.0, 1.8, 2.0, 2.0, 2.4, 2.5, 3.5, 2.0, 2.0, 2.0, 3.0, 3.8, 3.4, 4.0, 4.2, 3.8, 4.0, 4.0, 4.2, 3.0, 2.4, 3.8, 4.0, 4.0, 4.0, 4.0, 6.0, 5.0, 5.5, 4.8, 4.5, 4.0, 3.4, 4.2, 4.8, 5.0, 4.5, 4.6, 5.0, 5.2, 5.0, 5.2, 5.5, 5.0, 4.4, 5.2, 5.2, 5.0, 5.2], "peak": ["2025-02", 6.0]}]}, "k2-cost": {"type": "barre", "title": "Scoperto tardi, lo stesso errore costa fino a 100 volte", "src": "Barry Boehm, Software Engineering Economics, 1981; indici Boehm 2001 (x rispetto ai requisiti)", "rows": [{"label": "dopo il rilascio", "v": 100}, {"label": "sviluppo", "v": 10}, {"label": "progettazione", "v": 5}, {"label": "requisiti", "v": 1}]}, "k3-rumelt": {"type": "barre", "title": "Con la diagnosi prima, il doppio delle probabilità di riuscita", "src": "Richard Rumelt, Good Strategy/Bad Strategy, 2011: frequenza relativa di esiti positivi (base = 1)", "rows": [{"label": "diagnosi prima degli obiettivi", "v": 2}, {"label": "obiettivi prima della diagnosi", "v": 1}]}, "k4-strati": {"type": "strati", "title": "Cinque strati, in ordine: dal bisogno alla misura", "sub": "Ogni strato regge un numero o un'osservazione diretta, non un'opinione", "layers": [{"n": "01", "title": "Il bisogno", "desc": "chi ha il problema, quanto spesso, quanto costa subirlo"}, {"n": "02", "title": "Le prove", "desc": "uso reale dei sistemi attuali: numeri e osservazione, non impressioni"}, {"n": "03", "title": "La fattibilità", "desc": "vincoli tecnici e di dato: cosa si può toccare oggi, cosa trascina dipendenze"}, {"n": "04", "title": "Il rischio", "desc": "normativo, operativo, reputazionale: se la mossa sbagliata finisce in produzione"}, {"n": "05", "title": "La misura", "desc": "quale indicatore deve muoversi, entro quale finestra, oltre quale soglia"}]}};
  var uid = 0;
  Object.keys(DATA).forEach(function (k) { DATA[k].uid = '-' + (uid++); });
  window.CG = { barre: barre, trend: trend, strati: strati, DATA: DATA };
})();
