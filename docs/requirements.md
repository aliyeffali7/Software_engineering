# Tələblər: biznes qaydaları, user story-lər, ssenarilər

**Layihə:** Servo Lite — avtoservis idarəetmə sistemi
**Çətin hissə:** anbar və sifariş: FIFO maya dəyəri, stok limiti, eyni anda gələn sorğular, sifarişin kilidlənməsi, tədarükçü və müştəri borcu, düzgün hesabatlar.

> Qaydalardakı rəqəmlər və davranışlar komandanın qəbul etdiyi fərziyyələrdir. Hər qaydanın kodda yeri və testi aşağıdakı cədvəldə göstərilib.

---

## 1. Sistem nə edir

Kiçik avtoservisin gündəlik işi:

- **Müştərilər** və onların avtomobilləri qeydə alınır.
- **Anbar:** ehtiyat hissələri tədarükçüdən **alış (qaimə)** ilə gəlir. Hər alış sətri ayrıca **partiya** olur: neçə ədəd gəlib, hansı qiymətə alınıb.
- **Sifariş:** müştərinin maşını üçün iş sifarişi açılır, ustaya təyin olunur. Sifarişə **xidmətlər** (əmək) və **hissələr** (anbardan) yazılır.
- Hissə sifarişə yazılanda anbardan çıxır, **maya dəyəri FIFO ilə** hesablanır, yəni ən köhnə partiya birinci gedir.
- Sifariş tamamlananda **mənfəət** = müştərinin ödədiyi − hissələrin FIFO maya dəyəri.
- **Müştəri ödənişləri:** tamamlanmış sifariş bir dəfəyə və ya hissə-hissə ödənilir (nağd, kart, köçürmə). Ödənilməyən hissə müştəri borcudur.
- **Hesabatlar:** aylıq gəlir, mənfəət və yığılan ödəniş, ən çox satılan hissələr, ustaların tamamladığı sifarişlər.

**Rollar:**

| Rol | Nə edə bilər |
|---|---|
| Rəhbər (ADMIN) | Hər şey: müştəri, anbar, alış, tədarükçü, usta, bütün sifarişlər, mənfəət, ödənişlər, borclar, hesabatlar |
| Usta (MECHANIC) | Yalnız ona təyin olunan sifarişləri görür, onlara xidmət və hissə yaza bilər. Alış qiymətini, mənfəəti, ödənişləri və hesabatları görmür |

---

## 2. Biznes qaydaları (R1–R10)

| № | Qayda |
|---|---|
| **R1** | **Stok limiti.** Sifarişə anbarda olandan çox hissə yazmaq olmaz. Say müsbət tam ədəd olmalıdır. Stok heç vaxt mənfi olmur. |
| **R2** | **FIFO.** Hissə anbardan ən köhnə partiyadan çıxır. Sifariş sətrinin maya dəyəri = götürüldüyü partiyaların alış qiyməti × götürülən say (cəm). |
| **R3** | **Qaytarma.** Hissə sifarişdən silinəndə və ya sifariş ləğv olunanda hissələr **götürüldükləri eyni partiyalara** qayıdır. Ən yeni partiya birinci doldurulur ki, FIFO sırası pozulmasın. Götürüləndən çox qaytarmaq olmaz. |
| **R4** | **Kilid.** Yalnız **açıq** sifariş dəyişə bilər. Tamamlanmış və ləğv edilmiş sifarişə xidmət/hissə əlavə etmək, silmək, endirim dəyişmək olmaz. Tamamlanmış sifarişi **yalnız rəhbər** yenidən aça bilər. Yalnız açıq sifariş ləğv edilə bilər. |
| **R5** | **Tamamlama və endirim.** Boş sifariş (nə xidmət, nə hissə) tamamlana bilməz. Endirim 0-dan kiçik və sifarişin cəmindən böyük ola bilməz. |
| **R6** | **Tədarükçü borcu.** Alışın ödənilməmiş hissəsi tədarükçüyə borcdur (borc = qaimə məbləği − ödənilən). Ödəniş müsbət olmalıdır və qalan borcdan çox ola bilməz. |
| **R7** | **Alışın ləğvi.** Alış yalnız onun məhsullarından **heç biri istifadə olunmayıbsa** ləğv edilə bilər (partiyada qalan = gələn). Ləğv edilmiş alış yenidən ləğv olunmur. |
| **R8** | **Usta görünüşü.** Usta yalnız ona təyin olunan sifarişləri görür. Başqasının sifarişi üçün 404 alır. API ustaya alış qiyməti, maya dəyəri və mənfəət sahələrini **heç vaxt** göndərmir. |
| **R9** | **Müştəri ödənişi.** Ödəniş yalnız **tamamlanmış** sifarişə qəbul olunur, 0-dan böyük olmalıdır və sifarişin qalan borcundan (yekun − ödənilən) çox ola bilməz. Borcu qalan sifariş "ödənilib" sayılmır (vəziyyət: ödənilməyib / qismən / ödənilib). Ödənişi olan sifarişi yenidən açmaq olmaz, yoxsa yekun ödənilən məbləğdən aşağı düşə bilər. |
| **R10** | **Hesabat.** Hesabata yalnız **tamamlanmış** sifarişlər düşür (açıq və ləğv edilmiş yox). Ay sifarişin tamamlanma tarixinə görə (Bakı vaxtı) sayılır. Gəlir = endirimdən sonrakı yekun, mənfəət = gəlir − FIFO maya dəyəri (R2). Hesabat dövrü 1 ilə 24 ay arasındadır. Ödənişlər, hesabatlar və borclar yalnız rəhbərə görünür. |

