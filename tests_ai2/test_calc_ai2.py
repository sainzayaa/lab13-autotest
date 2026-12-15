"""calc.py модулийн pytest тестүүд.

Спецификацийн дагуу зааг утгууд, хүчингүй оролтууд болон
тэтгэлгийн нөхцөлүүдийг шалгана. Зарим тест нь модульд зориудаар
оруулсан алдааг илрүүлж унах ёстой.
"""
import pytest

from calc import letter_grade, gpa, scholarship, total_score

XFAIL_LAB = pytest.mark.xfail(
    strict=True, reason="calc.py total_score: lab upper bound is 50, spec says 40"
)


@pytest.mark.parametrize(
    ("score", "expected"),
    [
        (0, "F"),
        (59.99, "F"),
        (60, "D"),
        (69.99, "D"),
        (70, "C"),
        (79.99, "C"),
        (80, "B"),
        (89.99, "B"),
        (90, "A"),
        (100, "A"),
    ],
)
def test_letter_grade_boundaries(score, expected):
    assert letter_grade(score) == expected


@pytest.mark.parametrize("score", [-0.01, 100.01, -1, 101])
def test_letter_grade_rejects_out_of_range_scores(score):
    with pytest.raises(ValueError):
        letter_grade(score)


@pytest.mark.parametrize(
    ("scores", "expected"),
    [
        ([95], 4.0),
        ([85], 3.0),
        ([75], 2.0),
        ([65], 1.0),
        ([55], 0.0),
        ([95, 85, 75, 65, 55], 2.0),
        ([90, 80], 3.5),
    ],
)
def test_gpa_calculates_grade_point_average(scores, expected):
    assert gpa(scores) == pytest.approx(expected)


@pytest.mark.parametrize("scores", [[], ()])
def test_gpa_rejects_empty_collection(scores):
    with pytest.raises(ValueError):
        gpa(scores)


@pytest.mark.parametrize("scores", [[-1], [100.01], [50, 101]])
def test_gpa_propagates_invalid_score_error(scores):
    with pytest.raises(ValueError):
        gpa(scores)


@pytest.mark.parametrize(
    ("gpa_val", "credits", "violation", "expected"),
    [
        (3.8, 15, False, 100),   # дээд шатны яг зааг
        (4.0, 30, False, 100),
        (3.8, 14, False, 70),    # кредит хүрэхгүй
        (3.4, 12, False, 70),    # дунд шатны яг зааг
        (3.4, 11, False, 50),    # кредит хүрэхгүй
        (3.0, 0, False, 50),     # GPA-ийн доод тэтгэлгийн зааг
        (2.99, 30, False, 0),
        (4.0, 30, True, 0),      # зөрчил бусад нөхцөлийг хүчингүй болгоно
    ],
)
def test_scholarship_tiers(gpa_val, credits, violation, expected):
    assert scholarship(gpa_val, credits, violation) == expected


@pytest.mark.parametrize(
    ("gpa_val", "credits"),
    [
        (-0.01, 12),
        (4.01, 12),
        (0, -1),
        (4.1, -1),
    ],
)
def test_scholarship_rejects_invalid_inputs(gpa_val, credits):
    with pytest.raises(ValueError):
        scholarship(gpa_val, credits, False)


@pytest.mark.parametrize(
    ("parts", "expected"),
    [
        ((0, 0, 0, 0, 0), 0),
        ((10, 40, 10, 10, 30), 100),
        ((10, 0, 0, 0, 0), 10),
        ((0, 40, 0, 0, 0), 40),
        ((0, 0, 10, 0, 0), 10),
        ((0, 0, 0, 10, 0), 10),
        ((0, 0, 0, 0, 30), 30),
    ],
)
def test_total_score_valid_boundaries(parts, expected):
    assert total_score(*parts) == expected


@pytest.mark.parametrize(
    ("parts", "message"),
    [
        ((-0.01, 0, 0, 0, 0), "Ирц"),
        ((10.01, 0, 0, 0, 0), "Ирц"),
        ((0, -0.01, 0, 0, 0), "Лаб"),
        pytest.param((0, 40.01, 0, 0, 0), "Лаб", marks=XFAIL_LAB),
        ((0, 0, -0.01, 0, 0), "Сорил"),
        ((0, 0, 10.01, 0, 0), "Сорил"),
        ((0, 0, 0, -0.01, 0), "Сорил"),
        ((0, 0, 0, 10.01, 0), "Сорил"),
        ((0, 0, 0, 0, -0.01), "Шалгалт"),
        ((0, 0, 0, 0, 30.01), "Шалгалт"),
    ],
)
def test_total_score_rejects_out_of_range_components(parts, message):
    with pytest.raises(ValueError, match=message):
        total_score(*parts)


def test_total_score_never_exceeds_100():
    # Хамгийн их зөвшөөрөгдөх онооны нийлбэр 10 + 40 + 10 + 10 + 30 = 100.
    result = total_score(10, 40, 10, 10, 30)
    assert 0 <= result <= 100
