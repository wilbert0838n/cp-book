---
title: "Binary Lifting"
summary: "Store the jumps of length 1, 2, 4, 8 and so on, and any number of steps becomes a handful of lookups."
statement: 'f^{2k}(v) = f^{k}(f^{k}(v))'
difficulty: Medium
added: 2026-12-25
updated: 2026-12-25
---

# Binary Lifting

## Idea

Suppose every position has exactly **one** next position, and you need to know where you end up after \(k\) moves. Walking takes \(k\) steps, which is hopeless when \(k\) is a billion. Instead, precompute where you land after 1, 2, 4, 8, ... moves. Any \(k\) is a sum of powers of two, so any walk becomes **about \(\log_2 k\) big jumps** at most: 30 for a billion.

## The intuition

You have to climb exactly 13 stairs, but you own magic boots that can jump 1, 2, 4 or 8 stairs at once. You don't take 13 steps. You notice that \(13 = 1 + 4 + 8\) and take three jumps.

<figure class="cp-fig">
<svg viewBox="0 0 340 140" width="340" height="140" role="img" aria-label="A walk of 13 moves split into jumps of 1, 4 and 8">
  <line class="grid" x1="14" y1="104" x2="326" y2="104"/>
  <g class="tick"><line x1="14" y1="100" x2="14" y2="108"/><line x1="38" y1="100" x2="38" y2="108"/><line x1="62" y1="100" x2="62" y2="108"/><line x1="86" y1="100" x2="86" y2="108"/><line x1="110" y1="100" x2="110" y2="108"/><line x1="134" y1="100" x2="134" y2="108"/><line x1="158" y1="100" x2="158" y2="108"/><line x1="182" y1="100" x2="182" y2="108"/><line x1="206" y1="100" x2="206" y2="108"/><line x1="230" y1="100" x2="230" y2="108"/><line x1="254" y1="100" x2="254" y2="108"/><line x1="278" y1="100" x2="278" y2="108"/><line x1="302" y1="100" x2="302" y2="108"/><line x1="326" y1="100" x2="326" y2="108"/></g>
  <path class="arc" d="M14 104 Q26 78 38 104"/>
  <path class="arc" d="M38 104 Q86 34 134 104"/>
  <path class="arc" d="M134 104 Q230 -20 326 104"/>
  <circle class="pt" cx="14" cy="104" r="5"/>
  <circle class="pt-mid" cx="38" cy="104" r="5"/>
  <circle class="pt-mid" cx="134" cy="104" r="5"/>
  <circle class="pt" cx="326" cy="104" r="5"/>
  <text x="26" y="82" text-anchor="middle">+1</text>
  <text x="86" y="60" text-anchor="middle">+4</text>
  <text x="230" y="33" text-anchor="middle">+8</text>
  <text x="14" y="128" text-anchor="middle">0</text>
  <text x="38" y="128" text-anchor="middle">1</text>
  <text x="134" y="128" text-anchor="middle">5</text>
  <text x="326" y="128" text-anchor="middle">13</text>
</svg>
<figcaption>13 moves in three jumps, because 13 is 1101 in binary.</figcaption>
</figure>

The boots cost almost nothing to make, because each jump is built from the previous one. To move 8, move 4 and then move 4 again. That is the whole technique:

<div class="cp-def" markdown>
<b>The rule</b>

Let `up[j][v]` be where you land from \(v\) after \(2^j\) moves. Then `up[0]` is the given next position, and

```cpp
up[j][v] = up[j - 1][ up[j - 1][v] ];
```

Half the jump, then the other half from wherever that left you.

</div>

## A small example

Five rooms, where each room sends you to one other room: \(1 \to 2 \to 3 \to 4 \to 5 \to 3\). Each row below is made by applying the row above it twice.

| Start in room | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| after 1 move | 2 | 3 | 4 | 5 | 3 |
| after 2 moves | 3 | 4 | 5 | 3 | 4 |
| after 4 moves | 5 | 3 | 4 | 5 | 3 |

Take room 1 in the "4 moves" row. Two moves from room 1 land in room 3, and two moves from room 3 land in room 5. So the entry is 5.

