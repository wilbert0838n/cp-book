---
title: "Randomized Guessing"
summary: "When half the candidates are right, a few random guesses are enough."
statement: 'P(\text{all } k \text{ guesses fail}) \le (1 - p)^k'
difficulty: Medium
added: 2026-12-12
updated: 2026-12-12
---

# Randomized Guessing

## Idea

Some problems are hard to solve directly but easy to **check**. If a large share of the candidates would lead you to the answer, stop searching cleverly: **pick one at random, check it, and repeat**. Each guess has a fixed chance of working, so the chance that every guess fails shrinks exponentially. Twenty guesses at a 50% hit rate fail less than once in a million runs.

## The intuition

Picture a hall of 500 students where **at least half** solved problem C. You need to find one who did. You could go row by row, or you could tap a random shoulder and ask.

- One random ask succeeds with probability at least \(\tfrac12\).
- Two asks both fail with probability at most \(\tfrac12 \cdot \tfrac12 = \tfrac14\).
- Twenty asks all fail with probability at most \(\left(\tfrac12\right)^{20}\), about **one in a million**.

The hall's size never enters the calculation. Five hundred students or five million, twenty asks give the same guarantee. That is the whole trick: the number of guesses depends only on the **hit rate**, not on \(n\).

<div class="cp-def" markdown>
<b>The rule</b>

If one random guess succeeds with probability at least \(p\), then \(k\) independent guesses **all** fail with probability at most

\[
(1 - p)^k.
\]

</div>

## How many guesses?

Pick \(k\) so that \((1 - p)^k\) is far below anything you would worry about. A good target is about one in a billion: less likely than the judge machine failing.

| Hit rate \(p\) | 10 guesses | 20 guesses | 30 guesses | 50 guesses |
|---|--:|--:|--:|--:|
| \(\tfrac12\) | 1 in 1,024 | 1 in 1,048,576 | 1 in 1.07 billion | 1 in \(10^{15}\) |
| \(\tfrac13\) | 1 in 58 | 1 in 3,325 | 1 in 191,751 | 1 in 637 million |
| \(\tfrac1{10}\) | 1 in 3 | 1 in 8 | 1 in 24 | 1 in 194 |

!!! note "Reading the table"
    With \(p = \tfrac12\), 20 to 30 guesses is plenty. With \(p = \tfrac1{10}\) you need about 200 guesses for one in a billion, so random guessing only pays off when each guess is cheap.

## Example 1: a value that fills half the array

**Task.** Given an array, print a value that appears in **at least half** of the positions, or \(-1\) if there is none.

If such a value exists, at least half of the positions hold it. So a random position is a hit with probability at least \(\tfrac12\), and checking a guess is one \(O(n)\) count.

Take \(a = [7, 3, 7, 7, 1, 7]\). Four of the six positions hold 7.

| Guess | Value | How often it appears | Enough? |
|---|---|--:|---|
| position 2 | 3 | 1 | no |
| position 5 | 1 | 1 | no |
| position 4 | 7 | 4 | yes, answer 7 |

Each guess lands on a 7 with probability \(\tfrac46\). In this run the third guess hit.

```cpp title="half_value.cpp"
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<int> a(n);
    for (auto &v : a) cin >> v;

    mt19937 rng(chrono::steady_clock::now().time_since_epoch().count());

    int ans = -1;
    for (int it = 0; it < 30 && ans == -1; it++) {
        int x = a[rng() % n];                          // guess
        if (2LL * count(a.begin(), a.end(), x) >= n)   // check in O(n)
            ans = x;
    }
    cout << ans << '\n';                               // -1: no such value
}
```

!!! tip "Why bother, when Boyer-Moore voting exists?"
    For a whole array, Boyer-Moore finds the majority deterministically. Random guessing wins when the question is about **many ranges**: pick 25 random positions inside \([l, r]\) and count each one with binary search over its list of positions. That is exactly how Codeforces 1514D is solved.

## Example 2: the largest number dividing half the array

**Task.** Find the largest \(g\) that divides **at least half** of the numbers. With \(n \le 10^6\) and \(a_i \le 10^{12}\), trying every candidate is hopeless.

**The guess.** Call the answer \(g\). At least half the numbers are multiples of \(g\), so a random element \(x\) is a multiple of \(g\) with probability at least \(\tfrac12\). When it is, \(g\) is one of the **divisors of \(x\)**. So each guess turns an impossible search into a small one: a number up to \(10^{12}\) has at most 6,720 divisors.

**The check.** For each divisor \(d\) of \(x\) we need the number of \(a_j\) divisible by \(d\). Testing every pair is too slow, but

\[
d \mid a_j \iff d \mid \gcd(a_j, x),
\]

and \(\gcd(a_j, x)\) is itself a divisor of \(x\). So:

1. For every \(a_j\), compute \(\gcd(a_j, x)\) and add one to that divisor's count.
2. For each divisor \(d\), from the largest down, add up the counts of all divisors that are multiples of \(d\). That total is how many \(a_j\) are divisible by \(d\).
3. The first \(d\) whose total reaches half is this guess's best answer. Keep the best over all guesses.

