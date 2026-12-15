# Лаб 13: Автомат тест үүсгэлт (Pynguin, Hypothesis, LLM)

Оюутан: О.Сайнзаяа
Оюутны код: B252270209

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

## C: LLM (хоёр AI-гийн уралдаан)

AI 1 = **Gemini**, AI 2 = **ChatGPT**. Хоёуланд нь шинэ chat дээр `calc.py`-г (спецификацитай нь) өгч ижил prompt-оор асуусан:

~~~text
Энэ Python модульд орчин үеийн pytest тестүүд бич: зааг утгууд, алдааны замууд, parametrize ашигла. Спецификаци нь docstring-д бий.
~~~

| | AI 1 (Gemini) | AI 2 (ChatGPT) |
|---|---|---|
| Файл | `tests_ai1/test_calc_ai1.py` | `tests_ai2/test_calc_ai2.py` |
| Эхний ажиллуулалт (засаагүй) | `2 failed, 76 passed` (`results/ai1-run-raw.txt`) | `1 failed, 55 passed` (`results/ai2-run-raw.txt`) |
| Хамралт (өмнө) | 100% line, 100% branch (`results/ai1-cov-before.txt`) | 100% line, 100% branch (`results/ai2-cov-before.txt`) |
# Лаб 13: Автомат тест үүсгэлт (Pynguin, Hypothesis, LLM)

Оюутан: О.Сайнзаяа
Оюутны код: B252270209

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

## C: LLM (хоёр AI-гийн уралдаан)

AI 1 = **Gemini**, AI 2 = **ChatGPT**. Хоёуланд нь шинэ chat дээр `calc.py`-г (спецификацитай нь) өгч ижил prompt-оор асуусан:

~~~text
Энэ Python модульд орчин үеийн pytest тестүүд бич: зааг утгууд, алдааны замууд, parametrize ашигла. Спецификаци нь docstring-д бий.
~~~

| | AI 1 (Gemini) | AI 2 (ChatGPT) |
|---|---|---|
| Файл | `tests_ai1/test_calc_ai1.py` | `tests_ai2/test_calc_ai2.py` |
| Эхний ажиллуулалт (засаагүй) | `2 failed, 76 passed` (`results/ai1-run-raw.txt`) | `1 failed, 55 passed` (`results/ai2-run-raw.txt`) |
| Хамралт (өмнө) | 100% line, 100% branch (`results/ai1-cov-before.txt`) | 100% line, 100% branch (`results/ai2-cov-before.txt`) |

Анхны (засаагүй) тестүүд нь `1f8b68d` commit-д бий.

### Засварын бүртгэл (hallucination?)

Унасан тест бүр нь **кодын алдааг зөв барьсан** (`calc.py` мөр 62-ын `lab > 50`, спец 40), AI-ийн тестийн алдаа биш:

| Тест | Яагаад унасан | Ангилал |
|------|---------------|---------|
| AI 1: `[5-40.01-5-5-15]` | `lab=40.01` дээр ValueError гарах ёстой, гарсангүй | Кодын алдаа |
| AI 1: `[10-50-10-10-30]` | `lab=50` дээр ValueError гарах ёстой, гарсангүй | Кодын алдаа |
| AI 2: `[parts3-Лаб]` | `(0, 40.01, 0, 0, 0)` дээр ValueError гарах ёстой, гарсангүй | Кодын алдаа |

Засвар: эдгээр тестийг **устгаагүй**, `pytest.param(..., marks=XFAIL_LAB)` (`xfail(strict=True)`, шалтгаан бичсэн) болгосон. Ингэснээр багц ногоон боловч алдаа харагдсан хэвээр, `calc.py` зассан үед тест `XPASS(strict)` гэж унаж сануулна. Үр дүн: AI 1 `76 passed, 2 xfailed` (`results/ai1-run-xfail.txt`), AI 2 `55 passed, 1 xfailed` (`results/ai2-run-xfail.txt`).

Энэ удаад ямар ч AI тестийн сэтгэлээр зохиосон (hallucinated) assertion унаагүй. Гэхдээ дараах сул талуудыг ажигласан:
- AI 1 нь ашиглагдаагүй `import math` оруулсан.
- AI 1 нь алдааны **мессежийг** шалгаагүй, `pytest.raises(ValueError)`-ээр зөвхөн төрлийг шалгасан (доорх mutation үр дүнгээс харагдана).
- AI 2-ийн `test_total_score_never_exceeds_100` нь зөвхөн нэг цэг (10+40+10+10+30) шалгадаг тул "үргэлж 0-100" гэсэн шинж чанарыг шалгадаггүй.

### Хэмжүүрээр давтах (mutation testing)

