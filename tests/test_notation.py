import random

import pytest

from gods_algorithm.core.notation import (
    Move,
    format_moves,
    invert,
    parse,
    simplify,
)


@pytest.mark.parametrize(
    "text",
    [
        "R", "R'", "R2", "Rw", "Rw'", "Rw2", "3Rw", "3Rw'",
        "2R", "2R'", "2R2", "3R", "x", "y'", "z2", "U", "D2", "B'",
    ],
)
def test_round_trip(text: str) -> None:
    (move,) = parse(text)
    assert str(move) == text


def test_equivalent_spellings() -> None:
    assert parse("2Rw") == parse("Rw")
    assert parse("R2'") == parse("R2")
    assert parse("1R") == parse("R")


def test_digit_position_means_different_things() -> None:
    (slice_half_turn,) = parse("2R2")
    assert slice_half_turn == Move("R", amount=2, depth=2, wide=False)
    (wide_three,) = parse("3Rw")
    assert wide_three == Move("R", amount=1, depth=3, wide=True)
    (half_turn,) = parse("R2")
    assert half_turn == Move("R", amount=2, depth=1, wide=False)


def test_parse_sequence_and_format() -> None:
    moves = parse("R U R' U'  Rw 3Rw2")
    assert [str(m) for m in moves] == ["R", "U", "R'", "U'", "Rw", "3Rw2"]
    assert format_moves(moves) == "R U R' U' Rw 3Rw2"


@pytest.mark.parametrize("text", ["", "   "])
def test_empty_parses_to_nothing(text: str) -> None:
    assert parse(text) == []


@pytest.mark.parametrize("bad", ["Q", "R3", "0R", "1Rw", "Rww", "xw", "2x", "R'2", "r", "R-", "''"])
def test_bad_notation_rejected(bad: str) -> None:
    with pytest.raises(ValueError):
        parse(bad)


def test_move_inverse() -> None:
    assert Move("R").inverse() == Move("R", amount=3)
    assert Move("R", amount=2).inverse() == Move("R", amount=2)
    assert str(Move("R", amount=3, depth=3, wide=True).inverse()) == "3Rw"


def test_invert_sequence_reverses_order() -> None:
    assert format_moves(invert(parse("R U2 F'"))) == "F U2 R'"


def test_simplify_merges_and_cancels() -> None:
    assert format_moves(simplify(parse("R R"))) == "R2"
    assert format_moves(simplify(parse("R R'"))) == ""
    assert format_moves(simplify(parse("R U U' R"))) == "R2"
    assert format_moves(simplify(parse("R2 R2"))) == ""
    assert format_moves(simplify(parse("R R R"))) == "R'"
    assert format_moves(simplify(parse("R U R'"))) == "R U R'"
    assert format_moves(simplify(parse("R L R"))) == "R L R"  # different layers never merge
    assert format_moves(simplify(parse("Rw R"))) == "Rw R"  # a wide move and a face turn differ


def test_invert_twice_is_identity_random() -> None:
    rng = random.Random(1)
    pool = ["R", "R'", "R2", "Rw", "3Rw2", "2L", "U", "x", "y'", "F2", "3Dw'"]
    for _ in range(200):
        seq = parse(" ".join(rng.choice(pool) for _ in range(rng.randint(0, 12))))
        assert invert(invert(seq)) == seq
        assert simplify(seq + invert(seq)) == []