---

## 3. User story-lər və qəbul meyarları

**US-1. Məhsul əlavə etmək.** Rəhbər olaraq kataloqa ehtiyat hissəsi əlavə etmək istəyirəm ki, sifarişlərdə istifadə olunsun.
- Ad, kod və satış qiyməti məcburidir.
- Eyni kod ikinci dəfə əlavə olunarsa → **409**.
- Yeni məhsulun stoku 0-dır; stok yalnız alışla artır.
- Ad, kod, satış qiyməti və azalma həddi sonradan düzəldilə bilər; bu, stoka toxunmur.

**US-2. Alış (qaimə) yazmaq.** Rəhbər olaraq tədarükçüdən gələn malı qeyd etmək istəyirəm.
- Qaimədə ən azı bir sətir olur. Hər sətir yeni **partiya** yaradır və stoku artırır.
- İndi ödənilən məbləğ 0 ilə qaimə məbləği arasındadır; qalanı borcdur (R6).

**US-3. Tədarükçüyə borcu ödəmək.** Rəhbər olaraq borcun bir hissəsini və ya hamısını ödəmək istəyirəm.
- Qalan borcdan çox ödəniş rədd olunur (R6).
- Tədarükçü siyahısında hər tədarükçünün cəmi borcu görünür.

**US-4. Müştəri qeydiyyatı.** Rəhbər olaraq müştərini və maşınını qeydə almaq istəyirəm.
- Ad və telefon məcburidir, telefon unikaldır (təkrar → **409**).
- Ad, telefon və ya dövlət nömrəsi ilə axtarış olur.
- Müştəri məlumatı sonradan düzəldilə bilər.

**US-5. Sifariş açmaq.** Rəhbər olaraq müştərinin maşını üçün sifariş açıb ustaya təyin etmək istəyirəm.
- Maşın məlumatı müştəridən sifarişə köçürülür (sonra müştəri dəyişsə, köhnə sifariş öz maşınını saxlayır).
- Sifariş açıq olduqca usta və şikayət dəyişdirilə bilər (R4).
- Sifariş siyahısı səhifə-səhifə göstərilir (50 sifariş), köhnə sifarişlər də açılır.

**US-6. Sifarişə xidmət və hissə yazmaq.** Usta/rəhbər olaraq işə xidmət və hissə əlavə etmək istəyirəm.
- Hissə anbardan FIFO ilə çıxır, sətrin maya dəyəri saxlanılır (R1, R2).
- Bağlı sifarişə yazmaq olmaz (R4).