Хамралт 100% хүрсэн тул дутуу мөр байсангүй. Иймд хэмжүүрийг **mutation score** (`mutmut`) болгосон. Тохиргоо (`setup.cfg` нь түр, git-д ороогүй):

~~~bash
printf '[mutmut]\nsource_paths=calc.py\npytest_add_cli_args_test_selection=tests_ai1/\nalso_copy=\n    tests_ai1\n    pytest.ini\n' > setup.cfg
rm -rf mutants
mutmut run
mutmut results
~~~

| Багц | Killed | Survived | Score | Файл |
|------|--------|----------|-------|------|
| AI 1 (өмнө) | 81 | 26 | 81/107 = 75.7% | `results/ai1-mutmut-before.txt` |
| AI 2 | 90 | 17 | 90/107 = 84.1% | `results/ai2-mutmut-before.txt` |
| Pynguin | 49 | 58 | 49/107 = 45.8% | `results/pynguin-mutmut-before.txt` |

AI 1-ийн 26 survivor-ын 25 нь алдааны мессежийн текст өөрчилсөн мутант, 1 нь `lab > 51` зааг (`results/ai1-survivor-diffs.txt`). Эдгээрийг Gemini-д хэлж нэмэлт тест (`tests_ai1/test_calc_ai1_round2.py`, 22 тест) бичүүлсэн. Түүний `lab=40.01` ба `lab=50` кейс мөн кодын алдаанаас унасан тул мөн `xfail`-аар тэмдэглэсэн (анхны ажиллуулалт `results/ai1-run-round2-raw.txt`: `2 failed, 20 passed`).

| AI 1 | Өмнө | Дараа |
|------|------|-------|
| Тест | 78 | 100 (`96 passed, 4 xfailed`, `results/ai1-run-round2-xfail.txt`) |
| Mutation score | 81/107 = 75.7% | **107/107 = 100%** (`results/ai1-mutmut-after.txt`) |
| Хамралт | 100% line, 100% branch | 100% line, 100% branch (`results/ai1-cov-after.txt`) |

### Нуугдсан алдааг олсон уу?

Тийм, хоёр AI хоёулаа. Тэд спецификацийг (lab 0-40) уншиж `lab=40.01` гэх зэрэг заагийн гаднах утгыг зөв ValueError гэж хүлээсэн, код 50-аар шалгаж байгаа тул тест унасан. Спецификацийг өгсөн үед л боломжтой: тест нь "юу буцаах ёстой" гэсэн oracle-тай болдог. Pynguin-д энэ oracle байхгүй тул одоогийн зан төлөвийг л тэмдэглэнэ.

## Харьцуулалт

| Арга | Line % | Branch % | Mutation score | Нуугдсан алдааг олсон уу? |
|------|--------|----------|----------------|---------------------------|
| Pynguin | 100 | 100 | 49/107 = 45.8% | Үгүй (бүх тест ногоон) |
| Hypothesis | 97 * | 97 * | хэмжээгүй ** | Тийм (`lab=41.0`) |
| AI 1 (Gemini) | 100 | 100 | 75.7% → 100% (давталтын дараа) | Тийм (`lab=40.01`, `lab=50`) |
| AI 2 (ChatGPT) | 100 | 100 | 84.1% | Тийм (`lab=40.01`) |

\* `coverage.py`-ийн нэгдсэн (line+branch) 97%: 1 мөр (мөр 47) ба 1 branch дутуу (`results/hypothesis-cov.txt`).
\** Hypothesis багцад нэг тест улаан (алдаа олсон) тул `mutmut` (ногоон багц шаарддаг) ажиллуулаагүй.

## Дүгнэлт

