---
title: "std::priority_queue and Heaps"
summary: "Max heap by default; flip the comparator for a min heap."
statement_code: "priority_queue<int, vector<int>, greater<>>"
difficulty: Easy
added: 2026-11-29
updated: 2026-11-29
---

# std::priority_queue and Heaps

## Idea

`std::priority_queue` is a binary heap. By default it is a **max heap**: `top()` is the largest element. For a **min heap**, pass `greater<>` as the comparator.

```cpp
priority_queue<int> mx;                                   // max heap
priority_queue<int, vector<int>, greater<int>> mn;        // min heap
```

## Operations

| Call | Does | Cost |
|---|---|--:|
| `pq.push(x)` / `pq.emplace(args)` | insert | \(O(\log n)\) |
| `pq.top()` | read the best element | \(O(1)\) |
| `pq.pop()` | remove the best element, returns nothing | \(O(\log n)\) |
| `pq.size()`, `pq.empty()` | size checks | \(O(1)\) |
| `priority_queue<int> pq(v.begin(), v.end())` | build from a range | \(O(n)\) |
| `pq = {}` | clear | \(O(n)\) |

There is no iteration, no `find`, no erase of an arbitrary element and no decrease-key.

## Pairs and tuples

Pairs compare by `first`, then by `second`. A min heap of pairs pops the smallest `first`, breaking ties by the smallest `second`.

```cpp
priority_queue<pair<int, int>, vector<pair<int, int>>, greater<>> pq;
pq.push({2, 7}); pq.push({1, 9}); pq.push({1, 3});
// pops (1, 3), then (1, 9), then (2, 7)
```

## Custom order

The comparator answers "does `a` go **below** `b`?". Returning `a > b` puts the smallest on top, which feels backwards from `sort`.

=== "Lambda"

    ```cpp
    // smallest .second on top
    auto cmp = [](const pair<int, int>& a, const pair<int, int>& b) {
        return a.second > b.second;
    };
    priority_queue<pair<int, int>, vector<pair<int, int>>, decltype(cmp)> pq(cmp);
    ```

=== "Struct with operator<"

    ```cpp
    struct Job {
        int deadline, id;
        // earliest deadline on top
        bool operator<(const Job& o) const { return deadline > o.deadline; }
    };
    priority_queue<Job> jobs;
    ```

=== "Negation trick"

    ```cpp
    // min heap of ints using the default max heap
    priority_queue<int> pq;
    pq.push(-x);
    int smallest = -pq.top();
    ```

## Heap algorithms on a vector

When you need the heap's storage, for example to iterate it, use the algorithms on a plain `vector`. They build a max heap by default and take the same comparator.

```cpp
vector<int> h = {3, 1, 4, 1, 5};
make_heap(h.begin(), h.end());                  // O(n), max at h[0]

h.push_back(9);
push_heap(h.begin(), h.end());                  // O(log n)

pop_heap(h.begin(), h.end());                   // moves max to h.back()
int top = h.back();
h.pop_back();
```

## Dijkstra

The pattern you will write most: a min heap of `{distance, node}` with lazy deletion. Instead of decrease-key, push a new pair and skip stale ones when they come out.

```cpp title="dijkstra.cpp"
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;
    vector<vector<pair<int, ll>>> adj(n + 1);
    for (int i = 0; i < m; i++) {
        int a, b; ll w;
        cin >> a >> b >> w;
        adj[a].push_back({b, w});
    }

    const ll INF = LLONG_MAX;
    vector<ll> dist(n + 1, INF);
    priority_queue<pair<ll, int>, vector<pair<ll, int>>, greater<>> pq;
    dist[1] = 0;
    pq.push({0, 1});

    while (!pq.empty()) {
        auto [d, u] = pq.top();
        pq.pop();
        if (d != dist[u]) continue;          // stale entry, skip
        for (auto [v, w] : adj[u])
            if (d + w < dist[v]) {
                dist[v] = d + w;
                pq.push({dist[v], v});
            }
    }

    for (int i = 1; i <= n; i++) cout << dist[i] << " \n"[i == n];
}
```

## Pitfalls

- `top()` or `pop()` on an empty queue is undefined behaviour. Check `empty()` first.
- `pop()` returns `void`. Read `top()` before popping.
- Use `ll` for distances. Summing `int` weights overflows on long paths.
- Need the minimum **and** maximum, or to erase a specific value? Use `multiset` instead: `*s.begin()`, `*s.rbegin()` and `s.erase(s.find(x))`, all \(O(\log n)\).

## Problems

| Source | Problem |
|---|---|
| CSES | [Shortest Routes I](https://cses.fi/problemset/task/1671) |
| CSES | [Room Allocation](https://cses.fi/problemset/task/1164) |