**US-7. Hissəni qaytarmaq və sifarişi ləğv etmək.** Səhv yazılan hissəni silmək və ya sifarişi ləğv etmək istəyirəm.
- Hissələr eyni partiyalara qayıdır (R3).

**US-8. Sifarişi tamamlamaq və yenidən açmaq.** Rəhbər olaraq işi bağlamaq istəyirəm ki, mənfəət hesabatda görünsün.
- Tamamlanan sifariş kilidlənir (R4), boş sifariş tamamlanmır (R5).
- Yalnız rəhbər yenidən aça bilər; açanda stok dəyişmir (hissələr hələ də maşındadır).

**US-9. Usta öz işlərini görür.** Usta olaraq yalnız mənə təyin olunan sifarişləri görmək istəyirəm.
- Alış qiymətləri və mənfəət görünmür (R8).

**US-10. Panel (dashboard).** Rəhbər olaraq bu ayın gəlirini, mənfəətini, yığılan ödənişi, anbarın dəyərini, müştəri və tədarükçü borcunu və azalan məhsulları bir yerdə görmək istəyirəm.

**US-11. Müştəridən ödəniş almaq.** Rəhbər olaraq tamamlanmış sifarişin pulunu bir dəfəyə və ya hissə-hissə qəbul etmək istəyirəm.
- Ödəniş üsulu seçilir: nağd, kart, köçürmə.
- Sifarişdə yekun, ödənilən, borc və vəziyyət görünür (R9).
- Borcdan çox ödəniş və açıq sifarişə ödəniş rədd olunur (R9).

**US-12. Müştəri borcları.** Rəhbər olaraq kimin nə qədər borclu olduğunu görmək istəyirəm.
- Siyahıda tam ödənilməmiş bütün tamamlanmış sifarişlər, ən köhnəsi birinci.
- Ümumi borc və borclu sifariş sayı göstərilir.

**US-13. Aylıq hesabat.** Rəhbər olaraq son 3, 6 və ya 12 ayın gəlirini, mənfəətini, yığılan ödənişini və sifariş sayını qrafikdə və cədvəldə görmək istəyirəm (R10).

**US-14. Ən çox satılan hissələr.** Rəhbər olaraq hansı hissələrin daha çox satıldığını görmək istəyirəm ki, alışı planlaşdırım.
- Say, satış məbləği və mənfəət göstərilir.

**US-15. Ustaların işi.** Rəhbər olaraq dövr ərzində hər ustanın neçə sifariş tamamladığını və nə qədər işçilik gəliri gətirdiyini görmək istəyirəm.

---

## 4. Given–When–Then ssenariləri (S1–S17)

**S1. Stok çatmır (R1)**
- *Given:* "Yağ filtri"ndən anbarda 5 ədəd var.
- *When:* sifarişə 6 ədəd yazılmaq istənir.
- *Then:* sistem rədd edir (`rule: R1`, "mövcud: 5"), anbar dəyişmir, sifarişə sətir yazılmır.

**S2. FIFO maya dəyəri (R2)**
- *Given:* əvvəlcə 2 ədəd × 10 AZN, sonra 3 ədəd × 12 AZN partiya gəlib.
- *When:* sifarişə 3 ədəd yazılır.
- *Then:* 1-ci partiyadan 2, 2-ci partiyadan 1 ədəd çıxır; maya dəyəri 2×10 + 1×12 = **32 AZN**.

**S3. Hissə eyni partiyalara qayıdır (R3)**
- *Given:* S2-dəki sətir (2 ədəd 1-ci partiyadan, 1 ədəd 2-ci partiyadan).
- *When:* hissə sifarişdən silinir.
- *Then:* hər iki partiya əvvəlki qalığına qayıdır (2 və 3), stok 5 olur, ledger-də ORDER_RETURN sətirləri yazılır.

**S4. Tamamlanmış sifariş kilidlidir (R4)**
- *Given:* sifariş tamamlanıb.
- *When:* ona hissə yazılmaq istənir.
- *Then:* sistem **409** ilə rədd edir (`rule: R4`), anbar dəyişmir.

