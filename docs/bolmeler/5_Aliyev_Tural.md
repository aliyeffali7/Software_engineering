# Əliyev Tural — Hesabatlar və qrafiklər

Servo Lite · müdafiəyə hazırlıq vərəqi

**Sənin hissən:** hesabatlar modulu (`reports`) və qrafiklər. Aylıq gəlir, mənfəət və yığılan ödəniş; ən çox satılan hissələr; ustaların işi; paneldəki qrafik.

Çıxışı Alı edir, amma müəllim bu hissə barədə sualı **sənə** verə bilər.

## 1. Sənin faylların

| Fayl | Nə edir |
|---|---|
| `backend/reports/rules.py` | **Saf funksiyalar:** `check_months()`, `month_keys()`, `month_label()`, `monthly()`, `top_products()`, `mechanics()` |
| `backend/reports/services.py` | Bazadan oxuyur: `completed_rows()`, `collected_by_month()`, `build()` |
| `backend/reports/views.py` | API: `/api/reports/monthly/`, `/top-products/`, `/mechanics/` (yalnız rəhbər) |
| `backend/tests/unit/test_report_rules.py` | Qaydaların unit testləri |
| `backend/tests/integration/test_payments_reports.py` | API testləri (S16, S17) |
| `frontend/src/pages/ReportsPage.tsx` | "Hesabatlar" səhifəsi: dövr seçimi, KPI-lar, qrafik, cədvəl, iki siyahı |
| `frontend/src/components/charts.tsx` | Qrafiklər: `GroupedColumnChart` (sütunlar), `BarList` (zolaqlar), `Legend` |
| `frontend/src/pages/ReportsPage.test.tsx` | Frontend testləri |
| `docs/adr/ADR-005-odenis-hesabat.md` | Hesabat modulunun qərarı (Ülvi ilə birgə) |

## 2. Sənin qaydan: R10

**R10. Hesabat.**
- Hesabata yalnız **tamamlanmış** sifarişlər düşür. Açıq və ləğv edilmiş sifarişlər sayılmır.
- Sifariş **tamamlandığı aya** yazılır, Bakı vaxtı ilə.
- Gəlir = sifarişin yekunu (endirimdən sonra).
- Mənfəət = gəlir − FIFO maya dəyəri (Raulun R2 qaydası).
- Dövr 1 ilə 24 ay arasında olmalıdır, yoxsa 400 R10.
- Hesabatlar yalnız rəhbərə görünür.

**Kodda necə işləyir:**
1. `check_months(months)` dövrü yoxlayır (1–24).
2. `month_keys(today, months)` son N ayın siyahısını qurur. İlin keçidini də düzgün hesablayır, məsələn Noyabr → Yanvar.
3. `completed_rows(since)` bazadan tamamlanmış sifarişləri oxuyur və hər birini sadə `OrderRow`-a çevirir: ay, yekun, maya, xidmət, usta, sətirlər.
4. `monthly(rows, keys, collected)` hər ay üçün sifariş sayını, gəliri, mayanı, mənfəəti və yığılan ödənişi toplayır. Sifariş olmayan ay 0 ilə göstərilir.
5. `top_products()` hissələri satış sayına, bərabər olanda gəlirə görə sıralayır.
6. `mechanics()` ustaları tamamladığı sifariş sayına görə sıralayır. Ustası olmayan sifariş "Təyin olunmayıb" adı ilə göstərilir.

## 3. Sənin ssenariləriniz (Given–When–Then)

**S16. Yalnız tamamlanmış sifariş.** Bu ay 3 sifariş var:
- tamamlanmış: 100 AZN xidmət + 3 filtr, FIFO maya 32 AZN;
- açıq: 500 AZN;
- ləğv edilmiş: 700 AZN.

Aylıq hesabat açılır → bu ay 1 sifariş, gəlir 154 AZN, mənfəət 122 AZN. Açıq və ləğv edilmiş sayılmır.

**S17. Dövr məhduddur.** 30 aylıq hesabat istənir → rədd, `R10`.

## 4. Testlərin

Unit: `test_month_keys_cross_the_year`, `test_s17_period_outside_1_to_24_months_is_refused`, `test_s16_monthly_sums_and_zero_months`, `test_rows_outside_the_period_are_ignored`, `test_top_products_sorted_by_quantity_then_revenue`, `test_mechanics_busiest_first_and_unassigned_named`.

API: `test_s16_report_counts_only_completed_orders`, `test_s17_report_period_is_limited`, `test_r8_mechanic_cannot_see_payments_or_reports`.

Frontend (`ReportsPage.test.tsx`): qrafik, cədvəl və siyahılar görünür; dövr dəyişəndə yeni sorğu gedir; ay fokuslananda tooltip çıxır.

İşlətmək üçün: `cd backend && pytest tests/unit/test_report_rules.py -v`, frontend-də `cd frontend && npm test`.

## 5. Qrafik necə qurulub

- Kitabxana yoxdur. React-da SVG ilə əl ilə çəkilib.
- Hər ay üçün iki sütun: gəlir (göy) və mənfəət (narıncı). Sütunların yuxarısı yumrudur, aralarında boşluq var.
- Siçanı sütunun üstünə gətirəndə və ya klaviatura ilə fokuslananda **tooltip** çıxır: dəqiq rəqəmlər, sifariş sayı, maya dəyəri, yığılan ödəniş.
- Qrafikin altında eyni rəqəmlər **cədvəl** şəklində var, yəni rəng görməyən istifadəçi də rəqəmləri oxuya bilir.
- Rənglər rəng korluğu üçün yoxlanmış palitradandır.

## 6. Demoda sənin hissən

Addım 13: **Hesabatlar** → dövr "12 ay" → sütunun üstünə gəlinir → tooltip. Altda ən çox satılan hissələr və ustalar. Paneldəki "Gəlir və mənfəət" qrafiki də sənin komponentindir.

## 7. Gözlənilən suallar və cavablar

**Mənfəət necə hesablanır?**
Tamamlanmış sifarişin yekunundan (endirimdən sonra) FIFO maya dəyəri çıxılır. Maya dəyəri hissə sifarişə yazılanda partiyanın real alış qiyməti ilə saxlanılır.

**Niyə yalnız tamamlanmış sifarişlər?**
Açıq sifariş hələ dəyişə bilər, ləğv edilmiş isə ümumiyyətlə satış deyil. Hesabat dəyişməyən rəqəmlərə əsaslanmalıdır.

**Ay necə müəyyən olunur?**
Tamamlanma tarixinə görə, Bakı vaxtı ilə. Gecə 00:30-da tamamlanan sifariş yeni aya düşür. UTC ilə saysaq, əvvəlki aya düşərdi.

**"Yığılan ödəniş" gəlirdən niyə fərqlidir?**
Gəlir tamamlanmış işin dəyəridir. Yığılan isə həmin ay kassaya real daxil olan puldur. Müştəri borclu qala bilər və ya köhnə borcunu bu ay ödəyə bilər.

**Niyə 24 ay limiti?**
Həddən böyük sorğu serveri yükləyər. 1-dən az və ya 24-dən çox olsa, 400 R10 qaytarılır (S17).

**Qrafik üçün niyə kitabxana istifadə etmədiniz?**
Lazım olan cəmi iki qrafik növüdür. SVG ilə yazmaq paketi yüngül saxladı və görünüşü, tooltip-i, əlçatanlığı tam idarə etməyə imkan verdi.

**Hesabat hesablaması niyə `rules.py`-dadır?**
Toplama və sıralama saf funksiyalardır, bazasız test olunurlar. `services.py` yalnız bazadan oxuyub onlara verir.
