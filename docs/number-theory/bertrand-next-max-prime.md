# Next / Max Prime via Bertrand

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

Since \(p\) is prime and \(p > x\), \(p\) does not divide \(x\), so \(\gcd(p, x) = 1\). Every prime in \((x, 2x]\) gives a valid \(y\). See [gcd(a + b, a) = gcd(b, a)](gcd-shift.md).

## Variant 1: smallest such prime (next prime)

Walk **up** from \(x + 1\) and stop at the first prime.

## Variant 2: largest such prime

Walk **down** from \(2x\) and stop at the first prime. Bertrand guarantees you hit one before reaching \(x\).

!!! note "Edge case"
    \(2x\) is even, so for \(x \ge 2\) the answer is at most \(2x - 1\). Only \(x = 1\) gives \(p = 2 = 2x\).

## Complexity

Prime gaps are small in practice (at most a few hundred for numbers up to \(10^9\)), so either walk tests only a few hundred candidates.

- \(n \le 10^{12}\): trial division up to \(\sqrt{n}\) per candidate is fine.
- Larger \(n\): use deterministic Miller-Rabin.
- Many queries with a small limit: sieve once up to \(2 \cdot \max x\).

## Implementation

```cpp
bool isPrime(long long n) {
    if (n < 2) return false;
    for (long long d = 2; d * d <= n; d++)
        if (n % d == 0) return false;
    return true;
}

// smallest y in [1, x] with x + y prime
long long minY(long long x) {
    for (long long p = x + 1; p <= 2 * x; p++)
        if (isPrime(p)) return p - x;
    return -1; // unreachable by Bertrand
}

// largest y in [1, x] with x + y prime
long long maxY(long long x) {
    for (long long p = 2 * x; p > x; p--)
        if (isPrime(p)) return p - x;
    return -1; // unreachable by Bertrand
}
```

## Problems

- _Add the problem link where you found this._
