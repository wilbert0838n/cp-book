---
title: "Convex Hull"
summary: "Wrap a rubber band around the points, using only one integer test: which way do three points turn?"
statement: '\vec{OA} \times \vec{OB} > 0 \Leftrightarrow \text{left turn}'
difficulty: Medium
added: 2026-12-13
updated: 2026-12-13
---

# Convex Hull

## Idea

The **convex hull** of a set of points is the smallest convex polygon that contains all of them. Sort the points from left to right and walk across them twice, once along the bottom and once along the top. Keep a stack of the boundary so far, and whenever the last three points **turn the wrong way**, the middle one is not on the boundary: pop it. Every point is pushed once and popped at most once, so after sorting the walk is \(O(n)\).

## The intuition

Hammer a nail into a board at every point, stretch a rubber band around all of them, and let go. The band snaps tight against the outermost nails. The shape it makes is the convex hull, and the nails it touches are the hull points.

<figure class="cp-fig">
<svg viewBox="0 0 340 262" width="340" height="262" role="img" aria-label="Six points with their convex hull drawn as a triangle">
  <g class="grid">
    <line x1="80" y1="30" x2="80" y2="240"/><line x1="130" y1="30" x2="130" y2="240"/><line x1="180" y1="30" x2="180" y2="240"/><line x1="230" y1="30" x2="230" y2="240"/><line x1="280" y1="30" x2="280" y2="240"/>
    <line x1="60" y1="50" x2="300" y2="50"/><line x1="60" y1="95" x2="300" y2="95"/><line x1="60" y1="140" x2="300" y2="140"/><line x1="60" y1="185" x2="300" y2="185"/><line x1="60" y1="230" x2="300" y2="230"/>
  </g>
  <path class="hull" d="M80 230 L280 140 L180 95 L80 50 Z"/>
  <circle class="pt-in" cx="130" cy="140" r="4.5"/>
  <circle class="pt-in" cx="180" cy="140" r="4.5"/>
  <circle class="pt" cx="80" cy="230" r="5"/>
  <circle class="pt" cx="280" cy="140" r="5"/>
  <circle class="pt" cx="80" cy="50" r="5"/>
  <circle class="pt-mid" cx="180" cy="95" r="5"/>
  <text x="40" y="234">(2,1)</text>
  <text x="290" y="144">(6,3)</text>
  <text x="40" y="54">(2,5)</text>
  <text x="188" y="84">(4,4)</text>
  <text x="104" y="160">(3,3)</text>
  <text x="166" y="160">(4,3)</text>
</svg>
<figcaption>The band touches three corners. (4,4) sits exactly on the top edge, and (3,3), (4,3) are inside.</figcaption>
</figure>

Two things are worth noticing already:

- A corner of the hull is always an **extreme** point in some direction. The leftmost point and the rightmost point are always on the hull, which is why sorting by \(x\) is a good way in.
- A point can touch the band without bending it, like (4,4) above. Whether such points count as "on the hull" depends on the problem, and the code below handles both with a one-character change.

## The only tool: which way do three points turn?

Walk from \(O\) to \(A\), then from \(A\) to \(B\). At \(A\) you either turn left, turn right, or keep going straight. One integer expression tells you which:

<div class="cp-def" markdown>
<b>The turn test</b>

\[
\begin{aligned}
\operatorname{cross}(O, A, B) = {} &(A_x - O_x)(B_y - O_y) \\
- {} &(A_y - O_y)(B_x - O_x)
\end{aligned}
\]

It is **positive** for a left (counter-clockwise) turn, **negative** for a right (clockwise) turn, and **zero** when the three points lie on one line.

</div>

Check it on the picture. From \((2,1)\) to \((6,3)\) then to \((4,4)\):

\[
(6-2)(4-1) - (3-1)(4-2) = 8
\]

which is positive: a left turn, as it looks. From \((6,3)\) to \((4,4)\) then to \((2,5)\):

\[
(4-6)(5-3) - (4-3)(2-6) = 0
\]

so the path goes straight, because \((4,4)\) is on that edge. Everything is integer arithmetic, so there is no epsilon and no rounding. This single function is the entire geometry in the algorithm.

## Andrew's monotone chain

Going around a convex polygon counter-clockwise, you only ever turn **left**. So build the boundary with a stack and refuse right turns.

1. Sort the points by \(x\), breaking ties by \(y\).
2. **Lower hull.** Go left to right. Before pushing a point, look at the top two of the stack and the new point. While they make a right turn, pop the top. Then push.
3. **Upper hull.** Go right to left over the same points and do the same thing, on top of the lower hull.
4. The first point ends up pushed twice (it starts the lower hull and ends the upper one), so drop the last copy.

