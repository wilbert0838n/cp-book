# vector::assign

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

Resetting arrays between test cases:

```cpp
vector<int> dist;
int t; cin >> t;
while (t--) {
    int n; cin >> n;
    dist.assign(n + 1, INF);   // fresh array of size n + 1, all INF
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