**Walkthrough.** \(a = [6, 2, 3, 4, 5, 6]\), so we need 3 numbers. Suppose the guess is \(x = 6\), with divisors 1, 2, 3, 6.

| \(a_j\) | 6 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| \(\gcd(a_j, 6)\) | 6 | 2 | 3 | 2 | 1 | 6 |

Counts: 1 → 1, 2 → 2, 3 → 1, 6 → 2.

| Divisor \(d\) | Multiples of \(d\) among the divisors | Numbers divisible by \(d\) | Enough? |
|---|---|--:|---|
| 6 | 6 | 2 | no |
| 3 | 3, 6 | 1 + 2 = 3 | yes |

The answer is **3**: it divides 6, 3 and 6. Had the guess been \(x = 5\), the best it could find is 1, which is why we take the best over 20 guesses.

The full solution is in [Reference: Codeforces 364D](#reference-codeforces-364d) below.

## Monte Carlo and Las Vegas

Randomized algorithms come in two kinds. It helps to know which one you are writing.

| | Monte Carlo | Las Vegas |
|---|---|---|
| Running time | fixed | random |
| Answer | correct with high probability | always correct |
| Example | the two examples above, with a fixed number of guesses | quicksort with a random pivot |

You can turn Example 1 into Las Vegas by guessing until you succeed. That only works when you know an answer exists; with no answer, it never stops.

## When to reach for it

1. **The answer is tied to a large share of the input.** "At least half", "at least a third", "more than \(n/k\)".
2. **A guess is cheap to check.** One pass, one count, one binary search.
3. **The hit rate gives a small \((1 - p)^k\)** within your time limit. Use the table above.

## Pitfalls

!!! warning "Seed from the clock, never a constant"
    On Codeforces anyone can read your code during hacks. With `srand(42)` or a default-seeded `mt19937`, they can build a test where every one of your guesses misses. Seed from the clock so nobody can predict your guesses.

```cpp
auto seed = chrono::steady_clock::now().time_since_epoch().count();
mt19937_64 rng(seed);
```

- **Avoid `rand()`.** On Windows judges, which includes Codeforces, `RAND_MAX` is 32767, so `rand() % n` can never reach most indices of a large array.
- **`rng() % n` is fine.** The tiny bias from the modulo does not matter for picking positions.
- **Guesses must be independent.** Draw a fresh random index every time; do not walk forward from one random start.
- **Count the cost of a check.** In Example 2, 20 guesses each run \(n\) gcds. On \(n = 10^6\) that is \(2 \cdot 10^7\) gcd calls, which is why the reference uses a fast binary GCD. In testing on max-size inputs, the same code took 3.8 s with `std::gcd` against a 4 s limit, and 1.6 s with the binary GCD.

## Reference: Codeforces 364D

The complete solution to [Codeforces 364D "Ghd"](https://codeforces.com/problemset/problem/364/D): \(n \le 10^6\), \(a_i \le 10^{12}\), 4 seconds. Measured at about 1.6 s on max-size tests.

```cpp title="ghd.cpp"
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// Binary GCD: shifts and subtractions instead of division.
// Nearly branch-free, about 3x faster than std::gcd on 64-bit values.
ll fast_gcd(ll a, ll b) {
    if (!a || !b) return a | b;
    int az = __builtin_ctzll(a), bz = __builtin_ctzll(b), shift = min(az, bz);
    b >>= bz;
    while (a) {
        a >>= az;
        ll diff = b - a;
        az = __builtin_ctzll(diff);
        b = min(a, b);
        a = diff < 0 ? -diff : diff;
    }
    return b << shift;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<ll> a(n);
    for (auto &v : a) cin >> v;

    mt19937_64 rng(chrono::steady_clock::now().time_since_epoch().count());
    ll best = 1;

    for (int it = 0; it < 20; it++) {
        ll x = a[rng() % n];               // the guess: hope the answer divides x
        if (x <= best) continue;           // no divisor of x can beat best

        vector<ll> div;                    // all divisors of x, sorted
        for (ll d = 1; d * d <= x; d++)
            if (x % d == 0) {
                div.push_back(d);
                if (d != x / d) div.push_back(x / d);
            }
        sort(div.begin(), div.end());

        vector<int> cnt(div.size(), 0);    // cnt[i] = #a_j with gcd(a_j, x) == div[i]
        for (ll v : a)
            cnt[lower_bound(div.begin(), div.end(), fast_gcd(v, x)) - div.begin()]++;

        for (int i = (int)div.size() - 1; i >= 0 && div[i] > best; i--) {
            int total = 0;                 // #a_j divisible by div[i]
            for (int j = i; j < (int)div.size(); j++)
                if (div[j] % div[i] == 0) total += cnt[j];
            if (2LL * total >= n) { best = div[i]; break; }
        }
    }
    cout << best << '\n';
}
```

## Problems

| Source | Problem | Idea |
|---|---|---|
| Codeforces | [364D Ghd](https://codeforces.com/problemset/problem/364/D) | Random element, search its divisors |
| Codeforces | [1514D Cut and Stick](https://codeforces.com/problemset/problem/1514/D) | Random positions in a range find its most frequent value |
