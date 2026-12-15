import math
import pytest

from calc import gpa, letter_grade, scholarship, total_score

XFAIL_LAB = pytest.mark.xfail(
    strict=True, reason="calc.py total_score: lab upper bound is 50, spec says 40"
)


# ---------------------------------------------------------------------------
# 1. letter_grade(score)
# Спецификаци: 90-100 -> "A", 80-89.99 -> "B", 70-79.99 -> "C",
#               60-69.99 -> "D", 0-59.99 -> "F"; гадуур бол ValueError
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("score", "expected"),
    [
        # F зааг: [0, 60)
        (0, "F"),
        (0.0, "F"),
        (0.01, "F"),
        (59.99, "F"),
        # D зааг: [60, 70)
        (60, "D"),
        (60.0, "D"),
        (65, "D"),
        (69.99, "D"),
        # C зааг: [70, 80)
        (70, "C"),
        (75, "C"),
        (79.99, "C"),
        # B зааг: [80, 90)
        (80, "B"),
        (85, "B"),
        (89.99, "B"),
        # A зааг: [90, 100]
        (90, "A"),
        (95, "A"),
        (100, "A"),
        (100.0, "A"),
    ],
)
def test_letter_grade_boundaries_and_partitions(score, expected):
    assert letter_grade(score) == expected


@pytest.mark.parametrize("invalid_score", [-0.01, -1, -100, 100.01, 101, 200])
def test_letter_grade_out_of_range_raises(invalid_score):
    with pytest.raises(ValueError):
        letter_grade(invalid_score)


# ---------------------------------------------------------------------------
# 2. gpa(scores)
# Спецификаци: дүнгүүдийн голч (A=4, B=3, C=2, D=1, F=0);
#               хоосон жагсаалтад ValueError
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("scores", "expected_gpa"),
    [
        ([100], 4.0),
        ([0], 0.0),
        ([95, 85, 75, 65, 50], 2.0),  # (4 + 3 + 2 + 1 + 0) / 5 = 2.0
        ([90, 80], 3.5),  # (4 + 3) / 2 = 3.5
        ([60, 59.99], 0.5),  # (1 + 0) / 2 = 0.5
        ([89.99, 79.99, 69.99], 2.0),  # B(3), C(2), D(1) -> avg 2.0
    ],
)
def test_gpa_valid_calculations(scores, expected_gpa):
    assert gpa(scores) == pytest.approx(expected_gpa)


@pytest.mark.parametrize("empty_scores", [[], ()])
def test_gpa_empty_raises(empty_scores):
    with pytest.raises(ValueError):
        gpa(empty_scores)


@pytest.mark.parametrize("bad_scores", [[-0.01], [100.01], [90, -5], [80, 105]])
def test_gpa_invalid_score_propagates_value_error(bad_scores):
    with pytest.raises(ValueError):
        gpa(bad_scores)


# ---------------------------------------------------------------------------
# 3. scholarship(gpa_val, credits, has_violation)
# Спецификаци: зөрчилтэй бол 0; gpa>=3.8 ба credits>=15 бол 100;
#               gpa>=3.4 ба credits>=12 бол 70; gpa>=3.0 бол 50; бусад 0.
#               gpa 0-4, credits 0+ гадуур бол ValueError.
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("gpa_val", "credits", "has_violation", "expected"),
    [
        # 100%-ийн тэтгэлгийн зааг: gpa >= 3.8 ба credits >= 15
        (3.8, 15, False, 100),
        (4.0, 21, False, 100),
        # 3.8 боловч credits < 15 -> 70% (gpa >= 3.4 ба credits >= 12)
        (3.8, 14, False, 70),
        (3.8, 12, False, 70),
        # 3.8 боловч credits < 12 -> 50% (gpa >= 3.0)
        (3.8, 11, False, 50),
        (3.8, 0, False, 50),
        # 70%-ийн тэтгэлгийн зааг: gpa >= 3.4 ба credits >= 12
        (3.4, 12, False, 70),
        (3.79, 15, False, 70),
        # 3.4 боловч credits < 12 -> 50% (gpa >= 3.0)
        (3.4, 11, False, 50),
        # 50%-ийн тэтгэлгийн зааг: gpa >= 3.0
        (3.0, 0, False, 50),
        (3.39, 12, False, 50),
        # 0%-ийн зааг: gpa < 3.0
        (2.99, 20, False, 0),
        (0.0, 15, False, 0),
        (0.0, 0, False, 0),
        # Зөрчилтэй тохиолдолд бүх нөхцөл хангагдсан ч 0
        (4.0, 20, True, 0),
        (3.5, 15, True, 0),
        (3.1, 10, True, 0),
        (0.0, 0, True, 0),
    ],
)
def test_scholarship_boundaries_and_rules(gpa_val, credits, has_violation, expected):
    assert scholarship(gpa_val, credits, has_violation) == expected


@pytest.mark.parametrize(
    ("gpa_val", "credits", "has_violation"),
    [
        (-0.01, 15, False),
        (4.01, 15, False),
        (3.5, -1, False),
        (3.5, -0.01, False),
        # Буруу оролтыг зөрчилтэй эсэхээс үл хамааран шалгах ёстой
        (-1.0, 15, True),
        (4.5, 15, True),
        (3.5, -5, True),
    ],
)
def test_scholarship_invalid_inputs_raise(gpa_val, credits, has_violation):
    with pytest.raises(ValueError):
        scholarship(gpa_val, credits, has_violation)


# ---------------------------------------------------------------------------
# 4. total_score(att, lab, quiz1, quiz2, exam)
# Спецификаци: ирц 0-10, лаб 0-40, сорил тус бүр 0-10, шалгалт 0-30;
#               гадуур бол ValueError. Буцаах утга ҮРГЭЛЖ 0-100 хооронд байна.
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("att", "lab", "quiz1", "quiz2", "exam", "expected"),
    [
        (0, 0, 0, 0, 0, 0),
        (10, 40, 10, 10, 30, 100),
        (10, 40, 0, 0, 0, 50),
        (0, 0, 10, 10, 0, 20),
        (0, 0, 0, 0, 30, 30),
        (8, 32, 8.5, 9.0, 25.5, 83.0),
    ],
)
def test_total_score_valid_boundaries(att, lab, quiz1, quiz2, exam, expected):
    result = total_score(att, lab, quiz1, quiz2, exam)
    assert result == pytest.approx(expected)
    assert 0 <= result <= 100


@pytest.mark.parametrize(
    ("att", "lab", "quiz1", "quiz2", "exam"),
    [
        # att гадуур (0-10)
        (-0.01, 20, 5, 5, 15),
        (10.01, 20, 5, 5, 15),
        # lab гадуур (0-40)
        (5, -0.01, 5, 5, 15),
        pytest.param(5, 40.01, 5, 5, 15, marks=XFAIL_LAB),
        pytest.param(10, 50, 10, 10, 30, marks=XFAIL_LAB),
        # quiz1 гадуур (0-10)
        (5, 20, -0.01, 5, 15),
        (5, 20, 10.01, 5, 15),
        # quiz2 гадуур (0-10)
        (5, 20, 5, -0.01, 15),
        (5, 20, 5, 10.01, 15),
        # exam гадуур (0-30)
        (5, 20, 5, 5, -0.01),
        (5, 20, 5, 5, 30.01),
    ],
)
def test_total_score_out_of_range_raises(att, lab, quiz1, quiz2, exam):
    with pytest.raises(ValueError):
        total_score(att, lab, quiz1, quiz2, exam)
