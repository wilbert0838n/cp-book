# gcd(a + b, a) = gcd(b, a)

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

- Proving a gcd condition is automatic, as in [Next / Max Prime via Bertrand](bertrand-next-max-prime.md).
- \(\gcd(a_1 + x, a_2 + x, \dots, a_n + x) = \gcd(a_1 + x, a_2 - a_1, \dots, a_n - a_1)\), which turns a query for many values of \(x\) into one precomputed gcd of differences.
- \(\gcd(n, n + 1) = 1\): consecutive integers are always coprime.

## Implementation

```cpp
// gcd of (a[i] + x) for all i, for many x, in O(1) each after O(n) setup
long long g = 0;
for (int i = 1; i < n; i++) g = gcd(g, llabs(a[i] - a[0]));
auto query = [&](long long x) { return gcd(a[0] + x, g); };
```

## Problems

- _Add problem links here._