**S5. Usta yenidən aça bilməz (R4)**
- *Given:* ustanın öz sifarişi tamamlanıb.
- *When:* usta onu yenidən açmaq istəyir.
- *Then:* **403** (`rule: R4`).

**S6. Endirim cəmdən çox ola bilməz (R5)**
- *Given:* sifarişin cəmi 15 AZN-dir.
- *When:* 16 AZN endirim yazılır.
- *Then:* rədd edilir (`rule: R5`).

**S7. Boş sifariş tamamlanmır (R5)**
- *Given:* sifarişdə nə xidmət, nə hissə var.
- *When:* rəhbər "Tamamla" basır.
- *Then:* rədd edilir (`rule: R5`).

**S8. Nisyə alış borc yaradır (R6)**
- *Given:* qaimə 100 AZN, indi 30 AZN ödənilir.
- *When:* alış yazılır.
- *Then:* borc 70 AZN-dir; 70.01 AZN ödəniş rədd olunur, 70 AZN qəbul olunur.

**S9. İki sorğu son hissəni eyni anda istəyir (R1 + R2, paralellik)**
- *Given:* anbarda son 1 ədəd var.
- *When:* iki fərqli sifariş eyni anda onu götürmək istəyir.
- *Then:* yalnız biri uğur qazanır, digəri `R1` alır; stok 0-dır, mənfi olmur.
- *Necə:* `SELECT … FOR UPDATE` ilə məhsul sətri kilidlənir; bazada əlavə olaraq `remaining_quantity >= 0` və `remaining ≤ quantity` CHECK məhdudiyyətləri var (ikinci müdafiə xətti).

**S10. İstifadə olunmuş alış ləğv edilmir (R7)**
- *Given:* qaimədən 1 ədəd artıq sifarişə yazılıb.
- *When:* rəhbər qaiməni ləğv etmək istəyir.
- *Then:* **409** (`rule: R7`).

**S11. Usta başqasının sifarişini və xərcləri görmür (R8)**
- *Given:* Rəşada bir sifariş, Aynura başqa sifariş təyin olunub.
- *When:* Rəşad sifarişlər siyahısını və Aynurun sifarişini açır.
- *Then:* siyahıda yalnız öz sifarişi var; Aynurun sifarişi üçün **404**; öz sifarişində `cost_total`, `cost`, `profit` sahələri yoxdur.

**S12. Hissə-hissə ödəniş və borc (R9)**
- *Given:* tamamlanmış sifarişin yekunu 100 AZN-dir.
- *When:* müştəri 60 AZN ödəyir, sonra 50 AZN ödəmək istəyir.
- *Then:* borc 40 AZN, vəziyyət "qismən ödənilib"; 50 AZN rədd olunur (`rule: R9`); 40 AZN qəbul olunur və vəziyyət "ödənilib" olur.

**S13. Açıq sifarişə ödəniş olmaz (R9)**
- *Given:* sifariş hələ açıqdır.
- *When:* ona ödəniş yazılmaq istənir.
- *Then:* **409** (`rule: R9`).

**S14. Ödənişi olan sifariş yenidən açılmır (R9)**
- *Given:* tamamlanmış sifarişə 10 AZN ödənilib.
- *When:* rəhbər onu yenidən açmaq istəyir.
- *Then:* **409** (`rule: R9`).

**S15. İki kassir son borcu eyni anda alır (R9, paralellik)**
- *Given:* sifarişin borcu 100 AZN-dir.
- *When:* iki sorğu eyni anda 100 AZN ödəniş yazmaq istəyir.
- *Then:* yalnız biri qəbul olunur, digəri `R9` alır; sifarişdə bir ödəniş var.
- *Necə:* sifariş sətri `SELECT … FOR UPDATE` ilə kilidlənir; bazada `amount > 0` CHECK məhdudiyyəti var.

