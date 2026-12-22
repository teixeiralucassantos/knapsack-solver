# knapsack-solver

0/1 knapsack via dynamic programming, built entirely from scratch,
with reconstruction of the actual chosen items - not just the
optimal total value.

## Decisions worth knowing

- **Item reconstruction walks the DP table backward**, checking at
  each row whether the best achievable value differs from what was
  achievable without that item one row up - the exact same
  comparison the forward pass itself made when deciding whether
  including the item improved on leaving it out. This guarantees
  the reconstructed list's value and weight sums can never disagree
  with the table's own reported optimum, since both come from
  reading the same decisions.
- **Row 0 (no items available) and column 0 (zero capacity) are
  both left at their default value of 0** rather than special-cased
  - there is genuinely nothing to choose in either situation, so no
  separate branch is needed to handle them correctly.
- **An item that doesn't fit in the remaining capacity is simply
  skipped in the comparison** (not a value of `-infinity` injected
  into the "take it" branch) - "not taking it" is always a valid
  fallback, so the DP recurrence only ever needs to additionally
  consider "taking it" when that's actually a legal choice.

## Usage

```python
from knapsack_solver import Item, solve

gear = [Item("tent", weight=4, value=9), Item("stove", weight=2, value=6)]
solution = solve(gear, capacity=5)
solution.total_value      # 9
solution.chosen_items     # [Item(name='tent', weight=4, value=9)]
```

## Tests

`pytest` (12 tests) plus an end-to-end demo: packing a hiking
backpack with the most valuable gear within a weight limit,
confirming an item far too heavy to ever be worth including is
correctly excluded, and 30 random small instances cross-checked
exactly against the true brute-force optimum.

- `test_many_random_small_instances_match_the_true_brute_force_optimum`
  and the demo's 30-instance stress check are the strongest
  available correctness check: they confirm both the DP
  recurrence's reported optimal value AND the reconstructed item
  list's own value/weight sums agree exactly with exhaustive search
  - a bug in reconstruction alone (reporting the right value but the
  wrong items) would show up here even if the table itself were
  correct.

## Known limitations

- Weights and capacity must be non-negative integers (the DP table
  is indexed by weight, so fractional weights aren't supported
  directly - they would need to be rescaled to integers first).
- Time and space are both O(n × capacity); this is impractical for
  a very large capacity value, which is the standard, well-known
  limitation of the DP approach to this NP-hard problem (it is
  pseudo-polynomial, not polynomial in the input's bit length).
