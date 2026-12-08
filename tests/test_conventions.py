"""Pins the conventions from docs/conventions.md so they cannot drift quietly."""

import numpy as np
import pytest

from gods_algorithm.core.cube import NxNCube
from gods_algorithm.core.geometry import FACES, sticker_index


def test_face_order() -> None:
    assert FACES == "URFDLB"


@pytest.mark.parametrize("n", [2, 3, 4, 5])
def test_solved_layout(n: int) -> None:
    cube = NxNCube(n)
    expected = np.repeat(np.arange(6), n * n)
    assert cube.state.shape == (6 * n * n,)
    assert np.array_equal(cube.state, expected)
    assert cube.is_solved()


def test_index_formula() -> None:
    n = 3
    assert sticker_index(n, 0, 0, 0) == 0
    assert sticker_index(n, 0, 2, 0) == 6
    assert sticker_index(n, 2, 0, 0) == 18
    assert sticker_index(n, 5, 2, 2) == 53


def test_kociemba_style_string_for_solved_cube() -> None:
    expected = "".join(face * 9 for face in "URFDLB")
    assert NxNCube(3).to_facelet_string() == expected


def test_single_r_turn_moves_front_column_up() -> None:
    """R clockwise carries F's right column onto U's right column."""
    cube = NxNCube(3)
    cube.apply_moves("R")
    u = cube.state[0:9].reshape(3, 3)
    f = cube.state[18:27].reshape(3, 3)
    assert list(u[:, 2]) == [2, 2, 2]  # F colour now on U's right column
    assert list(u[:, 0]) == [0, 0, 0]
    assert list(f[:, 2]) == [3, 3, 3]  # D colour now on F's right column


def test_single_u_turn_moves_front_row_to_left() -> None:
    """U clockwise carries F's top row onto L's top row."""
    cube = NxNCube(3)
    cube.apply_moves("U")
    l_face = cube.state[36:45].reshape(3, 3)
    f_face = cube.state[18:27].reshape(3, 3)
    assert list(l_face[0]) == [2, 2, 2]
    assert list(f_face[0]) == [1, 1, 1]  # R colour comes round to F


def test_rejects_wrong_size() -> None:
    with pytest.raises(ValueError):
        NxNCube(1)
    with pytest.raises(ValueError):
        NxNCube(6)
