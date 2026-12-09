#  This file was automatically generated using Pynguin.

import pytest
import sys
import calc

calc_ = sys.modules["calc"]


def test_0():
    var_6 = calc_.scholarship(
        gpa_val=True, credits=True, has_violation=calc_.letter_grade
    )
    assert var_6 == 0


def test_1():
    var_5 = calc_.letter_grade(score=3.0)
    assert var_5 == "F"


def test_2():
    with pytest.raises(ValueError):
        calc_.scholarship(gpa_val=False, credits=-1036.46, has_violation=False)


def test_3():
    with pytest.raises(ValueError):
        calc_.gpa(scores=())


def test_4():
    var_6 = calc_.gpa(scores={False})
    assert var_6 == pytest.approx(0.0, abs=0.01, rel=0.01)


def test_5():
    with pytest.raises(ValueError):
        calc_.scholarship(
            gpa_val=493.13, credits=set(), has_violation=b"yc\xae\xf6O\xefR"
        )


def test_6():
    with pytest.raises(ValueError):
        calc_.gpa(scores=b"\xa4\x88\xe6\xd1w\x1b\x15.\xbb\x1b\xea\xf5\xece\xc4")


def test_7():
    with pytest.raises(ValueError):
        calc_.gpa(scores={-3993.52, True, True})


def test_8():
    with pytest.raises(ValueError):
        calc_.scholarship(
            gpa_val=-3455.64,
            credits={"O.RzDo5-%`", False, 3559},
            has_violation={-721.77},
        )


def test_9():
    with pytest.raises(ValueError):
        calc_.gpa(scores=b"HG-m\xc4")


def test_10():
    var_6 = calc_.scholarship(gpa_val=False, credits=False, has_violation=[])
    assert var_6 == 0
    var_29 = calc_.total_score(
        att=var_6, lab=var_6, quiz1=False, quiz2=var_6, exam=var_6
    )
    assert var_29 == 0


def test_11():
    with pytest.raises(ValueError):
        calc_.gpa(scores=b"T\xda")


def test_12():
    var_6 = calc_.scholarship(gpa_val=4, credits=False, has_violation=None)
    assert var_6 == 50


def test_13():
    var_6 = calc_.scholarship(
        gpa_val=True, credits=True, has_violation=calc_.letter_grade
    )
    assert var_6 == 0
    var_15 = calc_.scholarship(gpa_val=var_6, credits=var_6, has_violation=var_6)
    assert var_15 == 0


def test_14():
    with pytest.raises(ValueError):
        calc_.gpa(scores=b"'C\x98\xb0\r0#\xf7 >D{|\x13J")


def test_15():
    var_6 = calc_.scholarship(gpa_val=False, credits=False, has_violation=[])
    assert var_6 == 0
    var_29 = calc_.total_score(
        att=var_6, lab=var_6, quiz1=var_6, quiz2=var_6, exam=var_6
    )
    assert var_29 == 0
    with pytest.raises(ValueError):
        calc_.total_score(
            att=567.43,
            lab={"Шалгалт 0-30 хооронд": True, "Лаб 0-40 хооронд": -1167.26},
            quiz1=var_6,
            quiz2="t",
            exam=complex(-1317.0499, 5743.5),
        )


def test_16():
    var_52 = calc_.letter_grade(score=100)
    assert var_52 == "A"


def test_17():
    var_6 = calc_.scholarship(gpa_val=3, credits=0, has_violation={-174})
    assert var_6 == 0
    var_19 = float
    with pytest.raises(ValueError):
        calc_.total_score(att=False, lab=var_6, quiz1=-62, quiz2=var_19, exam=var_6)


def test_18():
    var_6 = calc_.scholarship(gpa_val=False, credits=False, has_violation=[])
    assert var_6 == 0
    with pytest.raises(ValueError):
        calc_.total_score(att=-216, lab=var_6, quiz1=bool, quiz2=hash, exam=var_6)


def test_19():
    var_6 = calc_.scholarship(gpa_val=False, credits=False, has_violation=[])
    assert var_6 == 0
    var_33 = abs
    with pytest.raises(ValueError):
        calc_.total_score(att=3.0, lab=-745.7, quiz1=var_6, quiz2=-910.99, exam=var_33)


def test_20():
    var_6 = calc_.scholarship(
        gpa_val=True, credits=True, has_violation=calc_.letter_grade
    )
    assert var_6 == 0
    var_15 = calc_.scholarship(gpa_val=var_6, credits=var_6, has_violation=var_6)
    assert var_15 == 0
    with pytest.raises(ValueError):
        calc_.total_score(
            att=False,
            lab=1486,
            quiz1=var_15,
            quiz2=lambda *args, **kwargs: [-2146],
            exam=var_15,
        )


def test_21():
    var_6 = calc_.scholarship(gpa_val=False, credits=False, has_violation=[])
    assert var_6 == 0
    with pytest.raises(ValueError):
        calc_.total_score(att=var_6, lab=var_6, quiz1=var_6, quiz2=var_6, exam=-2755.14)


def test_22():
    var_6 = calc_.scholarship(gpa_val=3, credits=0, has_violation={-174})
    assert var_6 == 0
    var_18 = calc_.scholarship(gpa_val=3.4, credits=var_6, has_violation=var_6)
    assert var_18 == 50
    with pytest.raises(ValueError):
        calc_.total_score(att=var_6, lab=var_6, quiz1=var_18, quiz2=var_6, exam=var_18)


def test_23():
    var_6 = calc_.scholarship(gpa_val=3, credits=0, has_violation={-174})
    assert var_6 == 0
    with pytest.raises(ValueError):
        calc_.total_score(att=var_6, lab=var_6, quiz1=var_6, quiz2=var_6, exam=2536)


def test_24():
    var_6 = calc_.scholarship(gpa_val=3, credits=0, has_violation={-174})
    assert var_6 == 0
    var_18 = calc_.scholarship(gpa_val=3.4, credits=var_6, has_violation=var_6)
    assert var_18 == 50
    with pytest.raises(ValueError):
        calc_.total_score(att=var_6, lab=var_18, quiz1=var_6, quiz2=var_18, exam=var_18)


def test_25():
    with pytest.raises(ValueError):
        calc_.total_score(
            att=True,
            lab=True,
            quiz1=False,
            quiz2=-3814,
            exam="DAОноо 0-100 хооронд байх ёстой: ",
        )


def test_26():
    var_6 = 1817
    var_18 = calc_.scholarship(gpa_val=3.8, credits=var_6, has_violation=set())
    assert var_18 == 100
    with pytest.raises(ValueError):
        calc_.total_score(att=var_6, lab=var_18, quiz1=var_6, quiz2=var_18, exam=var_18)


@pytest.mark.xfail(strict=True)
def test_27():
    var_6 = True
    var_86 = calc_.scholarship(gpa_val=3.8, credits=var_6, has_violation=set())
    assert var_86 == 50
    var_87 = calc_.scholarship(gpa_val=3.4, credits=var_86, has_violation=None)
    assert var_87 == 70
    var_88 = lambda *args, **kwargs: ["Ирц 0-10 хооронд,B,B,Ирц 0-10 хооронд", True]
    calc_.scholarship(gpa_val=var_6, credits=var_88, has_violation=var_88)
