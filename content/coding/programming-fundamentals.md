---
title: Programming Fundamentals
kind: article
grade: A
tags: programming, coding, basics, variables, loops, functions, data types, beginner, learn to code
summary: Every language is built from the same pieces: values and variables, conditions, loops, functions, and data structures such as lists and dictionaries. Learn them once in one language and they carry over.
sources:
  - Python Software Foundation, The Python Tutorial (docs.python.org)
  - MDN Web Docs, JavaScript Guide (developer.mozilla.org)
  - Abelson and Sussman, Structure and Interpretation of Computer Programs (MIT Press)
---
## What a program is

A program is a list of precise instructions that a computer follows **in order**, from top to bottom, unless told to jump (a condition, loop or function call). Computers do exactly what you write, not what you meant, so most of programming is being precise.

## The building blocks

**Values and types.** Numbers (`42`, `3.14`), text strings (`"hello"`), booleans (`true` / `false`), and "nothing" (`None` in Python, `null` / `undefined` in JavaScript).

**Variables** give a name to a value so you can use it later:

```python
price = 4.50
quantity = 3
total = price * quantity   # 13.5
```

**Conditions** choose what to do:

```python
if total > 10:
    print("Free delivery")
else:
    print("Delivery costs 2.00")
```

**Loops** repeat work:

```python
for n in range(1, 4):      # 1, 2, 3
    print(n * n)
```

**Functions** package steps you will reuse, take inputs (parameters) and give back a result:

```python
def area(width, height):
    return width * height

area(3, 4)   # 12
```

**Data structures** hold many values:

- **List / array**: ordered items: `["water", "food", "radio"]`
- **Dictionary / object / map**: values looked up by key: `{"name": "Sam", "age": 31}`

## How to think like a programmer

1. **Decompose**: break a big problem into small steps you can each describe in one sentence.
2. **Work an example by hand** first, with real numbers.
3. **Write the smallest piece** that does something, run it, and check the result.
4. **Grow it step by step**, running it after every change.
5. **Name things clearly.** `days_until_expiry` beats `d`.

## Choosing a first language

- **Python**: readable, huge standard library, great for scripts, data, automation and learning. See [[python-quick-reference]].
- **JavaScript**: runs in every web browser; needed for interactive web pages. See [[javascript-quick-reference]].
- **SQL**: for asking questions of data in databases. See [[sql-basics]].

Learn to use the terminal ([[command-line-basics]]), save your work with [[git-essentials]], and when something breaks, follow the [[debugging-method]].