Pynguin 100% line ба branch хамралтад хүрсэн ч assertion нь кодын одоогийн зан төлөвийг "зөв" гэж тэмдэглэдэг тул нуугдсан алдааг олсонгүй, mutation score хамгийн бага (45.8%) байв. Hypothesis нь спецификациас өргөн мужтай оролт үүсгэж алдааг шууд олж, хамгийн жижиг сөрөг жишээг (`lab=41.0`) өгсөн ч шинж чанарыг хүн өөрөө бичих ёстой, түүнд домэйны мэдлэг шаардлагатай. LLM-ууд спецификацийг уншиж зааг утга, алдааны замыг сайн сонгон хоёулаа алдааг олсон, гэхдээ тэдгээрийн тест хүний шалгалтгүйгээр бүрэн итгэмжтэй биш (AI 1 мессеж шалгаагүй, AI 2-ийн нэг шинж чанар сул). Хамралт өндөр нь алдаа олдох гэсэн үг биш: Pynguin 100% хамралттай ч алдаа олоогүй, харин Hypothesis 97%-иар олсон (Лекц 9, 11-ийн хамралт нь шаардлагатай ч хангалтгүй нөхцөл гэсэн санаатай нийцнэ). Хамралт 100% байхад mutation score нь AI 1-ийн 75.7% гэсэн сул талыг илрүүлж, survivor-уудыг AI-д хэлэхэд score 100% болсон нь хэмжүүрээр давтах мөчлөг хамралтаас илүү хатуу чиглүүлдгийг харуулав. Спецификацгүй (oracle-гүй) үед автомат аргууд зөвхөн одоогийн зан төлөвийг баталдаг тул спецификац эсвэл шинж чанар нь алдаа олдох гол нөхцөл болж байна. Хуучин, спецификацгүй кодод regression "аюулгүйн тор" болгож Pynguin, тодорхой инвариант ба гэрээтэй цөм логикт (тооцоо, зөвшөөрөл) Hypothesis, хурдан суурь тест ба давталттай сайжруулалтад LLM-ийг mutation/coverage хэмжүүртэй хослуулан ашиглана. Ямар ч арга дангаараа хангалтгүй, хамгийн сайн нь гурвыг хослуулж, хэмжүүрээр (mutation score) шалгаж, хүн эцсийн хяналт хийх явдал юм.
# Лаб 13: Автомат тест үүсгэлт (Pynguin, Hypothesis, LLM)

Оюутан: О.Сайнзаяа
Оюутны код: B252270209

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

## C: LLM (хоёр AI-гийн уралдаан)

AI 1 = **Gemini**, AI 2 = **ChatGPT**. Хоёуланд нь шинэ chat дээр `calc.py`-г (спецификацитай нь) өгч ижил prompt-оор асуусан:

~~~text
Энэ Python модульд орчин үеийн pytest тестүүд бич: зааг утгууд, алдааны замууд, parametrize ашигла. Спецификаци нь docstring-д бий.
~~~

| | AI 1 (Gemini) | AI 2 (ChatGPT) |
|---|---|---|
| Файл | `tests_ai1/test_calc_ai1.py` | `tests_ai2/test_calc_ai2.py` |
| Эхний ажиллуулалт (засаагүй) | `2 failed, 76 passed` (`results/ai1-run-raw.txt`) | `1 failed, 55 passed` (`results/ai2-run-raw.txt`) |
| Хамралт (өмнө) | 100% line, 100% branch (`results/ai1-cov-before.txt`) | 100% line, 100% branch (`results/ai2-cov-before.txt`) |

Анхны (засаагүй) тестүүд нь `1f8b68d` commit-д бий.

### Засварын бүртгэл (hallucination?)

Унасан тест бүр нь **кодын алдааг зөв барьсан** (`calc.py` мөр 62-ын `lab > 50`, спец 40), AI-ийн тестийн алдаа биш:

| Тест | Яагаад унасан | Ангилал |
|------|---------------|---------|
| AI 1: `[5-40.01-5-5-15]` | `lab=40.01` дээр ValueError гарах ёстой, гарсангүй | Кодын алдаа |
| AI 1: `[10-50-10-10-30]` | `lab=50` дээр ValueError гарах ёстой, гарсангүй | Кодын алдаа |
| AI 2: `[parts3-Лаб]` | `(0, 40.01, 0, 0, 0)` дээр ValueError гарах ёстой, гарсангүй | Кодын алдаа |

Засвар: эдгээр тестийг **устгаагүй**, `pytest.param(..., marks=XFAIL_LAB)` (`xfail(strict=True)`, шалтгаан бичсэн) болгосон. Ингэснээр багц ногоон боловч алдаа харагдсан хэвээр, `calc.py` зассан үед тест `XPASS(strict)` гэж унаж сануулна. Үр дүн: AI 1 `76 passed, 2 xfailed` (`results/ai1-run-xfail.txt`), AI 2 `55 passed, 1 xfailed` (`results/ai2-run-xfail.txt`).

Энэ удаад ямар ч AI тестийн сэтгэлээр зохиосон (hallucinated) assertion унаагүй. Гэхдээ дараах сул талуудыг ажигласан:
- AI 1 нь ашиглагдаагүй `import math` оруулсан.
- AI 1 нь алдааны **мессежийг** шалгаагүй, `pytest.raises(ValueError)`-ээр зөвхөн төрлийг шалгасан (доорх mutation үр дүнгээс харагдана).
- AI 2-ийн `test_total_score_never_exceeds_100` нь зөвхөн нэг цэг (10+40+10+10+30) шалгадаг тул "үргэлж 0-100" гэсэн шинж чанарыг шалгадаггүй.

### Хэмжүүрээр давтах (mutation testing)

