# Gnomus Clay

A free display font that looks rolled out of clay: swollen, rounded over, soft at every corner.

![Both faces](specimen.png)

| File | What it is |
|---|---|
| `GnomusClay-Regular.woff2` / `.ttf` | The letters alone. Colour them with CSS. |
| `GnomusClayRelief-Regular.woff2` / `.ttf` | A colour font (COLR/CPAL): shadow, lit edge and clay face built in. |
| `clay.css` | The two `@font-face` rules. |
| `demo/index.html` | The font in web app screens: a dashboard, a sign-in card, a pricing card, an empty state. |
| `clay-write.js` + `skeletons.json` | Draws words stroke by stroke on a web page, in stop motion, as ropes of clay with a lit clay surface. |
| `build.py` | Draws every glyph and writes every font file. |

Latin only (159 characters: letters, figures, punctuation, the common accents), one weight, no italic. It is a
display font: use it for headings, logos, buttons and big numbers at 20 pixels and up, not for paragraphs.

Every letter is drawn in this repository. No other font is read, copied or modified.

## Use it on a web page

```html
<link rel="stylesheet" href="clay.css">
```

```css
h1    { font-family: 'Gnomus Clay', sans-serif; color: #97cfc4; }
.logo { font-family: 'Gnomus Clay Relief', 'Gnomus Clay', sans-serif; }
```

The relief face ignores `color`: its three colours are in the font. A browser with no colour font support draws
the same letters flat, in the text colour.

## Animate it

A font only holds finished outlines, so it cannot be drawn stroke by stroke. This one keeps its centre lines:
`build.py` writes them to `skeletons.json`, and `clay-write.js` draws each one as an SVG path with a thick round
stroke, revealed a frame at a time, with a filter that lights the surface like clay. `colors` takes one colour or a list the letters use in turn.

```html
<h1 id="title">Gnomus Clay</h1>
<script src="clay-write.js"></script>
<script>
  fetch('skeletons.json').then((r) => r.json()).then((glyphs) => {
    clayWrite(document.getElementById('title'), 'Gnomus Clay', glyphs, {
      colors: ['#e0524f', '#f2a93b', '#f2df5a', '#6fc27a', '#4f9fe0', '#5a5fcf', '#a877e0'],
    });
  });
</script>
```

The text stays as the element's label, and nothing moves under reduced motion.

## See the demo

```sh
python -m http.server 8000
# then open http://localhost:8000/demo/
```

Everything on the demo page is live text. The last box is editable: click a line and type.

## Rebuild it

```sh
pip install fonttools brotli skia-pathops
python build.py
```

The committed files were built with Python 3.13, fonttools 4.68.0, skia-pathops 0.9.2 and brotli 1.2.1; with those
versions a rebuild gives the same bytes.

Each glyph in `build.py` is a skeleton: a few centre lines (straight lines, arcs, curves) written out in font
units. The build rolls a 150 unit round rope along every centre line and merges the ropes into one outline, the way
a letter is made from a rope of clay. The relief face stacks three offset copies of each letter as colour layers.
The constants at the top set the rope thickness, the spacing, the layer offsets and the three colours (#97cfc4
clay, #c3e8df lit edge, #5d9f93 shadow). To change a letter, change its centre lines and run the script.

## What it does not do

- One weight, no italic, Latin only.
- No kerning pairs yet: spacing is the same on both sides of every glyph.
- The rope is thick: below about 20 pixels the counters of a, e and 8 start to fill in.
- It is not hand-hinted and has had no review by a type designer.

## Licence

SIL Open Font License 1.1, full text in `OFL.txt`. Use it, embed it, change it and share it, in personal or
commercial work; you may not sell the font files on their own. The font is original work: Copyright 2026 The Gnomus
Clay Project Authors. There is no reserved font name.
