# Лаб 13: Автомат тест үүсгэлт (Pynguin, Hypothesis, LLM)

Оюутан: О.Сайнзаяа, Оюутны код B252270209

## Орчин

Хувилбарууд `results/env.txt`-д: Python 3.10.22 (Python 3.14 дээр Pynguin туршилтын түвшинд тул 3.10-ийг brew-ээр суулгасан), pytest 8.4.2, pytest-cov 7.1.0, hypothesis 6.168.5, pynguin 0.48.0, mutmut 3.10.0.

Тест хавтас `calc.py`-аас тусдаа тул `pytest.ini`-д `pythonpath = .` тохируулсан (ингэснээр `pytest tests_pynguin` шууд ажиллана).

## A: Pynguin (хайлтад суурилсан)

Ажиллуулсан тушаал (`--seed 42` нэмсэн, үр дүнг давтахын тулд):

~~~bash
export PYNGUIN_DANGER_AWARE=1
pynguin --project-path . --module-name calc --output-path tests_pynguin --maximum-search-time 120 --seed 42
pytest tests_pynguin -q
pytest tests_pynguin --cov=calc --cov-report=term-missing --cov-branch
~~~

Үр дүн: `27 passed, 1 xfailed` (`results/pynguin-pytest.txt`). Хамралт: **Line 100%, Branch 100%** (39 statement, 30 branch, `results/pynguin-cov.txt`). Үүссэн файл `tests_pynguin/test_calc.py` 222 мөр. Pynguin-ий ажиллагааны лог `results/pynguin-run.txt`-д бий, түүнд `Experienced timeout from test-case execution` анхааруулга 8 удаа гарсан.

### Үүссэн тестийн ажиглалт

- `calc.py`-д type annotation байхгүй тул Pynguin оролтыг төрөл мэдэхгүйгээр сонгосон: `gpa_val=True`, `credits=False`, `has_violation=calc_.letter_grade` (функц), `set()`, `[]`, `b"T\xda"`, `complex(...)`, `lambda` зэрэг бодит хэрэглээнд байхгүй хачин оролт олон бий. Хүн ингэж тест бичихгүй.
- Assertion нь одоогийн зан төлөвийг тэмдэглэсэн regression маягийн: жишээ нь `scholarship(gpa_val=True, credits=True, has_violation=calc_.letter_grade) == 0`, `letter_grade(score=3.0) == "F"`, `total_score(...) == 0`. Эдгээр нь "код яг одоо юу буцааж байна" гэдгийг хадгалдаг, "юу буцаах ёстой" гэдгийг биш.
- Алдааны замыг `pytest.raises(ValueError)`-ээр шалгадаг (`gpa(scores=())`, `scholarship(..., credits=-1036.46, ...)`), гэхдээ ямар мөрийн ямар заагаас болж алдаа гарсныг (жишээ нь зааг утга) зориуд сонгодоггүй.
- Нэг тест (`test_27`) `@pytest.mark.xfail(strict=True)` тэмдэглэгдсэн: хачин оролтоос ValueError биш өөр алдаа гарсан тул Pynguin үүнийг "унах ёстой" гэж тэмдэглэсэн.
- Хүний бичсэн тестээс ялгаа: нэр нь утгагүй (`test_0`, `var_6`), нэг тест олон зүйлийг холин шалгадаг, зорилго нь хамралт (мөр/branch) нэмэх, харин домэйны зааг утгыг мэдэж сонгодоггүй.

### Pynguin нуугдсан алдааг олсон уу?

Үгүй гэж үзэж байна. Бүх тест одоогийн кодод **ногоон** байна, өөрөөр хэлбэл ямар ч тест спецификацийн зөрчлийг илрүүлээгүй. Pynguin-ий assertion-ууд нь кодын одоогийн зан төлөвийг "зөв" гэж тэмдэглэдэг тул код буруу байсан ч тэр буруу утгыг баталгаажуулдаг. Спецификацийг (docstring) мэдэхгүй учир "энэ утга буруу" гэж хэлж чадахгүй. Line ба branch хамралт 100% хүрсэн ч алдаа олдоогүй нь хамралт ≠ алдаа олдох гэдгийг харуулж байна.
