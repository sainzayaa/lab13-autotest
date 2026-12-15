import re
import pytest

from calc import gpa, letter_grade, scholarship, total_score

XFAIL_LAB = pytest.mark.xfail(
    strict=True, reason="calc.py total_score: lab upper bound is 50, spec says 40"
)


@pytest.mark.parametrize("invalid_score", [-0.01, -1, 100.01, 200])
def test_letter_grade_error_message(invalid_score):
    expected_msg = rf"^Оноо 0-100 хооронд байх ёстой: {re.escape(str(invalid_score))}$"
    with pytest.raises(ValueError, match=expected_msg):
        letter_grade(invalid_score)


@pytest.mark.parametrize("empty_scores", [[], ()])
def test_gpa_empty_error_message(empty_scores):
    with pytest.raises(ValueError, match=r"^Дүнгүй голч бодох боломжгүй$"):
        gpa(empty_scores)


@pytest.mark.parametrize(
    ("gpa_val", "credits", "has_violation"),
    [
        (-0.01, 15, False),
        (4.01, 15, False),
        (3.5, -1, False),
        (-1.0, 15, True),
    ],
)
def test_scholarship_invalid_input_error_message(gpa_val, credits, has_violation):
    with pytest.raises(ValueError, match=r"^Буруу оролт$"):
        scholarship(gpa_val, credits, has_violation)


@pytest.mark.parametrize(
    ("att", "lab", "quiz1", "quiz2", "exam", "expected_pattern"),
    [
        (-0.01, 20, 5, 5, 15, r"^Ирц 0-10 хооронд$"),
        (10.01, 20, 5, 5, 15, r"^Ирц 0-10 хооронд$"),
        (5, -0.01, 5, 5, 15, r"^Лаб 0-40 хооронд$"),
        pytest.param(5, 40.01, 5, 5, 15, r"^Лаб 0-40 хооронд$", marks=XFAIL_LAB),
        pytest.param(5, 50, 5, 5, 15, r"^Лаб 0-40 хооронд$", marks=XFAIL_LAB),
        (5, 51, 5, 5, 15, r"^Лаб 0-40 хооронд$"),
        (5, 20, -0.01, 5, 15, r"^Сорил 0-10 хооронд$"),
        (5, 20, 10.01, 5, 15, r"^Сорил 0-10 хооронд$"),
        (5, 20, 5, -0.01, 15, r"^Сорил 0-10 хооронд$"),
        (5, 20, 5, 10.01, 15, r"^Сорил 0-10 хооронд$"),
        (5, 20, 5, 5, -0.01, r"^Шалгалт 0-30 хооронд$"),
        (5, 20, 5, 5, 30.01, r"^Шалгалт 0-30 хооронд$"),
    ],
)
def test_total_score_error_messages_and_lab_51_boundary(
    att, lab, quiz1, quiz2, exam, expected_pattern
):
    with pytest.raises(ValueError, match=expected_pattern):
        total_score(att, lab, quiz1, quiz2, exam)