Хамралт 100% хүрсэн тул дутуу мөр байсангүй. Иймд хэмжүүрийг **mutation score** (`mutmut`) болгосон. Тохиргоо (`setup.cfg` нь түр, git-д ороогүй):

~~~bash
printf '[mutmut]\nsource_paths=calc.py\npytest_add_cli_args_test_selection=tests_ai1/\nalso_copy=\n    tests_ai1\n    pytest.ini\n' > setup.cfg
rm -rf mutants
mutmut run
mutmut results
~~~

| Багц | Killed | Survived | Score | Файл |
|------|--------|----------|-------|------|
| AI 1 (өмнө) | 81 | 26 | 81/107 = 75.7% | `results/ai1-mutmut-before.txt` |
| AI 2 | 90 | 17 | 90/107 = 84.1% | `results/ai2-mutmut-before.txt` |
| Pynguin | 49 | 58 | 49/107 = 45.8% | `results/pynguin-mutmut-before.txt` |

AI 1-ийн 26 survivor-ын 25 нь алдааны мессежийн текст өөрчилсөн мутант, 1 нь `lab > 51` зааг (`results/ai1-survivor-diffs.txt`). Эдгээрийг Gemini-д хэлж нэмэлт тест (`tests_ai1/test_calc_ai1_round2.py`, 22 тест) бичүүлсэн. Түүний `lab=40.01` ба `lab=50` кейс мөн кодын алдаанаас унасан тул мөн `xfail`-аар тэмдэглэсэн (анхны ажиллуулалт `results/ai1-run-round2-raw.txt`: `2 failed, 20 passed`).

| AI 1 | Өмнө | Дараа |
|------|------|-------|
| Тест | 78 | 100 (`96 passed, 4 xfailed`, `results/ai1-run-round2-xfail.txt`) |
| Mutation score | 81/107 = 75.7% | **107/107 = 100%** (`results/ai1-mutmut-after.txt`) |
| Хамралт | 100% line, 100% branch | 100% line, 100% branch (`results/ai1-cov-after.txt`) |

### Нуугдсан алдааг олсон уу?

Тийм, хоёр AI хоёулаа. Тэд спецификацийг (lab 0-40) уншиж `lab=40.01` гэх зэрэг заагийн гаднах утгыг зөв ValueError гэж хүлээсэн, код 50-аар шалгаж байгаа тул тест унасан. Спецификацийг өгсөн үед л боломжтой: тест нь "юу буцаах ёстой" гэсэн oracle-тай болдог. Pynguin-д энэ oracle байхгүй тул одоогийн зан төлөвийг л тэмдэглэнэ.

## Харьцуулалт

| Арга | Line % | Branch % | Mutation score | Нуугдсан алдааг олсон уу? |
|------|--------|----------|----------------|---------------------------|
| Pynguin | 100 | 100 | 49/107 = 45.8% | Үгүй (бүх тест ногоон) |
| Hypothesis | 97 * | 97 * | хэмжээгүй ** | Тийм (`lab=41.0`) |
| AI 1 (Gemini) | 100 | 100 | 75.7% → 100% (давталтын дараа) | Тийм (`lab=40.01`, `lab=50`) |
| AI 2 (ChatGPT) | 100 | 100 | 84.1% | Тийм (`lab=40.01`) |

\* `coverage.py`-ийн нэгдсэн (line+branch) 97%: 1 мөр (мөр 47) ба 1 branch дутуу (`results/hypothesis-cov.txt`).
\** Hypothesis багцад нэг тест улаан (алдаа олсон) тул `mutmut` (ногоон багц шаарддаг) ажиллуулаагүй.

## Дүгнэлт

