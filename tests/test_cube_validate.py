import random

import pytest

from gods_algorithm.core.cube import NxNCube
from gods_algorithm.core.geometry import centre_stickers, corner_groups, edge_groups

SIZES = [2, 3, 4, 5]


@pytest.mark.parametrize("n", SIZES)
def test_solved_cube_is_valid(n: int) -> None:
    assert NxNCube(n).validate() == []


@pytest.mark.parametrize("n", SIZES)
def test_scrambles_stay_valid(n: int) -> None:
    rng = random.Random(n)
    for _ in range(60):
        cube = NxNCube(n)
        cube.scramble(rng=rng)
        assert cube.validate() == [], cube.to_facelet_string() if n == 3 else ""


@pytest.mark.parametrize("n", SIZES)
def test_scrambles_with_whole_cube_rotations_stay_valid(n: int) -> None:
    rng = random.Random(50 + n)
    for _ in range(40):
        cube = NxNCube(n)
        cube.scramble(rng=rng)
        cube.apply_moves(rng.choice(["x", "y'", "z2", "x y", "z' x2"]))
        assert cube.validate() == []


@pytest.mark.parametrize("n", SIZES)
def test_wrong_colour_count_is_reported(n: int) -> None:
    cube = NxNCube(n)
    cube.state[0] = 1  # one U sticker now claims to be R
    problems = cube.validate()
    assert any("colour count" in p for p in problems)


def test_swapping_two_unlike_stickers_is_reported() -> None:
    cube = NxNCube(3)
    # Swap an edge sticker on U with an edge sticker on F: counts stay right, pieces break.
    cube.state[1], cube.state[19] = cube.state[19], cube.state[1]
    assert cube.validate() != []


@pytest.mark.parametrize("n", [2, 3])
def test_twisted_corner_is_reported(n: int) -> None:
    cube = NxNCube(n)
    a, b, c = corner_groups(n)[0]
    cube.state[a], cube.state[b], cube.state[c] = cube.state[b], cube.state[c], cube.state[a]
    problems = cube.validate()
    assert any("twist" in p for p in problems), problems


def test_flipped_edge_is_reported() -> None:
    cube = NxNCube(3)
    a, b = edge_groups(3)[0]
    cube.state[a], cube.state[b] = cube.state[b], cube.state[a]
    problems = cube.validate()
    assert any("flip" in p for p in problems), problems


def test_swapped_pair_of_edges_breaks_parity() -> None:
    cube = NxNCube(3)
    e0, e1 = edge_groups(3)[0], edge_groups(3)[1]
    for i in (0, 1):
        cube.state[e0[i]], cube.state[e1[i]] = cube.state[e1[i]], cube.state[e0[i]]
    problems = cube.validate()
    assert any("parity" in p for p in problems), problems


def test_swapped_pair_of_corners_breaks_parity() -> None:
    cube = NxNCube(3)
    c0, c1 = corner_groups(3)[0], corner_groups(3)[1]
    for i in range(3):
        cube.state[c0[i]], cube.state[c1[i]] = cube.state[c1[i]], cube.state[c0[i]]
    problems = cube.validate()
    assert any("parity" in p or "twist" in p for p in problems), problems


def test_impossible_corner_colours_reported() -> None:
    cube = NxNCube(3)
    _, b, _ = corner_groups(3)[0]
    old = int(cube.state[b])
    cube.state[b] = 3  # the corner now shows U and D together
    cube.state[28] = old  # a D-face edge sticker takes the old colour, so counts stay right
    problems = cube.validate()
    assert any("cannot belong to one corner" in p for p in problems), problems


@pytest.mark.parametrize("n", [4, 5])
def test_big_cube_edge_with_one_colour_twice_is_reported(n: int) -> None:
    cube = NxNCube(n)
    a, b = edge_groups(n)[0]
    colour = int(cube.state[a])
    old = int(cube.state[b])
    donor = next(i for i in range(cube.state.size) if cube.state[i] == colour and i not in (a, b))
    cube.state[b] = colour
    cube.state[donor] = old  # counts stay right, so only the edge check can catch this
    problems = cube.validate()
    assert any(p.startswith("edge") for p in problems), problems


@pytest.mark.parametrize("n", [4, 5])
def test_big_cube_centre_swap_with_an_edge_sticker_is_reported(n: int) -> None:
    cube = NxNCube(n)
    a, _ = edge_groups(n)[0]
    centre = centre_stickers(n)[0]
    cube.state[a], cube.state[centre] = cube.state[centre], cube.state[a]
    assert cube.validate() != []
