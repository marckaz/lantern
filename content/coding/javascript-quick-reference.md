---
title: JavaScript Quick Reference
kind: article
grade: A
tags: javascript, js, web, browser, programming, reference, dom, async, node
summary: Modern JavaScript on one page: variables, functions, arrays, objects, the DOM, events, fetch and async/await. Runs in every web browser, and on servers with Node.js.
sources:
  - MDN Web Docs, JavaScript Guide and Reference (developer.mozilla.org)
  - ECMAScript Language Specification (ECMA-262)
---
## Running JavaScript

- In a browser: press **F12** and open the **Console** tab, then type code.
- In a web page: `<script src="app.js"></script>` near the end of `<body>`.
- On a computer with **Node.js**: `node script.js`.

## Variables and values

```js
const name = "Ada";        // cannot be reassigned
let count = 0;             // can change
count += 1;
`Hello, ${name}`           // template string
typeof 42                  // "number"
```

Use `===` and `!==` for comparison (they do not convert types). `"5" == 5` is true; `"5" === 5` is false.

## Functions

```js
function area(w, h) { return w * h; }
const double = x => x * 2;           // arrow function
const greet = (name = "friend") => `Hi ${name}`;
```

## Arrays

```js
const items = ["rice", "beans"];
items.push("oil");
items.length;                         // 3
items.map(s => s.toUpperCase());      // new array
items.filter(s => s !== "oil");
items.find(s => s.startsWith("b"));   // "beans"
items.includes("rice");               // true
for (const item of items) console.log(item);
```

## Objects

```js
const person = { name: "Sam", age: 31 };
person.city = "Leeds";
const { name, age } = person;          // destructuring
Object.entries(person).forEach(([k, v]) => console.log(k, v));
JSON.stringify(person);  JSON.parse('{"a":1}');
```

## The page (DOM) and events

```js
const btn = document.querySelector("#save");
const out = document.querySelector(".output");
btn.addEventListener("click", () => {
  out.textContent = "Saved!";    // textContent is safe; avoid innerHTML with user input
});
```

## Fetch and async/await

```js
async function load() {
  try {
    const res = await fetch("/api/data");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    console.log(data);
  } catch (err) {
    console.error("Failed:", err);
  }
}
```

## Saving data in the browser

```js
localStorage.setItem("pins", JSON.stringify(pins));
const pins = JSON.parse(localStorage.getItem("pins") || "[]");
```

## Common gotchas

- `0.1 + 0.2` is `0.30000000000000004`: floating point. Round for display: `(x).toFixed(2)`.
- `[] + {}` and other type coercions are strange: be explicit and use `===`.
- `this` inside a regular function depends on how it is called. Arrow functions do not have their own `this`.
- Code after `await` runs later; anything that depends on the result must come after it.

Read the browser console for errors first: see [[debugging-method]].