Pynguin 100% line ба branch хамралтад хүрсэн ч assertion нь кодын одоогийн зан төлөвийг "зөв" гэж тэмдэглэдэг тул нуугдсан алдааг олсонгүй, mutation score хамгийн бага (45.8%) байв. Hypothesis нь спецификациас өргөн мужтай оролт үүсгэж алдааг шууд олж, хамгийн жижиг сөрөг жишээг (`lab=41.0`) өгсөн ч шинж чанарыг хүн өөрөө бичих ёстой, түүнд домэйны мэдлэг шаардлагатай. LLM-ууд спецификацийг уншиж зааг утга, алдааны замыг сайн сонгон хоёулаа алдааг олсон, гэхдээ тэдгээрийн тест хүний шалгалтгүйгээр бүрэн итгэмжтэй биш (AI 1 мессеж шалгаагүй, AI 2-ийн нэг шинж чанар сул). Хамралт өндөр нь алдаа олдох гэсэн үг биш: Pynguin 100% хамралттай ч алдаа олоогүй, харин Hypothesis 97%-иар олсон (Лекц 9, 11-ийн хамралт нь шаардлагатай ч хангалтгүй нөхцөл гэсэн санаатай нийцнэ). Хамралт 100% байхад mutation score нь AI 1-ийн 75.7% гэсэн сул талыг илрүүлж, survivor-уудыг AI-д хэлэхэд score 100% болсон нь хэмжүүрээр давтах мөчлөг хамралтаас илүү хатуу чиглүүлдгийг харуулав. Спецификацгүй (oracle-гүй) үед автомат аргууд зөвхөн одоогийн зан төлөвийг баталдаг тул спецификац эсвэл шинж чанар нь алдаа олдох гол нөхцөл болж байна. Хуучин, спецификацгүй кодод regression "аюулгүйн тор" болгож Pynguin, тодорхой инвариант ба гэрээтэй цөм логикт (тооцоо, зөвшөөрөл) Hypothesis, хурдан суурь тест ба давталттай сайжруулалтад LLM-ийг mutation/coverage хэмжүүртэй хослуулан ашиглана. Ямар ч арга дангаараа хангалтгүй, хамгийн сайн нь гурвыг хослуулж, хэмжүүрээр (mutation score) шалгаж, хүн эцсийн хяналт хийх явдал юм.
# Лаб 13: Автомат тест үүсгэлт (Pynguin, Hypothesis, LLM)

Оюутан: О.Сайнзаяа
Оюутны код: B252270209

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

## C: LLM (хоёр AI-гийн уралдаан)

AI 1 = **Gemini**, AI 2 = **ChatGPT**. Хоёуланд нь шинэ chat дээр `calc.py`-г (спецификацитай нь) өгч ижил prompt-оор асуусан:

~~~text
Энэ Python модульд орчин үеийн pytest тестүүд бич: зааг утгууд, алдааны замууд, parametrize ашигла. Спецификаци нь docstring-д бий.
~~~

| | AI 1 (Gemini) | AI 2 (ChatGPT) |
|---|---|---|
| Файл | `tests_ai1/test_calc_ai1.py` | `tests_ai2/test_calc_ai2.py` |
| Эхний ажиллуулалт (засаагүй) | `2 failed, 76 passed` (`results/ai1-run-raw.txt`) | `1 failed, 55 passed` (`results/ai2-run-raw.txt`) |
| Хамралт (өмнө) | 100% line, 100% branch (`results/ai1-cov-before.txt`) | 100% line, 100% branch (`results/ai2-cov-before.txt`) |

Анхны (засаагүй) тестүүд нь `1f8b68d` commit-д бий.

### Засварын бүртгэл (hallucination?)

Унасан тест бүр нь **кодын алдааг зөв барьсан** (`calc.py` мөр 62-ын `lab > 50`, спец 40), AI-ийн тестийн алдаа биш:

| Тест | Яагаад унасан | Ангилал |
|------|---------------|---------|
| AI 1: `[5-40.01-5-5-15]` | `lab=40.01` дээр ValueError гарах ёстой, гарсангүй | Кодын алдаа |
| AI 1: `[10-50-10-10-30]` | `lab=50` дээр ValueError гарах ёстой, гарсангүй | Кодын алдаа |
| AI 2: `[parts3-Лаб]` | `(0, 40.01, 0, 0, 0)` дээр ValueError гарах ёстой, гарсангүй | Кодын алдаа |

Засвар: эдгээр тестийг **устгаагүй**, `pytest.param(..., marks=XFAIL_LAB)` (`xfail(strict=True)`, шалтгаан бичсэн) болгосон. Ингэснээр багц ногоон боловч алдаа харагдсан хэвээр, `calc.py` зассан үед тест `XPASS(strict)` гэж унаж сануулна. Үр дүн: AI 1 `76 passed, 2 xfailed` (`results/ai1-run-xfail.txt`), AI 2 `55 passed, 1 xfailed` (`results/ai2-run-xfail.txt`).

Энэ удаад ямар ч AI тестийн сэтгэлээр зохиосон (hallucinated) assertion унаагүй. Гэхдээ дараах сул талуудыг ажигласан:
- AI 1 нь ашиглагдаагүй `import math` оруулсан.
- AI 1 нь алдааны **мессежийг** шалгаагүй, `pytest.raises(ValueError)`-ээр зөвхөн төрлийг шалгасан (доорх mutation үр дүнгээс харагдана).
- AI 2-ийн `test_total_score_never_exceeds_100` нь зөвхөн нэг цэг (10+40+10+10+30) шалгадаг тул "үргэлж 0-100" гэсэн шинж чанарыг шалгадаггүй.

### Хэмжүүрээр давтах (mutation testing)

