---
title: "GCD Shift Identity"
summary: "Shifting by a multiple keeps the gcd."
statement: '\gcd(a,\, b + ka) = \gcd(a,\, b)'
difficulty: Easy
added: 2026-11-27
updated: 2026-11-27
---

# GCD Shift Identity

## Idea

Adding (or subtracting) a multiple of one argument never changes the gcd.

## Statement

For integers \(a, b\) and any integer \(k\):

\[
\gcd(a, b) = \gcd(a, b + k a).
\]

With \(k = 1\) and the arguments swapped: \(\gcd(a + b, a) = \gcd(b, a)\).

## Why it works

Any \(d\) dividing both \(a\) and \(b\) also divides \(b + ka\). Conversely, any \(d\) dividing \(a\) and \(b + ka\) divides \((b + ka) - ka = b\). Both pairs have the same set of common divisors, so they have the same greatest one. This is exactly the step the Euclidean algorithm repeats.

## Where it shows up

- Proving a gcd condition is automatic, as in [Bertrand's Postulate](bertrand-postulate.md).
- \(\gcd(a_1 + x, a_2 + x, \dots, a_n + x) = \gcd(a_1 + x, a_2 - a_1, \dots, a_n - a_1)\), which turns a query for many values of \(x\) into one precomputed gcd of differences.
- \(\gcd(n, n + 1) = 1\): consecutive integers are always coprime.

## Implementation

Given an array and \(q\) queries \(x\), print \(\gcd(a_1 + x, \dots, a_n + x)\) for each in \(O(\log)\).

```cpp title="gcd_shift.cpp"
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, q;
    cin >> n >> q;
    vector<ll> a(n);
    for (auto &v : a) cin >> v;

    ll g = 0;
    for (int i = 1; i < n; i++)
        g = gcd(g, llabs(a[i] - a[0]));

    while (q--) {
        ll x;
        cin >> x;
        cout << gcd(a[0] + x, g) << '\n';
    }
}
```