**S16. Hesabata yalnız tamamlanmış sifariş düşür (R10)**
- *Given:* bu ay bir sifariş tamamlanıb (100 AZN xidmət + 3 filtr, FIFO maya 32 AZN), biri açıqdır (500 AZN), biri ləğv edilib (700 AZN).
- *When:* aylıq hesabat açılır.
- *Then:* bu ay 1 sifariş, gəlir 154 AZN, mənfəət 122 AZN; açıq və ləğv edilmiş sifarişlər sayılmır.

**S17. Hesabat dövrü məhduddur (R10)**
- *Given:* rəhbər hesabat açır.
- *When:* 30 aylıq dövr istənir.
- *Then:* rədd edilir (`rule: R10`).

---

## 5. Qayda → kod → test xəritəsi

| Qayda | Kodda harada | Ssenari | Testlər | Növ |
|---|---|---|---|---|
| R1 | `warehouse/rules.py#plan_fifo`, `warehouse/services.py#take_stock` | S1 | `tests/unit/test_warehouse_rules.py::test_s1_*`, `tests/integration/test_api.py::test_s1_*` | unit + inteqrasiya |
| R2 | `warehouse/rules.py#plan_fifo`, `plan_cost` | S2 | `test_s2_*`, `test_r2_*`, `test_api.py::test_us6_part_uses_fifo_cost` | unit + inteqrasiya |
| R3 | `warehouse/rules.py#plan_return`, `services.py#return_stock` | S3 | `test_r3_*`, `test_api.py::test_s3_*`, `test_us7_*` | unit + inteqrasiya |
| R4 | `orders/rules.py#check_editable`, `check_can_reopen`, `check_can_cancel` | S4, S5 | `test_order_rules.py::test_s4_*`, `test_s5_*`, `test_api.py::test_s4_*`, `test_s5_*` | unit + inteqrasiya |
| R5 | `orders/rules.py#check_discount`, `check_can_complete` | S6, S7 | `test_s6_*`, `test_s7_*` (hər iki faylda) | unit + inteqrasiya |
| R6 | `warehouse/rules.py#check_initial_payment`, `check_debt_payment`, `supplier_debt` | S8 | `test_s8_*`, `test_r6_*`, `test_api.py::test_us3_*` | unit + inteqrasiya |
| R7 | `warehouse/rules.py#check_can_cancel_purchase`, `services.py#cancel_purchase` | S10 | `test_s10_*`, `test_r7_*` | unit + inteqrasiya |
| R8 | `orders/rules.py#can_view_order`, `hide_costs`, `orders/views.py#visible_orders` | S11 | `test_r8_*`, `test_api.py::test_s11_*` | unit + inteqrasiya |
| R1+R2 paralellik | `warehouse/services.py#_lock_product` (`select_for_update`) + DB CHECK | S9 | `tests/integration/test_concurrency.py` (2 və 6 paralel sorğu) | inteqrasiya (real PostgreSQL) |
| R9 | `payments/rules.py#check_payment`, `payment_status`, `order_debt`, `orders/rules.py#check_can_reopen` | S12, S13, S14 | `tests/unit/test_payment_rules.py`, `tests/integration/test_payments_reports.py::test_s12_*`, `test_s13_*`, `test_s14_*` | unit + inteqrasiya |
| R9 paralellik | `payments/services.py#add_payment` (`select_for_update`) + DB CHECK | S15 | `test_concurrency.py::test_s15_*` | inteqrasiya (real PostgreSQL) |
| R10 | `reports/rules.py#check_months`, `monthly`, `top_products`, `mechanics`, `reports/services.py#completed_rows` | S16, S17 | `tests/unit/test_report_rules.py`, `test_payments_reports.py::test_s16_*`, `test_s17_*` | unit + inteqrasiya |

**Niyə qaydalar saf funksiyadır?** `rules.py` fayllarındakı funksiyalar bazaya toxunmur: dəyər alır, dəyər qaytarır və ya `RuleError` atır. Ona görə bütün qaydalar `pytest tests/unit` ilə millisaniyələrdə, bazasız yoxlanır. `services.py` bazadan oxuyur, qaydanı çağırır və nəticəni bir tranzaksiyada yazır.