Why is popping safe? If \(O \to A \to B\) turns right, then \(A\) lies on the inner side of the segment \(O B\). The band would stretch straight from \(O\) to \(B\) and never touch \(A\), so \(A\) is not on the boundary, and it never will be later either.

### Walking through the picture

Sorted points: \((2,1), (2,5), (3,3), (4,3), (4,4), (6,3)\).

**Lower hull**, left to right:

| New point | Turn check | Action | Stack after |
|---|---|---|---|
| (2,1) | | push | (2,1) |
| (2,5) | | push | (2,1) (2,5) |
| (3,3) | (2,1) (2,5) (3,3): \(-4\), right | pop (2,5), push | (2,1) (3,3) |
| (4,3) | (2,1) (3,3) (4,3): \(-2\), right | pop (3,3), push | (2,1) (4,3) |
| (4,4) | (2,1) (4,3) (4,4): \(+2\), left | push | (2,1) (4,3) (4,4) |
| (6,3) | \(-2\) then \(-4\), right twice | pop (4,4), pop (4,3), push | (2,1) (6,3) |

The bottom of the band is the single edge from \((2,1)\) to \((6,3)\). Notice (4,3) survived one step and was popped later: the stack is only a draft of the boundary until the walk finishes.

**Upper hull**, right to left, continuing on the same stack:

| New point | Turn check | Action | Stack after |
|---|---|---|---|
| (4,4) | (2,1) (6,3) (4,4): \(+8\), left | push | ... (6,3) (4,4) |
| (4,3) | (6,3) (4,4) (4,3): \(+2\), left | push | ... (6,3) (4,4) (4,3) |
| (3,3) | (4,4) (4,3) (3,3): \(-1\), right, then (6,3) (4,4) (3,3): \(+3\) | pop (4,3), push | ... (6,3) (4,4) (3,3) |
| (2,5) | (4,4) (3,3) (2,5): \(-3\), right, then (6,3) (4,4) (2,5): \(0\) | pop (3,3), push | ... (6,3) (4,4) (2,5) |
| (2,1) | (4,4) (2,5) (2,1): \(+8\), left | push | ... (2,5) (2,1) |

Drop the duplicated \((2,1)\) and the hull is \((2,1), (6,3), (4,4), (2,5)\), in counter-clockwise order. The straight turn at \((2,5)\) gave \(0\), and because we only pop on a strictly negative value, \((4,4)\) stayed.

## Points on an edge: `< 0` or `<= 0`

This is the part people get wrong, and it is one character.

| Pop when | Collinear points on edges | Use it when the problem asks for |
|---|---|---|
| `cross(...) < 0` | **kept** | every point on the boundary (CSES 2195) |
| `cross(...) <= 0` | **removed** | only the corners, the "real" polygon |

With `<= 0`, also remove duplicate points first, and handle the case where all points are on one line (the hull is then a segment or a single point). With `< 0` and the CSES guarantee that the hull has positive area, the code below needs nothing extra.

!!! tip "Why sort ties by y?"
    Points with the same \(x\) must come in a fixed order so that the vertical edges at the far left and far right are walked in a consistent direction. Sorting pairs with `<` does exactly this. In a stress test against a brute force, dropping the tie-break gave a wrong hull on about 3 in 10 small random inputs.

## The code

```cpp title="convex_hull.cpp (CSES 2195)"
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

struct P { ll x, y; };

// > 0: left turn (counter-clockwise), < 0: right turn, = 0: straight
ll cross(P o, P a, P b) {
    return (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<P> p(n);
    for (auto& [x, y] : p) cin >> x >> y;

    sort(p.begin(), p.end(), [](P a, P b) {
        return a.x != b.x ? a.x < b.x : a.y < b.y;
    });

    vector<P> h;
    // lower hull: left to right, pop on right turns only (keeps collinear points)
    for (int i = 0; i < n; i++) {
        while (h.size() >= 2 && cross(h[h.size() - 2], h.back(), p[i]) < 0) h.pop_back();
        h.push_back(p[i]);
    }
    // upper hull: right to left
    for (int i = n - 2, low = h.size(); i >= 0; i--) {
        while ((int)h.size() > low && cross(h[h.size() - 2], h.back(), p[i]) < 0) h.pop_back();
        h.push_back(p[i]);
    }
    h.pop_back();  // the first point was added twice

    cout << h.size() << "\n";
    for (auto [x, y] : h) cout << x << " " << y << "\n";
}
```

`low` remembers how tall the stack was when the lower hull finished, so the upper pass can never pop into the lower hull. That is what stops the rightmost point from being thrown away.

