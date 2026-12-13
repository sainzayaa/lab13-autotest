import pytest
from hypothesis import given, settings, strategies as st

import calc

settings.register_profile("lab", max_examples=500, derandomize=True, database=None)
settings.load_profile("lab")

RANK = {"F": 0, "D": 1, "C": 2, "B": 3, "A": 4}


def wide(lo, hi):
    return st.floats(min_value=lo, max_value=hi, allow_nan=False)


# 1. Гаралтын олонлог
@given(score=wide(0, 100))
def test_letter_grade_in_valid_set(score):
    assert calc.letter_grade(score) in {"A", "B", "C", "D", "F"}


# 2. Монотон: оноо өндөр бол дүн буурахгүй
@given(a=wide(0, 100), b=wide(0, 100))
def test_letter_grade_is_monotone(a, b):
    lo, hi = sorted((a, b))
    assert RANK[calc.letter_grade(lo)] <= RANK[calc.letter_grade(hi)]


# 3. Алдааны гэрээ: 0-100-аас гадуур бол ValueError
@given(score=st.one_of(wide(100.001, 1e6), wide(-1e6, -0.001)))
def test_letter_grade_out_of_range_raises(score):
    with pytest.raises(ValueError):
        calc.letter_grade(score)


# 4. Муж/инвариант: голч үргэлж 0..4
@given(scores=st.lists(wide(0, 100), min_size=1, max_size=20))
def test_gpa_within_0_and_4(scores):
    assert 0 <= calc.gpa(scores) <= 4


# 5. Метаморф: дүнгийн дарааллыг сольж голч өөрчлөгдөхгүй
@given(scores=st.lists(wide(0, 100), min_size=1, max_size=20), data=st.data())
def test_gpa_ignores_order(scores, data):
    shuffled = data.draw(st.permutations(scores))
    assert calc.gpa(scores) == calc.gpa(shuffled)


def test_gpa_empty_raises():
    with pytest.raises(ValueError):
        calc.gpa([])


# 6. Гаралтын олонлог ба инвариант: зөрчилтэй бол 0
@given(g=wide(0, 4), credits=st.integers(0, 30), violation=st.booleans())
def test_scholarship_values_and_violation(g, credits, violation):
    result = calc.scholarship(g, credits, violation)
    assert result in {0, 50, 70, 100}
    if violation:
        assert result == 0


# 7. Монотон: GPA өндөр бол тэтгэлэг буурахгүй
@given(g1=wide(0, 4), g2=wide(0, 4), credits=st.integers(0, 30))
def test_scholarship_monotone_in_gpa(g1, g2, credits):
    lo, hi = sorted((g1, g2))
    assert calc.scholarship(lo, credits, False) <= calc.scholarship(hi, credits, False)


# 8. Спецификацийн oracle: оролтын мужийг спецификациас ӨРГӨН авч шалгана
@given(
    att=wide(-5, 15),
    lab=wide(-5, 60),
    quiz1=wide(-5, 15),
    quiz2=wide(-5, 15),
    exam=wide(-5, 40),
)
def test_total_score_follows_spec(att, lab, quiz1, quiz2, exam):
    valid = (
        0 <= att <= 10
        and 0 <= lab <= 40
        and 0 <= quiz1 <= 10
        and 0 <= quiz2 <= 10
        and 0 <= exam <= 30
    )
    if valid:
        assert 0 <= calc.total_score(att, lab, quiz1, quiz2, exam) <= 100
    else:
        with pytest.raises(ValueError):
            calc.total_score(att, lab, quiz1, quiz2, exam)
