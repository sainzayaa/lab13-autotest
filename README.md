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

## B: Hypothesis (шинж чанарт суурилсан)

Файл: `tests_hypothesis/test_properties.py`. Тохиргоо: `max_examples=500`, `derandomize=True` (дахин ажиллуулахад ижил үр дүн), `database=None`. Ажиллуулах:

~~~bash
pytest tests_hypothesis -q
pytest tests_hypothesis --cov=calc --cov-branch --cov-report=term-missing
~~~

Үр дүн: `1 failed, 8 passed` (`results/hypothesis-run.txt`). Хамралт (`results/hypothesis-cov.txt`): 39 statement, 1 дутуу (мөр 47), нийт **97%** (line 97%, branch: 30-аас 1 хэсэгчлэн).

| # | Тест | Төрөл |
|---|------|-------|
| 1 | `test_letter_grade_in_valid_set` | Гаралтын олонлог |
| 2 | `test_letter_grade_is_monotone` | Монотон |
| 3 | `test_letter_grade_out_of_range_raises` | Алдааны гэрээ |
| 4 | `test_gpa_within_0_and_4` | Муж / инвариант |
| 5 | `test_gpa_ignores_order` | Метаморф (дарааллыг сольсон) |
| 6 | `test_scholarship_values_and_violation` | Гаралтын олонлог + инвариант |
| 7 | `test_scholarship_monotone_in_gpa` | Монотон |
| 8 | `test_total_score_follows_spec` | Спецификацийн oracle (өргөн муж -5..60) |
| + | `test_gpa_empty_raises` | Алдааны гэрээ (хоосон жагсаалт) |

6 төрөл: гаралтын олонлог, монотон, алдааны гэрээ, муж/инвариант, метаморф, спецификацийн oracle.

### Олдсон алдаа ба сөрөг жишээ

`test_total_score_follows_spec` унасан. Hypothesis-ийн shrinking-ийн хамгийн жижиг сөрөг жишээ (`results/hypothesis-run.txt`):

~~~text
test_total_score_follows_spec(att=0.0, lab=41.0, quiz1=0.0, quiz2=0.0, exam=0.0)
Failed: DID NOT RAISE <class 'ValueError'>
~~~

**Тайлбар:** спецификаци лабын оноог 0-40 гэж заасан, гэтэл `calc.py`-ийн `total_score` лабыг `lab > 50`-аар шалгадаг (мөр 62), тиймээс 41-50 хүртэлх лабын оноо ValueError өгөхгүй хүлээн зөвшөөрөгддөг (алдааны мессеж "Лаб 0-40 хооронд" гэж байгаа нь зааг нь 40 байх ёстойг харуулна). Энэ нь "хүчингүй оролтод ValueError" гэсэн гэрээг зөрчиж, бусад оноотой нийлбэр нь 100-аас давж болно.

Алдааг олсон гол шалтгаан: оролтын мужийг (-5..60) спецификациас **өргөн** үүсгэсэн. Хэрэв `lab`-ийг зөвхөн 0..40-өөр үүсгэсэн бол заагийн гаднах алдаа хэзээ ч олдохгүй байсан. `total_score`-ийн тест `calc.py`-г зассангүй тул энэ commit-д зориуд улаан (Hypothesis-ийн олдворыг үлдээсэн).

Хамралтын дутуу мөр 47 нь `scholarship`-ийн "Буруу оролт" салбар: шинж чанарууд зөвхөн зөв мужаас (gpa 0..4, credits 0..30) оролт үүсгэсэн тул ValueError замд хүрээгүй.