Now a question: **where does room 1 lead after 5 moves?** Since \(5 = 1 + 4\), read one entry from the first row and one from the last:

- 1 move from room 1 lands in room 2.
- 4 moves from room 2 land in room 3.

Walking it slowly gives \(1 \to 2 \to 3 \to 4 \to 5 \to 3\), the same room.

## The template

Give it an array `nxt` and the longest jump you will ever ask for. Nothing in it knows about trees, rooms or time, so it works for any problem where each state has one next state.

```cpp title="lift.h"
struct Lift {
    int LOG;
    vector<vector<int>> up;  // up[j][v] = v after 2^j moves

    // nxt[v] = v after 1 move, maxK = longest jump you need
    Lift(const vector<int>& nxt, ll maxK) {
        LOG = 1;
        while ((1LL << LOG) <= maxK) LOG++;
        up.assign(LOG, nxt);
        for (int j = 1; j < LOG; j++)
            for (int v = 0; v < (int)nxt.size(); v++)
                up[j][v] = up[j - 1][up[j - 1][v]];
    }

    // where v lands after exactly k moves
    int jump(int v, ll k) const {
        for (int j = 0; k > 0; j++, k >>= 1)
            if (k & 1) v = up[j][v];
        return v;
    }

    // move while ok(next stop): {last stop, moves made}
    template <class F>
    pair<int, ll> climb(int v, F ok) const {
        ll moves = 0;
        for (int j = LOG - 1; j >= 0; j--)
            if (ok(up[j][v])) v = up[j][v], moves += 1LL << j;
        return {v, moves};
    }
};
```

Building takes \(O(n \log K)\) time and memory for a longest jump \(K\). Each `jump` or `climb` takes \(O(\log K)\).

There are only two questions you ever ask it:

- **`jump(v, k)`**: I know how many moves. Where do I land?
- **`climb(v, ok)`**: I know when to stop. How far can I go?

## What to put in `nxt`

This is the only creative part. Find the "one next thing" in your problem, and the template does the rest.

| Problem | Next of \(v\) | You can ask |
|---|---|---|
| Repeating one operation | where \(v\) is sent | position after \(k\) rounds |
| A rooted tree | the parent of \(v\) (root points to itself) | \(k\)-th ancestor, lowest common ancestor |
| Intervals, schedules | when the best next interval ends | how many fit in a time range |
| Greedy array scan | where the next block starts | how many blocks cover \([l, r]\) |

## Known number of moves: `jump`

