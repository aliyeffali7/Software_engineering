# Əliyev Raul — Anbar və FIFO

Servo Lite · müdafiəyə hazırlıq vərəqi

**Sənin hissən:** anbar modulu. Məhsullar, partiyalar, FIFO maya dəyəri, alış (qaimə), tədarükçü borcu, alışın ləğvi, malın silinməsi.

Çıxışı Alı edir, amma müəllim bu hissə barədə sualı **sənə** verə bilər. Bu vərəqdəki hər şeyi öz sözlərinlə izah edə bilməlisən.

## 1. Sənin faylların

| Fayl | Nə edir |
|---|---|
| `backend/warehouse/models.py` | Cədvəllər: Product, Batch (partiya), StockMovement (ledger), Supplier, Purchase, PurchaseLine |
| `backend/warehouse/rules.py` | **Saf qaydalar** (bazaya toxunmur): `plan_fifo`, `plan_cost`, `plan_return`, `check_debt_payment`, `check_can_cancel_purchase` |
| `backend/warehouse/services.py` | Tranzaksiyalar və kilidlər: `take_stock`, `return_stock`, `create_purchase`, `pay_supplier`, `cancel_purchase`, `write_off` |
| `backend/warehouse/views.py` | API: `/api/warehouse/products/`, `/purchases/`, `/suppliers/` |
| `backend/tests/unit/test_warehouse_rules.py` | Qaydaların unit testləri (20 test) |
| `frontend/src/pages/ProductsPage.tsx`, `PurchasesPage.tsx`, `SuppliersPage.tsx` | Anbar, alışlar, tədarükçülər ekranları |
| `docs/adr/ADR-003-fifo-partiya-ledger.md` | FIFO qərarının səbəbi |

## 2. Sənin qaydaların

**R1. Stok limiti.** Sifarişə anbarda olandan çox hissə yazmaq olmaz. Say müsbət tam ədəd olmalıdır, stok heç vaxt mənfi olmur.
Kodda: `plan_fifo()` əvvəl bütün partiyaların qalığını toplayır. İstənilən say ondan çoxdursa, `RuleError("R1", ...)` atır.

**R2. FIFO.** Hissə ən köhnə partiyadan çıxır. Maya dəyəri götürüldüyü partiyaların alış qiyməti ilə hesablanır.
Kodda: `plan_fifo()` partiyaları köhnədən yeniyə gəzir və hər birindən lazım olan qədər götürür. Nəticə "hansı partiyadan neçə ədəd" siyahısıdır. `plan_cost()` bu siyahıdan maya dəyərini hesablayır.

**R3. Qaytarma.** Hissə silinəndə və ya sifariş ləğv olunanda hissələr **götürüldükləri partiyalara** qayıdır. Ən yeni partiya birinci doldurulur ki, FIFO sırası pozulmasın.
Kodda: `plan_return()`. Hər götürmə ledger-də (StockMovement) yazılıb, ona görə hansı partiyadan nə qədər götürüldüyünü bilirik.

**R6. Tədarükçü borcu.** Borc = qaimə məbləği − ödənilən. Ödəniş 0-dan böyük olmalıdır və borcdan çox ola bilməz.
Kodda: `supplier_debt()`, `check_debt_payment()`, `check_initial_payment()`.

**R7. Alışın ləğvi.** Alış yalnız onun mallarından heç biri istifadə olunmayıbsa ləğv edilir (partiyada qalan = gələn).
Kodda: `check_can_cancel_purchase()`.

## 3. Sənin ssenariləriniz (Given–When–Then)

**S1. Stok çatmır.** Anbarda 5 filtr var → sifarişə 6 yazılır → `R1` xətası, anbar dəyişmir.

**S2. FIFO maya dəyəri.** Əvvəl 2 × 10 AZN, sonra 3 × 12 AZN partiya gəlib → sifarişə 3 ədəd yazılır → 1-ci partiyadan 2, 2-cidən 1 çıxır. Maya: 2×10 + 1×12 = **32 AZN**.

