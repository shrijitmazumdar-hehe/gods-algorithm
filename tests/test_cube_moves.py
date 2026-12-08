import random

import numpy as np
import pytest

from gods_algorithm.core.cube import NxNCube
from gods_algorithm.core.notation import format_moves, invert, parse

SIZES = [2, 3, 4, 5]
FACE_MOVES = ["U", "R", "F", "D", "L", "B"]


def solved(n: int) -> NxNCube:
    return NxNCube(n)


@pytest.mark.parametrize("n", SIZES)
@pytest.mark.parametrize("face", FACE_MOVES)
def test_move_then_inverse_is_identity(n: int, face: str) -> None:
    cube = solved(n)
    cube.apply_moves(f"{face} {face}'")
    assert cube == solved(n)


@pytest.mark.parametrize("n", SIZES)
@pytest.mark.parametrize("face", FACE_MOVES)
def test_four_quarter_turns_is_identity(n: int, face: str) -> None:
    cube = solved(n)
    cube.apply_moves(f"{face} {face} {face} {face}")
    assert cube == solved(n)


@pytest.mark.parametrize("n", SIZES)
@pytest.mark.parametrize("face", FACE_MOVES)
def test_half_turn_is_two_quarter_turns(n: int, face: str) -> None:
    a, b = solved(n), solved(n)
    scramble = parse("R U F' L2 D B")
    a.apply_moves(scramble)
    b.apply_moves(scramble)
    a.apply_moves(f"{face}2")
    b.apply_moves(f"{face} {face}")
    assert a == b


@pytest.mark.parametrize("n", SIZES)
def test_sexy_move_has_order_six(n: int) -> None:
    cube = solved(n)
    cube.apply_moves("R U R' U'")
    assert not cube.is_solved()
    for _ in range(5):
        cube.apply_moves("R U R' U'")
    assert cube == solved(n)


@pytest.mark.parametrize("n", SIZES)
def test_move_that_changes_the_cube_changes_the_state(n: int) -> None:
    cube = solved(n)
    cube.apply_moves("R")
    assert not cube.is_solved()
    assert cube != solved(n)


def test_known_order_of_r_u_is_105() -> None:
    cube = NxNCube(3)
    for i in range(1, 106):
        cube.apply_moves("R U")
        if i < 105:
            assert not cube.is_solved(), f"solved early after {i} repeats"
    assert cube == NxNCube(3)


@pytest.mark.parametrize("n", SIZES)
def test_random_sequence_then_its_inverse_returns_to_solved(n: int) -> None:
    rng = random.Random(100 + n)
    pool = ["U", "R", "F", "D", "L", "B", "U'", "R'", "F2", "D2", "x", "y'", "z2"]
    if n >= 4:
        pool += ["Rw", "Uw'", "2R", "2L'", "2F2", "Dw2"]
    if n == 5:
        pool += ["3Rw", "3Fw'", "3U", "3B2", "4Rw"]
    for _ in range(40):
        seq = parse(" ".join(rng.choice(pool) for _ in range(rng.randint(1, 30))))
        cube = solved(n)
        cube.apply_moves(seq)
        cube.apply_moves(invert(seq))
        assert cube == solved(n), format_moves(seq)


@pytest.mark.parametrize("n", SIZES)
def test_moves_only_permute_stickers(n: int) -> None:
    rng = random.Random(n)
    cube = solved(n)
    cube.scramble(rng=rng)
    assert sorted(cube.state.tolist()) == sorted(solved(n).state.tolist())


# Whole-cube rotations written as layer moves. These check the direction of x, y, z and of
# wide and inner-slice moves against each other, using independent definitions.


@pytest.mark.parametrize(
    "rotation, layers",
    [("x", "Rw L'"), ("y", "Uw D'"), ("z", "Fw B'")],
)
def test_rotation_equals_wide_move_plus_opposite_face_on_3x3(rotation: str, layers: str) -> None:
    a, b = NxNCube(3), NxNCube(3)
    scramble = parse("R U F' L2 D B' U2")
    a.apply_moves(scramble)
    b.apply_moves(scramble)
    a.apply_moves(rotation)
    b.apply_moves(layers)
    assert a == b


def test_rotation_on_5x5_equals_three_layers_plus_two_opposite_layers() -> None:
    a, b = NxNCube(5), NxNCube(5)
    scramble = parse("R U F' 2L2 D 3B' Uw2")
    a.apply_moves(scramble)
    b.apply_moves(scramble)
    a.apply_moves("x")
    b.apply_moves("3Rw Lw'")  # layers 1-3 from R, layers 1-2 from L going the other way
    assert a == b


@pytest.mark.parametrize("n", [3, 4, 5])
def test_wide_move_equals_its_layers_done_separately(n: int) -> None:
    a, b = NxNCube(n), NxNCube(n)
    scramble = parse("R U F' L2 D B'")
    a.apply_moves(scramble)
    b.apply_moves(scramble)
    a.apply_moves("Rw")
    b.apply_moves("R 2R")
    assert a == b


def test_three_wide_equals_three_layers_on_5x5() -> None:
    a, b = NxNCube(5), NxNCube(5)
    a.apply_moves("3Rw")
    b.apply_moves("R 2R 3R")
    assert a == b


def test_inner_slice_leaves_outer_faces_uniform_on_3x3_corners_and_edges_of_that_face() -> None:
    cube = NxNCube(3)
    cube.apply_moves("2R")  # the M-slice mirrored: only the middle layer turns
    r_face = cube.state[9:18]
    l_face = cube.state[36:45]
    assert set(r_face.tolist()) == {1}
    assert set(l_face.tolist()) == {4}


def test_layer_number_above_cube_size_is_rejected() -> None:
    with pytest.raises(ValueError):
        NxNCube(3).apply_moves("4R")
    with pytest.raises(ValueError):
        NxNCube(2).apply_moves("3Rw")


def test_rotation_keeps_the_cube_solved_but_not_identical() -> None:
    cube = NxNCube(3)
    cube.apply_moves("x")
    assert cube.is_solved()
    assert cube != NxNCube(3)
    cube.apply_moves("x' ")
    assert cube == NxNCube(3)


# One external check: a scramble and a solution taken from the kociemba project's README.
# If our face order, indexing and move directions were wrong, this would not come out solved.
KOCIEMBA_SCRAMBLE = "DRLUUBFBRBLURRLRUBLRDDFDLFUFUFFDBRDUBRUFLLFDDBFLUBLRBD"
KOCIEMBA_SOLUTION = "D2 R' D' F2 B D R2 D2 R' F2 D' F2 U' B2 L2 U2 D R2 U"


def test_kociemba_readme_example() -> None:
    cube = NxNCube.from_facelet_string(KOCIEMBA_SCRAMBLE)
    cube.apply_moves(KOCIEMBA_SOLUTION)
    assert cube == NxNCube(3)


def test_facelet_string_round_trip() -> None:
    cube = NxNCube(3)
    cube.scramble(rng=random.Random(9))
    again = NxNCube.from_facelet_string(cube.to_facelet_string())
    assert np.array_equal(cube.state, again.state)
