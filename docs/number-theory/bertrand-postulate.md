---
title: "Bertrand's Postulate"
summary: "A prime always exists between x and 2x."
statement: '\exists\, p \text{ prime}: \; x < p \le 2x'
difficulty: Easy
added: 2026-11-27
updated: 2026-11-27
prerequisites:
  - page: gcd-shift-identity.md
    why: "to see why the gcd condition holds automatically."
---

# Bertrand's Postulate

## Idea

Given \(x\), you can always add some \(y\) with \(1 \le y \le x\) and \(\gcd(y, x) = 1\) so that \(x + y\) is prime. The gcd condition is automatic, and the answer always exists.

## Statement

**Bertrand's postulate.** For every integer \(x \ge 1\) there is a prime \(p\) with

\[
x < p \le 2x.
\]

Set \(y = p - x\). Then \(1 \le y \le x\) and \(x + y = p\) is prime.

## Why the gcd condition is free

\[
\gcd(y, x) = \gcd(x + y, x) = \gcd(p, x).
\]

Since \(p\) is prime and \(p > x\), \(p\) does not divide \(x\), so \(\gcd(p, x) = 1\). Every prime in \((x, 2x]\) gives a valid \(y\). See [GCD Shift Identity](gcd-shift-identity.md).

## Finding y

- **Smallest y:** walk up from \(x + 1\) and stop at the first prime.
- **Largest y:** walk down from \(2x\) and stop at the first prime. Bertrand guarantees you hit one before reaching \(x\).

!!! note "Edge case"
    \(2x\) is even, so for \(x \ge 2\) the largest prime is at most \(2x - 1\). Only \(x = 1\) gives \(p = 2 = 2x\).

## Complexity

Prime gaps are small in practice (at most a few hundred for numbers up to \(10^9\)), so either walk tests only a few hundred candidates.

- \(n \le 10^{12}\): trial division up to \(\sqrt{n}\) per candidate is fine.
- Larger \(n\): use deterministic Miller-Rabin.
- Many queries with a small limit: sieve once up to \(2 \cdot \max x\).

## Implementation

Prints the smallest and the largest valid \(y\) for each test case.

```cpp title="bertrand.cpp"
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

bool isPrime(ll n) {
    if (n < 2) return false;
    for (ll d = 2; d * d <= n; d++)
        if (n % d == 0) return false;
    return true;
}

void solve() {
    ll x;
    cin >> x;

    ll lo = x + 1;
    while (!isPrime(lo)) lo++;   // smallest prime > x

    ll hi = 2 * x;
    while (!isPrime(hi)) hi--;   // largest prime <= 2x

    cout << lo - x << ' ' << hi - x << '\n';
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int t;
    cin >> t;
    while (t--) solve();
}
```

??? tip "Large x (up to 1e18): swap in deterministic Miller-Rabin"
    ```cpp title="is_prime_mr.cpp"
    ll power(ll a, ll e, ll m) {
        ll r = 1;
        a %= m;
        for (; e; e >>= 1, a = (__int128)a * a % m)
            if (e & 1) r = (__int128)r * a % m;
        return r;
    }

    bool isPrime(ll n) {
        if (n < 2) return false;
        for (ll p : {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37})
            if (n % p == 0) return n == p;

        ll d = n - 1;
        int s = 0;
        while (d % 2 == 0) d /= 2, s++;

        for (ll a : {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37}) {
            ll x = power(a, d, n);
            if (x == 1 || x == n - 1) continue;
            bool composite = true;
            for (int i = 1; i < s && composite; i++) {
                x = (__int128)x * x % n;
                if (x == n - 1) composite = false;
            }
            if (composite) return false;
        }
        return true;
    }
    ```
