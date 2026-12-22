import itertools
import random

import pytest

from knapsack_solver import Item, solve


def _brute_force_best_value(items, capacity) -> int:
    best = 0
    for r in range(len(items) + 1):
        for combo in itertools.combinations(items, r):
            weight = sum(item.weight for item in combo)
            value = sum(item.value for item in combo)
            if weight <= capacity and value > best:
                best = value
    return best


class TestValidation:
    def test_negative_capacity_raises(self):
        with pytest.raises(ValueError):
            solve([Item("a", 1, 1)], -1)

    def test_negative_weight_raises(self):
        with pytest.raises(ValueError):
            solve([Item("a", -1, 1)], 10)

    def test_negative_value_raises(self):
        with pytest.raises(ValueError):
            solve([Item("a", 1, -1)], 10)


class TestBasicSolving:
    def test_zero_capacity_takes_nothing(self):
        solution = solve([Item("gold", 10, 60)], 0)
        assert solution.total_value == 0
        assert solution.chosen_items == []

    def test_no_items_takes_nothing(self):
        solution = solve([], 10)
        assert solution.total_value == 0
        assert solution.chosen_items == []

    def test_a_single_item_that_fits_is_taken(self):
        solution = solve([Item("gold", 10, 60)], 10)
        assert solution.total_value == 60
        assert solution.chosen_items == [Item("gold", 10, 60)]

    def test_a_single_item_that_does_not_fit_is_not_taken(self):
        solution = solve([Item("gold", 50, 60)], 10)
        assert solution.total_value == 0
        assert solution.chosen_items == []

    def test_a_classic_three_item_example(self):
        items = [Item("gold", 10, 60), Item("silver", 20, 100), Item("bronze", 30, 120)]
        solution = solve(items, 50)
        assert solution.total_value == 220
        assert solution.total_weight == 50


class TestSolutionConsistency:
    def test_the_chosen_items_total_weight_never_exceeds_capacity(self):
        items = [Item(f"i{j}", j + 1, (j + 1) * 7) for j in range(10)]
        solution = solve(items, 25)
        assert sum(item.weight for item in solution.chosen_items) <= 25

    def test_the_chosen_items_value_sums_to_the_reported_total_value(self):
        items = [Item(f"i{j}", j + 1, (j + 1) * 7) for j in range(10)]
        solution = solve(items, 25)
        assert sum(item.value for item in solution.chosen_items) == solution.total_value

    def test_the_chosen_items_weight_sums_to_the_reported_total_weight(self):
        items = [Item(f"i{j}", j + 1, (j + 1) * 7) for j in range(10)]
        solution = solve(items, 25)
        assert sum(item.weight for item in solution.chosen_items) == solution.total_weight


class TestRandomStressAgainstBruteForce:
    def test_many_random_small_instances_match_the_true_brute_force_optimum(self):
        """The strongest available correctness check: on instances
        small enough to solve exhaustively, both the DP table's
        reported optimal VALUE and the reconstructed item list's
        own value/weight sums must agree exactly with brute force -
        confirming both the DP recurrence and the backward
        reconstruction walk are correct, not just one or the
        other."""
        rng = random.Random(1)
        for _ in range(50):
            n = rng.randint(1, 8)
            items = [
                Item(f"i{j}", rng.randint(1, 20), rng.randint(1, 50)) for j in range(n)
            ]
            capacity = rng.randint(0, 40)
            solution = solve(items, capacity)
            expected_best = _brute_force_best_value(items, capacity)

            assert solution.total_value == expected_best
            assert sum(item.value for item in solution.chosen_items) == solution.total_value
            assert sum(item.weight for item in solution.chosen_items) == solution.total_weight
            assert solution.total_weight <= capacity