**S3. Eyni partiyalara qaytarma.** S2-dəki sətir silinir → hər iki partiya əvvəlki qalığına qayıdır (2 və 3).

**S8. Nisyə alış.** Qaimə 100 AZN, 30 AZN ödənilir → borc 70 AZN. 70.01 AZN rədd olunur, 70 AZN qəbul olunur.

**S10. İstifadə olunmuş alış.** Qaimədən 1 ədəd sifarişə yazılıb → ləğv etmək istənir → **409**, `R7`.

## 4. Testlərin

Unit testlər (`test_warehouse_rules.py`), bazasız işləyir:
- `test_s1_more_than_stock_is_refused`, `test_r1_exactly_all_stock_is_allowed`, `test_r1_quantity_must_be_positive`
- `test_s2_oldest_batch_is_used_first_and_cost_is_fifo`, `test_r2_empty_batches_are_skipped`
- `test_r3_return_goes_to_newest_batch_first`, `test_r3_cannot_return_more_than_taken`
- `test_s8_credit_purchase_creates_debt`, `test_r6_payment_above_remaining_debt_is_refused`
- `test_s10_used_purchase_cannot_be_cancelled`, `test_r7_cancelled_purchase_cannot_be_cancelled_again`

API testləri (`test_api.py`): `test_us2_purchase_adds_batch_stock_and_debt`, `test_us6_part_uses_fifo_cost`, `test_s1_api_refuses_more_than_stock`, `test_s3_removed_part_returns_to_same_batches`, `test_s10_used_purchase_cannot_be_cancelled`, `test_write_off_uses_fifo`.

Öz kompüterində işlətmək üçün: `cd backend && pytest tests/unit/test_warehouse_rules.py -v`

## 5. Demoda sənin hissən

- Addım 2: **Anbar → Yağ filtri → Partiyalar**. 10 və 12 manatlıq iki partiya var, "növbəti" nişanı köhnə partiyanın üstündədir.
- Addım 3–5: 9 ədəd yazılır → R1 xətası; 2 ədəd → FIFO maya dəyəri; "Qaytar" → eyni partiyaya qayıdır.
- Addım 8–9: yeni qaimə → borc (R6); istifadə olunmuş qaiməni ləğv → R7.

## 6. Gözlənilən suallar və cavablar

**Niyə FIFO? Orta qiymət olmazdı?**
Eyni hissə müxtəlif vaxtlarda müxtəlif qiymətə alınır. FIFO-da hər satışın maya dəyəri konkret partiyanın real qiymətinə bağlıdır, mənfəət dəqiq çıxır. Real anbarda da köhnə mal birinci gedir. Orta qiymətdə qaytarma eyni partiyaya düşə bilməzdi (ADR-003).

**Partiya nədir?**
Bir alışın bir sətri, yəni eyni qiymətə gələn eyni mal. Hər partiyada "gəlib" və "qalıb" sayı var.

**Ledger nə üçündür?**
Anbarda hər hərəkət (alış, sifarişə çıxış, qaytarma, silinmə) ayrıca sətir kimi yazılır. Bununla hər zaman "bu hissə hansı partiyadan götürülüb" sualına cavab vermək olur, qaytarma da buna əsaslanır.

**Qaytarmada niyə ən yeni partiya birinci dolur?**
Ən köhnə partiya növbəti satış üçün sırada qalmalıdır. Əks halda FIFO sırası pozular.

**Qaydalar niyə `rules.py`-dadır?**
Saf funksiyalardır, bazaya toxunmurlar. Ona görə bazasız, millisaniyələrlə test olunurlar. `services.py` bazanı, tranzaksiyanı və kilidi idarə edir, qərarı isə `rules.py` verir.

**Alışı niyə ləğv etmək olmur?**
Mal artıq sifarişə gedibsə, həmin sifarişin maya dəyəri bu partiyaya bağlıdır. Alışı silsək, sifarişlər "havada" qalardı (R7).

**Stok mənfi ola bilərmi?**
Xeyr. `plan_fifo` buna icazə vermir, bazada isə əlavə CHECK məhdudiyyəti var: `remaining_quantity >= 0`.
