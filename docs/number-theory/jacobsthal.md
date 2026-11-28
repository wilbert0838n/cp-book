---
title: "Jacobsthal's Function"
summary: "Coprimes are never far apart."
statement: '\exists\, c \in [x,\, x + j(n)) : \gcd(c, n) = 1'
difficulty: Medium
added: 2026-11-29
updated: 2026-11-29
prerequisites:
  - page: gcd-shift-identity.md
    why: "so that gcd(x, n) depends only on x mod n."
---

# Jacobsthal's Function

## Idea

If you walk along the integers, you never go far without hitting one that is coprime to \(n\). For any \(n \le 10^{14}\), you are guaranteed to find one within 66 steps.

## The intuition

Think of each prime factor of \(n\) as a **blocker**. The prime \(p\) blocks every \(p\)-th number: all multiples of \(p\). A number is coprime to \(n\) exactly when **no** blocker hits it.

Take \(n = 30 = 2 \cdot 3 \cdot 5\). There are three blockers:

- 2 blocks every 2nd number
- 3 blocks every 3rd number
- 5 blocks every 5th number

Now look for the longest run of numbers that are **all** blocked:

<div class="cp-run" markdown>

| \(x\) | 24 | 25 | 26 | 27 | 28 | 29 |
|---|---|---|---|---|---|---|
| Blocked by | 2 | 5 | 2 | 3 | 2 | coprime |

</div>

24 to 28 are all blocked, and 29 is free. That's a run of 5 blocked numbers. With only three blockers you can't make a longer run, so any 6 consecutive integers always contain a free one.

That number, 6, is \(j(30)\).

<div class="cp-def" markdown>
<b>Definition</b>

**Jacobsthal's function** \(j(n)\) is the smallest \(m\) such that every \(m\) consecutive integers contain one coprime to \(n\). In other words, the longest blocked run is \(j(n) - 1\).

</div>

## Two key facts

**1. Only the distinct primes matter.** \(12 = 2^2 \cdot 3\) blocks exactly the same numbers as \(6 = 2 \cdot 3\), since a multiple of 4 is already a multiple of 2. So \(j(12) = j(6)\).

**2. More blockers give longer runs, but very slowly.** Each new prime \(p\) only blocks one in every \(p\) numbers, and bigger primes block less. So the worst case for \(k\) primes is the **smallest** \(k\) primes: \(2, 3, 5, 7, \dots\) That product is called a primorial.

Here is how the guarantee grows as you add blockers:

- 2 → within 2
- 2, 3 → within 4
- 2, 3, 5 → within 6
- 2, 3, 5, 7 → within 10
- up to 23 (9 primes) → within 40
- up to 37 (12 primes) → within 66
- up to 47 (15 primes) → within 100

Even with 15 blockers you never need more than 100 steps.

!!! note "Is the smallest-primes case really the worst?"
    Yes for every \(k \le 23\). Hajdu and Saradha checked this by computer. It first fails at \(k = 24\), which needs numbers far bigger than anything in a contest.

## What this means for contest limits

A number can't have many distinct primes, because even the smallest ones multiply up fast. \(2 \cdot 3 \cdot 5 \cdots 29\) (10 primes) is already about \(6.5 \times 10^9\).

| \(n\) up to | Max distinct primes | Coprime guaranteed within |
|---|--:|--:|
| \(10^9\) | 9 | 40 |
| \(10^{14}\) | 12 | 66 |
| \(10^{18}\) | 15 | 100 |

## Why it matters in CP

If a problem needs "some \(c\) near here that is coprime to \(n\)", just scan upward. The table says the loop stops within a few dozen steps, so you need no proof of termination and no fallback.

To be coprime to **both** \(a\) and \(b\), be coprime to \(a \cdot b\). Its blockers are just the primes of \(a\) and \(b\) together, so look up \(a \cdot b\) in the table.

## Implementation

Smallest \(c > a\) coprime to both \(a\) and \(b\). The loop stops within \(j(a \cdot b)\) steps.

```cpp title="next_coprime.cpp"
ll c = a + 1;
while (gcd(c, a) != 1 || gcd(c, b) != 1) c++;
```

## Problems

| Source | Problem |
|---|---|
| Codeforces | [2284 C2](https://codeforces.com/contest/2284/problem/C2) |
