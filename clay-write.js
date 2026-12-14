// clayWrite(el, text, glyphs): makes the words out of clay by hand, in stop motion.
// glyphs is skeletons.json (or just the characters you need): for each character its advance width `a` and its
// centre lines `s` as SVG path data. A font cannot be animated stroke by stroke, because a font only has outlines.
// The skeletons can: each centre line is an SVG path with a thick round stroke, revealed from one end to the other.
//
// Stop motion:  nothing moves smoothly. Every rope advances in steps, one per frame, at `fps` frames a second,
//               and on every frame the whole word is nudged by a new noise pattern, as if re-shot by hand.
// Clay surface: an SVG filter turns the flat shapes into rounded, lit ropes with a rough matte surface and
//               slightly uneven edges. It stays on when the word is finished.
// Press:        move the pointer over the word and the clay dents under it, like a thumb pushed in.
function clayWrite(el, text, glyphs, opts) {
  // colors: one clay colour, or a list that the letters take in turn (a rainbow, say).
  var o = Object.assign({ colors: ['#97cfc4'], fps: 9, speed: 1 }, opts);
  var colors = [].concat(o.colors).filter(function (c) { return /^#[0-9a-f]{6}$/i.test(c); });   // six-digit hex only
  if (!colors.length) colors = ['#97cfc4'];
  o.fps = Math.min(30, Math.max(1, +o.fps || 9)); o.speed = Math.min(10, Math.max(0.1, +o.speed || 1));
  // The shadow and the lit edge are the letter's own colour mixed towards black and towards white.
  var mix = function (hex, to, k) {
    return '#' + [1, 3, 5].map(function (i) {
      var v = parseInt(hex.slice(i, i + 2), 16);
      return Math.round(v + (to - v) * k).toString(16).padStart(2, '0');
    }).join('');
  };
  var NS = 'http://www.w3.org/2000/svg', id = 'clay' + Math.random().toString(36).slice(2, 9), frame = 1000 / o.fps;
  var still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var make = function (tag, attrs, parent) {
    var n = document.createElementNS(NS, tag);
    for (var k in attrs) n.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(n);
    return n;
  };
  var svg = make('svg', { 'aria-hidden': 'true' });
  svg.style.cssText = 'display:block;width:100%;height:auto;overflow:visible';

  // Filter 1, on everything: push the edges about with low noise, so no edge is machine straight.
  var defs = make('defs', {}, svg), box = { filterUnits: 'userSpaceOnUse', x: -200, y: -200, height: 1500, 'color-interpolation-filters': 'sRGB' };
  var hand = make('filter', Object.assign({ id: id + 'h' }, box), defs);
  var boil = make('feTurbulence', { type: 'fractalNoise', baseFrequency: 0.006, numOctaves: 2, seed: 3, result: 'n' }, hand);
  make('feDisplacementMap', { in: 'SourceGraphic', in2: 'n', scale: 13, xChannelSelector: 'R', yChannelSelector: 'G' }, hand);

  // Filter 2, on the face: blur the shape into a height map (high in the middle of a rope, low at its edge),
  // add fine noise as surface grain, light it from the top left, and multiply that light onto the clay colour.
  var clay = make('filter', Object.assign({ id: id + 'c' }, box), defs);
  make('feGaussianBlur', { in: 'SourceAlpha', stdDeviation: 24, result: 'dome' }, clay);
  make('feTurbulence', { type: 'fractalNoise', baseFrequency: 0.022, numOctaves: 3, seed: 8, result: 'grain' }, clay);
  make('feComposite', { in: 'dome', in2: 'grain', operator: 'arithmetic', k1: 0, k2: 1, k3: 0.09, k4: 0, result: 'height' }, clay);
  // The thumb: a soft round blob, subtracted from the height map wherever the pointer is. It starts off stage.
  var blob = 'data:image/svg+xml,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64">' +
    '<radialGradient id="g"><stop offset=".5" stop-color="#fff"/><stop offset=".95" stop-color="#fff" stop-opacity="0"/></radialGradient>' +
    '<circle cx="32" cy="32" r="32" fill="url(#g)"/></svg>');
  var thumb = make('feImage', { href: blob, x: -9999, y: -9999, width: 210, height: 210, result: 'thumb' }, clay);
  make('feComposite', { in: 'height', in2: 'thumb', operator: 'arithmetic', k1: 0, k2: 1, k3: -0.9, k4: 0, result: 'pressed' }, clay);
  var lit = make('feDiffuseLighting', { in: 'pressed', surfaceScale: 20, diffuseConstant: 1.12, 'lighting-color': '#ffffff', result: 'lit' }, clay);
  make('feDistantLight', { azimuth: 228, elevation: 62 }, lit);
  var shine = make('feSpecularLighting', { in: 'pressed', surfaceScale: 20, specularConstant: 0.28, specularExponent: 22, 'lighting-color': '#ffffff', result: 'shine' }, clay);
  make('feDistantLight', { azimuth: 228, elevation: 50 }, shine);
  make('feBlend', { in: 'SourceGraphic', in2: 'lit', mode: 'multiply', result: 'shaded' }, clay);
  make('feComposite', { in: 'shine', in2: 'shaded', operator: 'arithmetic', k1: 0, k2: 0.5, k3: 1, k4: 0, result: 'glossed' }, clay);
  make('feComposite', { in: 'glossed', in2: 'thumb', operator: 'arithmetic', k1: -0.22, k2: 1, k3: 0, k4: 0, result: 'hollow' }, clay);   // darker in the dent
  make('feComposite', { in: 'hollow', in2: 'SourceAlpha', operator: 'in' }, clay);

  // Three stacked copies of every rope: shadow, lit edge, face (the layers of the Relief font).
  var all = make('g', { filter: 'url(#' + id + 'h)' }, svg);
  var layers = [[22, -34], [-12, 18], [0, 0]].map(function (l, i) {
    var parent = i === 2 ? make('g', { filter: 'url(#' + id + 'c)' }, all) : all;
    return make('g', { transform: 'translate(' + l[0] + ' ' + (780 - l[1]) + ') scale(1 -1)',   // font units have y up
      fill: 'none', 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, parent);
  });

  var x = 0, t = 0, ropes = [], letter = 0;
  Array.from(text).forEach(function (ch) {
    var gl = glyphs[ch];
    if (!gl) { x += (glyphs[' '] || { a: 250 }).a; return; }       // unknown character or other white space: leave a gap
    var face = colors[letter % colors.length], tones = [mix(face, 0, 0.36), mix(face, 255, 0.4), face];
    if (gl.s.length) letter++;
    gl.s.forEach(function (s) {
      var len = 0;
      layers.forEach(function (g, i) {
        var p = make('path', { d: s.d, stroke: tones[i], 'stroke-width': s.w, transform: 'translate(' + x + ' 0)',
          pathLength: 1, 'stroke-dasharray': 1 }, g);                       // one dash as long as the path
        len = p.getTotalLength();
        ropes.push([p, t, len, s.w]);
      });
      // Each rope takes a whole number of frames: longer ropes take more. Then one frame's pause, hands off.
      t += Math.max(2, Math.round(len / (150 * o.speed))) + 1;
    });
    x += gl.a;
  });
  var w = x + 80;
  svg.setAttribute('viewBox', '-30 0 ' + w + ' 1010');
  hand.setAttribute('width', w + 400); clay.setAttribute('width', w + 400);
  // The words stay readable: the element is labelled with the text (as an image, unless it already has a role
  // or is a heading).
  if (!el.hasAttribute('role') && !/^H[1-6]$/.test(el.tagName)) el.setAttribute('role', 'img');
  el.setAttribute('aria-label', text); el.replaceChildren(svg);

  // Follow the pointer in the SVG's own units. Updated once a frame, so the dent moves in stop motion too.
  var last = 0;
  svg.addEventListener('pointermove', function (e) {
    if (e.timeStamp - last < frame) return;
    last = e.timeStamp;
    var at = new DOMPoint(e.clientX, e.clientY).matrixTransform(svg.getScreenCTM().inverse());
    thumb.setAttribute('x', at.x - 105); thumb.setAttribute('y', at.y - 105);
  });
  svg.addEventListener('pointerleave', function () { thumb.setAttribute('x', -9999); });
  if (still || !svg.animate) return svg;

  ropes.forEach(function (r) {
    var p = r[0], frames = Math.max(2, Math.round(r[2] / (150 * o.speed)));
    // dashoffset 1 hides the rope, 0 shows it all. steps() makes it jump frame by frame, never glide.
    // It starts as a fat ball of clay and thins as it is rolled out.
    p.animate([{ strokeDashoffset: 1, strokeWidth: r[3] * 1.45 }, { strokeDashoffset: 0, strokeWidth: r[3] }],
      { duration: frames * frame, delay: r[1] * frame, fill: 'both', easing: 'steps(' + frames + ', end)' });
    p.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 1, delay: r[1] * frame, fill: 'both' });
  });
  // Re-shoot: a new noise seed on every frame while the hands are working, then leave the last one in place.
  var n = 0, timer = setInterval(function () {
    if (!svg.isConnected || ++n > t + 2) return clearInterval(timer);
    boil.setAttribute('seed', 3 + n);
  }, frame);
  return svg;
}