[CSES 1750, Planets Queries I](https://cses.fi/problemset/task/1750). Each planet has one teleporter. For each query, start at planet \(x\) and use teleporters \(k\) times, with \(k\) up to \(10^9\). This is the template with nothing added.

```cpp title="planets.cpp"
// paste Lift here

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, q;
    cin >> n >> q;
    vector<int> nxt(n);
    for (int& x : nxt) cin >> x, x--;

    Lift lift(nxt, 1e9);
    while (q--) {
        int x, k;
        cin >> x >> k;
        cout << lift.jump(x - 1, k) + 1 << '\n';
    }
}
```

## Known stopping point: `climb`

Sometimes you don't know \(k\). You know a limit you must not cross, and you want to go as far as possible. Try the **biggest** jump first. If it stays within the limit, take it. If it overshoots, skip it and try half of it. Each size is tried once.

[CSES 1664, Movie Festival Queries](https://cses.fi/problemset/task/1664) shows this without a tree in sight. You arrive at time \(a\) and leave at time \(b\). What is the most movies you can watch in full?

The greedy choice is to always watch the movie that **ends earliest** among those you can still catch. So from any time \(t\) there is exactly one next time: the moment that movie ends. That is our `nxt[t]`, and each move is one movie watched.

With movies \([2,5], [6,10], [4,7], [9,10]\) and a visit from 2 to 10, the walk is \(2 \to 5 \to 10\). One more move would leave the festival, so the answer is 2.

```cpp title="movies.cpp"
// paste Lift here

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    const int T = 1000001;  // past every time: "no movie left"
    int n, q;
    cin >> n >> q;

    // nxt[t] = earliest end among movies starting at t or later
    vector<int> nxt(T + 1, T);
    for (int i = 0; i < n; i++) {
        int a, b;
        cin >> a >> b;
        nxt[a] = min(nxt[a], b);
    }
    for (int t = T - 1; t >= 0; t--)
        nxt[t] = min(nxt[t], nxt[t + 1]);

    Lift lift(nxt, n);
    while (q--) {
        int a, b;
        cin >> a >> b;
        auto inTime = [&](int t) { return t <= b; };
        cout << lift.climb(a, inTime).second << '\n';
    }
}
```

!!! warning "The condition may flip only once"
    `climb` is correct only when `ok` is true for a while and then false **forever**. Here time only increases, so once \(t > b\) it stays that way. If `ok` could turn true again later, a big jump might land beyond the first failure without noticing it.

## Two walkers at once: lowest common ancestor

[CSES 1688, Company Queries II](https://cses.fi/problemset/task/1688). In a company tree, find the lowest common boss of \(a\) and \(b\).

1. Lift the deeper one until both are at the same depth. That is a `jump` by the depth difference.
2. If they are now the same person, that is the answer.
3. Otherwise lift both together, biggest jump first, but only when they land on **different** people. Landing on the same person might mean you went too high.
4. When no jump is left, both stand directly below the meeting point. Their boss is the answer.

```cpp title="lca.cpp"
// paste Lift here

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, q;
    cin >> n >> q;
    // the root is its own boss
    vector<int> boss(n, 0), dep(n, 0);
    for (int v = 1; v < n; v++) {
        cin >> boss[v];
        boss[v]--;
        dep[v] = dep[boss[v]] + 1;  // boss[v] < v, already done
    }

    Lift lift(boss, n);
    while (q--) {
        int a, b;
        cin >> a >> b;
        a--, b--;
        if (dep[a] < dep[b]) swap(a, b);
        a = lift.jump(a, dep[a] - dep[b]);  // same depth now
        if (a != b) {
            for (int j = lift.LOG - 1; j >= 0; j--)
                if (lift.up[j][a] != lift.up[j][b])
                    a = lift.up[j][a], b = lift.up[j][b];
            a = boss[a];  // both were just below the answer
        }
        cout << a + 1 << '\n';
    }
}
```

## Collecting something on the way

A jump can also remember what it passed over: a sum, a minimum, a maximum, a gcd. Next to `up[j][v]`, keep `val[j][v]`, everything collected during those \(2^j\) moves. It doubles the same way: the first half combined with the second half.

```cpp title="lift_value.h"
template <class T, class Op>
struct LiftValue {
    int LOG;
    Op op;
    vector<vector<int>> up;  // up[j][v]  = v after 2^j moves
    vector<vector<T>> val;   // val[j][v] = collected on the way

    // cost[v] = what you collect on the move v -> nxt[v]
    LiftValue(const vector<int>& nxt, const vector<T>& cost, ll maxK, Op op)
        : op(op) {
        LOG = 1;
        while ((1LL << LOG) <= maxK) LOG++;
        up.assign(LOG, nxt);
        val.assign(LOG, cost);
        for (int j = 1; j < LOG; j++)
            for (int v = 0; v < (int)nxt.size(); v++) {
                int mid = up[j - 1][v];
                up[j][v] = up[j - 1][mid];
                val[j][v] = op(val[j - 1][v], val[j - 1][mid]);
            }
    }

    // after k moves: {where v lands, res + everything collected}
    pair<int, T> jump(int v, ll k, T res) const {
        for (int j = 0; k > 0; j++, k >>= 1)
            if (k & 1) {
                res = op(res, val[j][v]);  // collect first
                v = up[j][v];              // then move
            }
        return {v, res};
    }
};
```

`op` can be anything where grouping does not matter, meaning `op(op(a, b), c)` equals `op(a, op(b, c))`. The order of the arguments is kept, so it also works for things like string hashes or matrices, where `op(a, b)` and `op(b, a)` differ.

[Codeforces 702E](https://codeforces.com/problemset/problem/702/E) asks for both the sum and the minimum of the weights on a walk of \(k\) arcs from every vertex, with \(k\) up to \(10^{10}\). Carry both in one struct:

```cpp title="paths.cpp"
// paste LiftValue here

struct Info { ll sum, mn; };

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    ll k;
    cin >> n >> k;
    vector<int> f(n);
    vector<Info> w(n);
    for (int& x : f) cin >> x;
    for (auto& [sum, mn] : w) cin >> sum, mn = sum;

    auto merge = [](Info a, Info b) {
        return Info{a.sum + b.sum, min(a.mn, b.mn)};
    };
    LiftValue lift(f, w, k, merge);

    for (int v = 0; v < n; v++) {
        auto [sum, mn] = lift.jump(v, k, Info{0, LLONG_MAX}).second;
        cout << sum << ' ' << mn << '\n';
    }
}
```

## When everyone jumps the same distance

If every start uses the same \(k\), you don't need to store all the rows. Keep only the current one and overwrite it, which brings memory down to \(O(n)\).

[ABC 488 D, Moving Rooms](https://atcoder.jp/contests/abc488/tasks/abc488_d): person \(i\) starts in room \(i\), and everyone in room \(i\) moves to room \(P_i\) at the same time, again and again. Count the pairs who can ever share a room.

Once two people share a room, they move together forever. So make at least \(N\) moves and look at who is standing together. That is enough, because by then everyone is on a loop, and people on a loop keep the same gap between them. The code makes \(2^{18} = 262144\) moves, more than the largest \(N\) of 200000. Going past \(N\) is harmless, since pairs never separate.

```cpp title="rooms.cpp"
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<int> p(n);
    for (int& x : p) cin >> x, x--;

    // each round doubles the jump: 1, 2, 4, ..., 2^18 moves
    for (int t = 0; t < 18; t++) {
        vector<int> q(n);
        for (int v = 0; v < n; v++) q[v] = p[p[v]];
        p = q;
    }

    vector<ll> cnt(n, 0);
    for (int room : p) cnt[room]++;

    ll ans = 0;
    for (ll c : cnt) ans += c * (c - 1) / 2;
    cout << ans << '\n';
}
```

Note the separate array `q`. Writing into `p` directly would mix rooms that already hold the longer jump with rooms that still hold the shorter one.

## Pitfalls

- **Too few levels.** The largest jump you can make is \(2^{\text{LOG}} - 1\). Pass the real maximum \(k\), not \(n\), when the problem lets \(k\) be larger.
- **`int` for `k`.** With \(k\) up to \(10^{10}\) or \(10^{18}\), both `k` and the shift must be `long long`. Write `1LL << j`, not `1 << j`.
- **A state with no next.** Point it to itself, like the root of a tree, or to an extra "finished" state, like time `T` in the movie problem. Never leave `-1` in `nxt`, because it will be used as an index.
- **Self-loops with values.** If the root points to itself, jumping past it collects its cost again and again. Give that move a neutral cost: 0 for a sum, infinity for a minimum.
- **Memory.** \(2 \cdot 10^5\) states and 30 levels of `int` take 24 MB. With values of 16 bytes that grows to about 120 MB, so check the limit.
- **`nxt` that changes.** The table is built once. If the arrows change between queries, you need a different tool.

## Problems

| Source | Problem | Idea |
|---|---|---|
| CSES | [1750 Planets Queries I](https://cses.fi/problemset/task/1750) | `jump` and nothing else |
| CSES | [1688 Company Queries II](https://cses.fi/problemset/task/1688) | Lowest common ancestor |
| CSES | [1664 Movie Festival Queries](https://cses.fi/problemset/task/1664) | `climb` over time |
| AtCoder | [ABC 488 D Moving Rooms](https://atcoder.jp/contests/abc488/tasks/abc488_d) | Same jump for everyone, one row |
| Codeforces | [702E Analysis of Pathes in Functional Graph](https://codeforces.com/problemset/problem/702/E) | Carry a sum and a minimum |