Хамралт 100% хүрсэн тул дутуу мөр байсангүй. Иймд хэмжүүрийг **mutation score** (`mutmut`) болгосон. Тохиргоо (`setup.cfg` нь түр, git-д ороогүй):

~~~bash
printf '[mutmut]\nsource_paths=calc.py\npytest_add_cli_args_test_selection=tests_ai1/\nalso_copy=\n    tests_ai1\n    pytest.ini\n' > setup.cfg
rm -rf mutants
mutmut run
mutmut results
~~~

| Багц | Killed | Survived | Score | Файл |
|------|--------|----------|-------|------|
| AI 1 (өмнө) | 81 | 26 | 81/107 = 75.7% | `results/ai1-mutmut-before.txt` |
| AI 2 | 90 | 17 | 90/107 = 84.1% | `results/ai2-mutmut-before.txt` |
| Pynguin | 49 | 58 | 49/107 = 45.8% | `results/pynguin-mutmut-before.txt` |

AI 1-ийн 26 survivor-ын 25 нь алдааны мессежийн текст өөрчилсөн мутант, 1 нь `lab > 51` зааг (`results/ai1-survivor-diffs.txt`). Эдгээрийг Gemini-д хэлж нэмэлт тест (`tests_ai1/test_calc_ai1_round2.py`, 22 тест) бичүүлсэн. Түүний `lab=40.01` ба `lab=50` кейс мөн кодын алдаанаас унасан тул мөн `xfail`-аар тэмдэглэсэн (анхны ажиллуулалт `results/ai1-run-round2-raw.txt`: `2 failed, 20 passed`).

| AI 1 | Өмнө | Дараа |
|------|------|-------|
| Тест | 78 | 100 (`96 passed, 4 xfailed`, `results/ai1-run-round2-xfail.txt`) |
| Mutation score | 81/107 = 75.7% | **107/107 = 100%** (`results/ai1-mutmut-after.txt`) |
| Хамралт | 100% line, 100% branch | 100% line, 100% branch (`results/ai1-cov-after.txt`) |

### Нуугдсан алдааг олсон уу?

Тийм, хоёр AI хоёулаа. Тэд спецификацийг (lab 0-40) уншиж `lab=40.01` гэх зэрэг заагийн гаднах утгыг зөв ValueError гэж хүлээсэн, код 50-аар шалгаж байгаа тул тест унасан. Спецификацийг өгсөн үед л боломжтой: тест нь "юу буцаах ёстой" гэсэн oracle-тай болдог. Pynguin-д энэ oracle байхгүй тул одоогийн зан төлөвийг л тэмдэглэнэ.

## Харьцуулалт

| Арга | Line % | Branch % | Mutation score | Нуугдсан алдааг олсон уу? |
|------|--------|----------|----------------|---------------------------|
| Pynguin | 100 | 100 | 49/107 = 45.8% | Үгүй (бүх тест ногоон) |
| Hypothesis | 97 * | 97 * | хэмжээгүй ** | Тийм (`lab=41.0`) |
| AI 1 (Gemini) | 100 | 100 | 75.7% → 100% (давталтын дараа) | Тийм (`lab=40.01`, `lab=50`) |
| AI 2 (ChatGPT) | 100 | 100 | 84.1% | Тийм (`lab=40.01`) |

\* `coverage.py`-ийн нэгдсэн (line+branch) 97%: 1 мөр (мөр 47) ба 1 branch дутуу (`results/hypothesis-cov.txt`).
\** Hypothesis багцад нэг тест улаан (алдаа олсон) тул `mutmut` (ногоон багц шаарддаг) ажиллуулаагүй.

## Дүгнэлт

