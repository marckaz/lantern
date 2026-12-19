---
title: HTML and CSS Basics
kind: article
grade: A
tags: html, css, web page, website, layout, flexbox, grid, frontend, coding
summary: HTML describes the content and structure of a web page (headings, paragraphs, links, images, forms); CSS controls how it looks (colours, fonts, spacing, layout). A complete page is one .html file you can open in any browser, even offline.
sources:
  - MDN Web Docs, HTML and CSS guides and reference (developer.mozilla.org)
  - WHATWG HTML Living Standard; W3C CSS specifications
---
## A complete page

Save this as `index.html` and open it in a browser:

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Supply list</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 40rem; margin: 2rem auto; padding: 0 1rem; }
    h1 { color: #b5521b; }
    .low { color: crimson; font-weight: bold; }
  </style>
</head>
<body>
  <h1>Supply list</h1>
  <p>Last checked <time datetime="2026-12-18">18 December</time>.</p>
  <ul>
    <li>Water: 56 litres</li>
    <li class="low">Batteries: 4 left</li>
  </ul>
  <a href="https://developer.mozilla.org">Learn more</a>
</body>
</html>
```

## Common HTML elements

| Element | Use |
|---|---|
| `<h1>` to `<h6>` | Headings, in order of importance |
| `<p>` | Paragraph |
| `<a href="...">` | Link |
| `<img src="..." alt="...">` | Image; `alt` describes it for screen readers |
| `<ul>`, `<ol>`, `<li>` | Lists |
| `<table>`, `<tr>`, `<th>`, `<td>` | Tables of data |
| `<form>`, `<input>`, `<label>`, `<button>` | Forms |
| `<header>`, `<nav>`, `<main>`, `<section>`, `<footer>` | Page structure |
| `<div>`, `<span>` | Generic containers for styling |

Use the element that describes the content (a `<button>` for buttons, not a clickable `<div>`): this makes the page accessible and work better everywhere.

## CSS basics

```css
selector { property: value; }

p { line-height: 1.5; }          /* every <p> */
.warning { background: #fdecea; } /* class="warning" */
#main { padding: 1rem; }          /* id="main" */
nav a:hover { text-decoration: underline; }
```

- **Box model:** every element has content, `padding`, `border` and `margin`. Add `* { box-sizing: border-box; }` so widths include padding and borders.
- **Units:** `px` fixed; `rem` relative to the root font size (good for spacing and text); `%` and `vw`/`vh` relative to the container or screen.

## Layout

**Flexbox** for a row or column of items:

```css
.toolbar { display: flex; gap: 8px; align-items: center; justify-content: space-between; }
```

**Grid** for two-dimensional layouts, such as a card grid that adapts to screen width:

```css
.cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 16px; }
```

**Responsive design:** change the layout on small screens:

```css
@media (max-width: 600px) { .sidebar { display: none; } }
```

## Tips

- Press **F12** in a browser to inspect any element and try CSS changes live.
- Keep styles in a separate `style.css` file once a page grows: `<link rel="stylesheet" href="style.css">`.
- Add interactivity with JavaScript ([[javascript-quick-reference]]).
- Check pages on a phone-sized window, and make text readable with enough contrast.

Lantern's own interface is plain HTML, CSS and JavaScript with no build step.
