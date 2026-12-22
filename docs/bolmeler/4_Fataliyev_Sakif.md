# Fətəliyev Sakif — Müştəri ödənişləri və borc

Servo Lite · müdafiəyə hazırlıq vərəqi

**Sənin hissən:** müştəri ödənişləri modulu (`payments`). Tamamlanmış sifarişə ödəniş qəbul etmək, borcu hesablamaq, ödəniş vəziyyəti, borclular səhifəsi, paneldə müştəri borcu.

Çıxışı Alı edir, amma müəllim bu hissə barədə sualı **sənə** verə bilər.

## 1. Sənin faylların

| Fayl | Nə edir |
|---|---|
| `backend/payments/models.py` | `CustomerPayment` cədvəli: sifariş, məbləğ, üsul (nağd / kart / köçürmə), qeyd, kim qəbul edib, tarix. Bazada `amount > 0` CHECK |
| `backend/payments/rules.py` | **Saf qaydalar:** `order_debt()`, `payment_status()`, `check_payment()` |
| `backend/payments/services.py` | `add_payment()` (kilid + tranzaksiya), `order_balance()`, `debtor_orders()`, `total_customer_debt()`, `collected_since()` |
| `backend/payments/views.py` | API: `GET/POST /api/payments/orders/<id>/`, `GET /api/payments/debts/` (yalnız rəhbər) |
| `backend/tests/unit/test_payment_rules.py` | Qaydaların unit testləri |
| `backend/tests/integration/test_payments_reports.py` | API testləri (S12–S14) |
| `frontend/src/pages/DebtsPage.tsx` | "Müştəri borcları" səhifəsi |
| `frontend/src/pages/OrderDetailPage.tsx` → `PaymentsPanel` | Sifarişdəki "Ödənişlər" bölməsi və forma |
| `docs/adr/ADR-005-odenis-hesabat.md` | Ödəniş modulunun qərarı (Turalla birgə) |

## 2. Sənin qaydan: R9

**R9. Müştəri ödənişi.**
- Ödəniş yalnız **tamamlanmış** sifarişə qəbul olunur.
- Məbləğ 0-dan böyük olmalıdır.
- Məbləğ qalan borcdan çox ola bilməz.
- Borc = sifarişin yekunu (endirimdən sonra) − ödənilənlərin cəmi.
- Vəziyyət: **ödənilməyib** (heç nə ödənməyib), **qismən ödənilib**, **ödənilib** (borc 0).
- Ödənişi olan sifarişi yenidən açmaq olmaz.

**Kodda necə işləyir:**
1. `add_payment()` `@transaction.atomic` içindədir.
2. Sifariş sətrini `select_for_update()` ilə kilidləyir.
3. Kilid altında borcu yenidən hesablayır.
4. `check_payment(status, amount, debt)` çağırır. Qayda pozulursa, `RuleError("R9", ...)` atılır və API `{rule: "R9", detail: "..."}` qaytarır.
5. Hər şey qaydasındadırsa, ödəniş yazılır.

Yenidən açma qadağası `orders/rules.py` → `check_can_reopen(status, is_admin, paid)` içindədir: `paid > 0` olarsa, 409 R9.

## 3. Sənin ssenariləriniz (Given–When–Then)

**S12. Hissə-hissə ödəniş.** Yekun 100 AZN → 60 AZN ödənilir → borc 40, vəziyyət "qismən ödənilib". Sonra 50 AZN istənir → `R9` rədd. 40 AZN → qəbul, vəziyyət "ödənilib".

**S13. Açıq sifarişə ödəniş.** Sifariş açıqdır → ödəniş istənir → **409**, `R9`.

**S14. Ödənişli sifariş açılmır.** Tamamlanmış sifarişə 10 AZN ödənilib → rəhbər "Yenidən aç" basır → **409**, `R9`.

**S15. İki kassir eyni anda.** Borc 100 AZN → iki sorğu eyni anda 100 AZN yazır → yalnız biri qəbul olunur, digəri `R9` alır. Səbəb sifariş sətrinin kilididir.

## 4. Testlərin

Unit: `test_debt_is_total_minus_paid`, `test_debt_never_goes_below_zero`, `test_order_counts_as_paid_only_without_debt`, `test_payment_up_to_debt_is_accepted`, `test_s12_payment_above_debt_is_refused`, `test_payment_must_be_positive`, `test_s13_only_completed_order_takes_payment`, `test_s14_paid_order_cannot_be_reopened`, `test_unpaid_order_can_still_be_reopened`.

API: `test_s12_partial_payment_leaves_debt`, `test_order_json_shows_payment_status`, `test_s13_open_order_refuses_payment`, `test_s14_paid_order_cannot_be_reopened`, `test_us12_debts_list_and_dashboard`, `test_r8_mechanic_cannot_see_payments_or_reports`.

Paralel: `test_s15_two_parallel_payments_never_overpay`.

Yoxlama: kilidi (`select_for_update`) koddan çıxaranda S15 testi yıxılır, geri qaytaranda keçir.

İşlətmək üçün: `cd backend && pytest tests/unit/test_payment_rules.py -v`

## 5. Demoda sənin hissən

- Addım 1: paneldə "Bu ay yığılan ödəniş" və "Müştərilərin borcu".
- Addım 10: Murad Həsənovun "Qismən ödənilib" sifarişi (borc 63 ₼) → 70 yazılır → R9 xətası.
- Addım 11: "Tam borc" → qəbul → vəziyyət "Ödənilib". "Yenidən aç" → R9.
- Addım 12: "Müştəri borcları" səhifəsi.

## 6. Gözlənilən suallar və cavablar

**Niyə ödəniş yalnız tamamlanmış sifarişə?**
Açıq sifarişin cəmi hələ dəyişə bilər. Yekun bəlli olmadan borcu düzgün hesablamaq olmur.

**Borc necə hesablanır?**
Sifarişin yekunundan (endirimdən sonra) bütün ödənişlərin cəmi çıxılır. Borc heç vaxt 0-dan aşağı düşmür.

**Ödənişli sifariş niyə yenidən açılmır?**
Açıb hissə silsək, yekun azalar və müştəri borcundan çox ödəmiş olar. Ona görə 409 R9 verilir.

**İki kassir eyni anda pul alsa?**
Sifariş sətri `SELECT FOR UPDATE` ilə kilidlənir. İkinci sorğu gözləyir, sonra yeni borcu görür. Artıq ödəniş olmur (S15). Bazada əlavə olaraq `amount > 0` CHECK var.

**Usta ödənişləri görürmü?**
Xeyr. Ödəniş və borc API-ləri yalnız rəhbərə açıqdır. Usta 403 alır, menyuda da bu bölmə yoxdur (R8, R10).

**Ödənişi silmək və ya geri qaytarmaq olarmı?**
İndi yox. Bu, növbəti iş kimi yazılıb: geri qaytarma silmə yox, ayrıca əməliyyat olacaq ki, tarixçə itməsin.

**Niyə ayrıca modul, `orders`-in içində deyil?**
Ödəniş öz qaydaları olan ayrı biznes sahəsidir. `payments` sifarişdən yalnız yekunu oxuyur və sətri kilidləyir, sifarişin kodunu dəyişmir (ADR-005).