Pynguin 100% line ба branch хамралтад хүрсэн ч assertion нь кодын одоогийн зан төлөвийг "зөв" гэж тэмдэглэдэг тул нуугдсан алдааг олсонгүй, mutation score хамгийн бага (45.8%) байв. Hypothesis нь спецификациас өргөн мужтай оролт үүсгэж алдааг шууд олж, хамгийн жижиг сөрөг жишээг (`lab=41.0`) өгсөн ч шинж чанарыг хүн өөрөө бичих ёстой, түүнд домэйны мэдлэг шаардлагатай. LLM-ууд спецификацийг уншиж зааг утга, алдааны замыг сайн сонгон хоёулаа алдааг олсон, гэхдээ тэдгээрийн тест хүний шалгалтгүйгээр бүрэн итгэмжтэй биш (AI 1 мессеж шалгаагүй, AI 2-ийн нэг шинж чанар сул). Хамралт өндөр нь алдаа олдох гэсэн үг биш: Pynguin 100% хамралттай ч алдаа олоогүй, харин Hypothesis 97%-иар олсон (Лекц 9, 11-ийн хамралт нь шаардлагатай ч хангалтгүй нөхцөл гэсэн санаатай нийцнэ). Хамралт 100% байхад mutation score нь AI 1-ийн 75.7% гэсэн сул талыг илрүүлж, survivor-уудыг AI-д хэлэхэд score 100% болсон нь хэмжүүрээр давтах мөчлөг хамралтаас илүү хатуу чиглүүлдгийг харуулав. Спецификацгүй (oracle-гүй) үед автомат аргууд зөвхөн одоогийн зан төлөвийг баталдаг тул спецификац эсвэл шинж чанар нь алдаа олдох гол нөхцөл болж байна. Хуучин, спецификацгүй кодод regression "аюулгүйн тор" болгож Pynguin, тодорхой инвариант ба гэрээтэй цөм логикт (тооцоо, зөвшөөрөл) Hypothesis, хурдан суурь тест ба давталттай сайжруулалтад LLM-ийг mutation/coverage хэмжүүртэй хослуулан ашиглана. Ямар ч арга дангаараа хангалтгүй, хамгийн сайн нь гурвыг хослуулж, хэмжүүрээр (mutation score) шалгаж, хүн эцсийн хяналт хийх явдал юм.

Анхны (засаагүй) тестүүд нь `1f8b68d` commit-д бий.

### Засварын бүртгэл (hallucination?)

Унасан тест бүр нь **кодын алдааг зөв барьсан** (`calc.py` мөр 62-ын `lab > 50`, спец 40), AI-ийн тестийн алдаа биш:

| Тест | Яагаад унасан | Ангилал |
|------|---------------|---------|
| AI 1: `[5-40.01-5-5-15]` | `lab=40.01` дээр ValueError гарах ёстой, гарсангүй | Кодын алдаа |
| AI 1: `[10-50-10-10-30]` | `lab=50` дээр ValueError гарах ёстой, гарсангүй | Кодын алдаа |
| AI 2: `[parts3-Лаб]` | `(0, 40.01, 0, 0, 0)` дээр ValueError гарах ёстой, гарсангүй | Кодын алдаа |

Засвар: эдгээр тестийг **устгаагүй**, `pytest.param(..., marks=XFAIL_LAB)` (`xfail(strict=True)`, шалтгаан бичсэн) болгосон. Ингэснээр багц ногоон боловч алдаа харагдсан хэвээр, `calc.py` зассан үед тест `XPASS(strict)` гэж унаж сануулна. Үр дүн: AI 1 `76 passed, 2 xfailed` (`results/ai1-run-xfail.txt`), AI 2 `55 passed, 1 xfailed` (`results/ai2-run-xfail.txt`).

Энэ удаад ямар ч AI тестийн сэтгэлээр зохиосон (hallucinated) assertion унаагүй. Гэхдээ дараах сул талуудыг ажигласан:
- AI 1 нь ашиглагдаагүй `import math` оруулсан.
- AI 1 нь алдааны **мессежийг** шалгаагүй, `pytest.raises(ValueError)`-ээр зөвхөн төрлийг шалгасан (доорх mutation үр дүнгээс харагдана).
- AI 2-ийн `test_total_score_never_exceeds_100` нь зөвхөн нэг цэг (10+40+10+10+30) шалгадаг тул "үргэлж 0-100" гэсэн шинж чанарыг шалгадаггүй.

### Хэмжүүрээр давтах (mutation testing)

Хамралт 100% хүрсэн тул дутуу мөр байсангүй. Иймд хэмжүүрийг **mutation score** (`mutmut`) болгосон. Тохиргоо (`setup.cfg` нь түр, git-д ороогүй):

~~~bash
printf '[mutmut]\nsource_paths=calc.py\npytest_add_cli_args_test_selection=tests_ai1/\nalso_copy=\n    tests_ai1\n    pytest.ini\n' > setup.cfg
rm -rf mutants
mutmut run
mutmut results
~~~

| Багц | Killed | Survived | Score | Файл |
|------|--------|----------|-------|------|
| AI 1 (өмнө) | 81 | 26 | 81/107 = 75.7% | `results/ai1-mutmut-before.txt` |
| AI 2 | 90 | 17 | 90/107 = 84.1% | `results/ai2-mutmut-before.txt` |
| Pynguin | 49 | 58 | 49/107 = 45.8% | `results/pynguin-mutmut-before.txt` |

