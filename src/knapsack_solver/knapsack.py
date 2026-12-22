"""0/1 knapsack via dynamic programming, built from scratch: given
items each with a weight and a value, find the subset with the
highest total value that fits within a weight capacity, where each
item can be taken at most once (the "0/1" in the name - as opposed
to the fractional or unbounded variants)."""

from __future__ import annotations

from dataclasses import dataclass

__all__ = ["Item", "Solution", "solve"]


@dataclass(frozen=True)
class Item:
    name: str
    weight: int
    value: int


@dataclass(frozen=True)
class Solution:
    total_value: int
    total_weight: int
    chosen_items: list[Item]


def solve(items: list[Item], capacity: int) -> Solution:
    if capacity < 0:
        raise ValueError("capacity must not be negative")
    if any(item.weight < 0 or item.value < 0 for item in items):
        raise ValueError("item weight and value must not be negative")

    n = len(items)
    # table[i][w] = the best achievable value using only the first
    # i items, with total weight at most w. Row 0 (no items
    # available) and column 0 (zero capacity) are both correctly
    # left at the default 0 - there's nothing to choose either way.
    table = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        item = items[i - 1]
        for w in range(capacity + 1):
            # Not taking this item is always an option: inherit the
            # best value achievable without it.
            table[i][w] = table[i - 1][w]
            if item.weight <= w:
                # Taking it is only possible if it actually fits;
                # when it does, compare against the best value
                # achievable by spending the remaining
                # (w - item.weight) capacity on the earlier items.
                with_item = table[i - 1][w - item.weight] + item.value
                if with_item > table[i][w]:
                    table[i][w] = with_item

    chosen_items = _reconstruct_choices(items, table, capacity)
    total_weight = sum(item.weight for item in chosen_items)
    return Solution(total_value=table[n][capacity], total_weight=total_weight, chosen_items=chosen_items)


def _reconstruct_choices(items: list[Item], table: list[list[int]], capacity: int) -> list[Item]:
    """Walks the DP table backward from the bottom-right corner:
    at each row, an item was taken if and only if the best value
    achieved there differs from what was achievable without it one
    row up - the same test the forward pass itself made when
    deciding to take the item in the first place."""
    chosen: list[Item] = []
    w = capacity
    for i in range(len(items), 0, -1):
        if table[i][w] != table[i - 1][w]:
            item = items[i - 1]
            chosen.append(item)
            w -= item.weight
    chosen.reverse()
    return chosen