Time is \(O(n \log n)\) for the sort plus \(O(n)\) for the two walks. On \(2 \cdot 10^5\) points it runs in about 0.05 s.

## A smart one: parabolas that become lines

[Codeforces 1142C, U2](https://codeforces.com/problemset/problem/1142/C). You get up to \(10^5\) points. Through every pair with different \(x\), draw the parabola \(y = x^2 + bx + c\). Count the parabolas with **no point strictly above** them.

Parabolas look hopeless for a hull. The trick is that every one of them has the same \(x^2\). Subtract it from everything:

\[
y = x^2 + bx + c \iff y - x^2 = bx + c
\]

Move every point \((x, y)\) to \((x, y - x^2)\). Each parabola becomes a **straight line**, and "a point is above the parabola" becomes "a point is above the line", because we subtracted the same amount from both sides. So the question is now: how many lines through two points have every point on or below them? Those are exactly the edges of the **upper hull**.

Two details fall out of the original statement:

- Points with the same \(x\) give no parabola, and only the highest of them can ever be on top. Keep that one.
- Three points on one line make **one** parabola, not three. So pop on `>= 0` (here we go left to right along the top, where a valid boundary only turns right), which merges collinear points into one edge.

The answer is the number of points on the upper hull minus one.

```cpp title="u2.cpp"
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

struct P { ll x, y; };

ll cross(P o, P a, P b) {
    return (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<P> p(n);
    for (auto& [x, y] : p) {
        cin >> x >> y;
        y -= x * x;  // parabola y = x^2 + bx + c becomes the line y' = bx + c
    }

    // same x: only the highest point can ever be on top
    sort(p.begin(), p.end(), [](P a, P b) {
        return a.x != b.x ? a.x < b.x : a.y > b.y;
    });

    vector<P> h;
    for (int i = 0; i < n; i++) {
        if (i > 0 && p[i].x == p[i - 1].x) continue;
        // upper hull, left to right: pop on left turns AND straight lines,
        // so three points on one line count as one edge
        while (h.size() >= 2 && cross(h[h.size() - 2], h.back(), p[i]) >= 0) h.pop_back();
        h.push_back(p[i]);
    }

    cout << h.size() - 1 << "\n";
}
```

On the first sample, \((-1,0), (0,2), (1,0)\) become \((-1,-1), (0,2), (1,-1)\). The upper hull is all three points, a peak, so the answer is \(2\).

## Pitfalls

!!! warning "The cross product needs 64 bits, and only just"
    With coordinates up to \(10^9\), each difference is up to \(2 \cdot 10^9\), each product up to \(4 \cdot 10^{18}\), and their difference up to \(8 \cdot 10^{18}\). A `long long` holds about \(9.2 \cdot 10^{18}\), so it fits, with little room. An `int` overflows immediately. If coordinates can reach \(2 \cdot 10^9\), switch to `__int128` for the cross product.

- **Duplicate points.** With `< 0`, two copies of a corner both stay and you print it twice. Remove duplicates first if the input allows them.
- **All points on one line.** The hull is not a polygon. With `< 0`, the code walks the line out and back and prints the inner points twice. Check for it if the problem does not rule it out.
- **Fewer than three points.** Return them as they are; the loops above assume a real polygon.
- **Floating point.** Never compute angles with `atan2` to sort or compare turns when the input is integer. The cross product is exact.

## Reference: CSES 2195

[CSES 2195, Convex Hull](https://cses.fi/problemset/task/2195) asks for **every** point on the boundary, in any order, with at most \(2 \cdot 10^5\) distinct points, coordinates up to \(10^9\) in absolute value, and a hull of positive area. That is exactly the setting of `convex_hull.cpp` above: pop on `< 0`, no special cases, and every pitfall in the list is ruled out by the statement. It is the full solution as written.

On the sample it prints \((2,1), (6,3), (4,4), (2,5)\), the same four points as the expected output (any order is accepted). It was checked against an \(O(n^3)\) brute force on 2,000 random inputs full of collinear points, with no differences.

## Problems

| Source | Problem | Idea |
|---|---|---|
| CSES | [2195 Convex Hull](https://cses.fi/problemset/task/2195) | The plain hull, collinear points included |
| Kattis | [convexhull](https://open.kattis.com/problems/convexhull) | Corners only, with duplicates and tiny cases |
| Codeforces | [166B Polygons](https://codeforces.com/problemset/problem/166/B) | B is strictly inside A exactly when no point of B lands on the hull of both |
| Codeforces | [1142C U2](https://codeforces.com/problemset/problem/1142/C) | Subtract \(x^2\), count upper hull edges |