AI 1-ийн 26 survivor-ын 25 нь алдааны мессежийн текст өөрчилсөн мутант, 1 нь `lab > 51` зааг (`results/ai1-survivor-diffs.txt`). Эдгээрийг Gemini-д хэлж нэмэлт тест (`tests_ai1/test_calc_ai1_round2.py`, 22 тест) бичүүлсэн. Түүний `lab=40.01` ба `lab=50` кейс мөн кодын алдаанаас унасан тул мөн `xfail`-аар тэмдэглэсэн (анхны ажиллуулалт `results/ai1-run-round2-raw.txt`: `2 failed, 20 passed`).

| AI 1 | Өмнө | Дараа |
|------|------|-------|
| Тест | 78 | 100 (`96 passed, 4 xfailed`, `results/ai1-run-round2-xfail.txt`) |
| Mutation score | 81/107 = 75.7% | **107/107 = 100%** (`results/ai1-mutmut-after.txt`) |
| Хамралт | 100% line, 100% branch | 100% line, 100% branch (`results/ai1-cov-after.txt`) |

### Нуугдсан алдааг олсон уу?

Тийм, хоёр AI хоёулаа. Тэд спецификацийг (lab 0-40) уншиж `lab=40.01` гэх зэрэг заагийн гаднах утгыг зөв ValueError гэж хүлээсэн, код 50-аар шалгаж байгаа тул тест унасан. Спецификацийг өгсөн үед л боломжтой: тест нь "юу буцаах ёстой" гэсэн oracle-тай болдог. Pynguin-д энэ oracle байхгүй тул одоогийн зан төлөвийг л тэмдэглэнэ.

## Харьцуулалт

| Арга | Line % | Branch % | Mutation score | Нуугдсан алдааг олсон уу? |
|------|--------|----------|----------------|---------------------------|
| Pynguin | 100 | 100 | 49/107 = 45.8% | Үгүй (бүх тест ногоон) |
| Hypothesis | 97 * | 97 * | хэмжээгүй ** | Тийм (`lab=41.0`) |
| AI 1 (Gemini) | 100 | 100 | 75.7% → 100% (давталтын дараа) | Тийм (`lab=40.01`, `lab=50`) |
| AI 2 (ChatGPT) | 100 | 100 | 84.1% | Тийм (`lab=40.01`) |

\* `coverage.py`-ийн нэгдсэн (line+branch) 97%: 1 мөр (мөр 47) ба 1 branch дутуу (`results/hypothesis-cov.txt`).
\** Hypothesis багцад нэг тест улаан (алдаа олсон) тул `mutmut` (ногоон багц шаарддаг) ажиллуулаагүй.

## Дүгнэлт

Pynguin 100% line ба branch хамралтад хүрсэн ч assertion нь кодын одоогийн зан төлөвийг "зөв" гэж тэмдэглэдэг тул нуугдсан алдааг олсонгүй, mutation score хамгийн бага (45.8%) байв. Hypothesis нь спецификациас өргөн мужтай оролт үүсгэж алдааг шууд олж, хамгийн жижиг сөрөг жишээг (`lab=41.0`) өгсөн ч шинж чанарыг хүн өөрөө бичих ёстой, түүнд домэйны мэдлэг шаардлагатай. LLM-ууд спецификацийг уншиж зааг утга, алдааны замыг сайн сонгон хоёулаа алдааг олсон, гэхдээ тэдгээрийн тест хүний шалгалтгүйгээр бүрэн итгэмжтэй биш (AI 1 мессеж шалгаагүй, AI 2-ийн нэг шинж чанар сул). Хамралт өндөр нь алдаа олдох гэсэн үг биш: Pynguin 100% хамралттай ч алдаа олоогүй, харин Hypothesis 97%-иар олсон (Лекц 9, 11-ийн хамралт нь шаардлагатай ч хангалтгүй нөхцөл гэсэн санаатай нийцнэ). Хамралт 100% байхад mutation score нь AI 1-ийн 75.7% гэсэн сул талыг илрүүлж, survivor-уудыг AI-д хэлэхэд score 100% болсон нь хэмжүүрээр давтах мөчлөг хамралтаас илүү хатуу чиглүүлдгийг харуулав. Спецификацгүй (oracle-гүй) үед автомат аргууд зөвхөн одоогийн зан төлөвийг баталдаг тул спецификац эсвэл шинж чанар нь алдаа олдох гол нөхцөл болж байна. Хуучин, спецификацгүй кодод regression "аюулгүйн тор" болгож Pynguin, тодорхой инвариант ба гэрээтэй цөм логикт (тооцоо, зөвшөөрөл) Hypothesis, хурдан суурь тест ба давталттай сайжруулалтад LLM-ийг mutation/coverage хэмжүүртэй хослуулан ашиглана. Ямар ч арга дангаараа хангалтгүй, хамгийн сайн нь гурвыг хослуулж, хэмжүүрээр (mutation score) шалгаж, хүн эцсийн хяналт хийх явдал юм.
