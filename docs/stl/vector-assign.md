---
title: "std::vector::assign"
summary: "Replace the contents and resize in one call."
statement_code: "v.assign(n, val)"
difficulty: Easy
added: 2026-11-27
updated: 2026-11-27
---

# std::vector::assign

## Idea

`assign` throws away the current contents of a vector and fills it with new ones. The size becomes whatever you assigned.

## Forms

```cpp
vector<int> v = {1, 2, 3};

v.assign(5, 0);                // {0, 0, 0, 0, 0}   n copies of a value
v.assign(a.begin(), a.end());  // copy of a range from another container
v.assign({7, 8, 9});           // {7, 8, 9}         initializer list
```

## Why it is useful in CP

Resetting arrays between test cases, shown here with a BFS on a fresh graph each test:

```cpp title="bfs_reset.cpp"
#include <bits/stdc++.h>
using namespace std;

const int INF = 1e9;
vector<vector<int>> adj;
vector<int> dist;

void solve() {
    int n, m;
    cin >> n >> m;

    adj.assign(n + 1, {});        // clear graph
    dist.assign(n + 1, INF);      // reset distances

    for (int i = 0; i < m; i++) {
        int u, v;
        cin >> u >> v;
        adj[u].push_back(v);
        adj[v].push_back(u);
    }

    queue<int> q;
    dist[1] = 0;
    q.push(1);
    while (!q.empty()) {
        int u = q.front(); q.pop();
        for (int v : adj[u])
            if (dist[v] == INF) {
                dist[v] = dist[u] + 1;
                q.push(v);
            }
    }

    for (int i = 1; i <= n; i++)
        cout << (dist[i] == INF ? -1 : dist[i]) << " \n"[i == n];
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int t;
    cin >> t;
    while (t--) solve();
}
```

It can reuse the vector's existing capacity, so repeated resets across test cases do not keep reallocating.

## Compared with the alternatives

| Call | Size after | Old elements |
|---|---|---|
| `v.assign(n, val)` | `n` | all replaced by `val` |
| `v = vector<int>(n, val)` | `n` | all replaced (builds a temporary first) |
| `v.resize(n, val)` | `n` | **kept**; only new slots get `val` |
| `fill(v.begin(), v.end(), val)` | unchanged | all replaced by `val` |

!!! warning "Common bug"
    `resize` does **not** reset old values. Using it to clear a `visited` array between test cases leaves stale `true` entries.
