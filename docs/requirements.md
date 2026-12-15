# Tələblər: biznes qaydaları, user story-lər, ssenarilər

**Layihə:** Servo Lite — avtoservis idarəetmə sistemi
**Çətin hissə:** anbar və sifariş: FIFO maya dəyəri, stok limiti, eyni anda gələn sorğular, sifarişin kilidlənməsi, tədarükçü borcu.

> Qaydalardakı rəqəmlər və davranışlar komandanın qəbul etdiyi fərziyyələrdir. Hər qaydanın kodda yeri və testi aşağıdakı cədvəldə göstərilib.

---

## 1. Sistem nə edir

Kiçik avtoservisin gündəlik işi:

- **Müştərilər** və onların avtomobilləri qeydə alınır.
- **Anbar:** ehtiyat hissələri tədarükçüdən **alış (qaimə)** ilə gəlir. Hər alış sətri ayrıca **partiya** olur: neçə ədəd gəlib, hansı qiymətə alınıb.
- **Sifariş:** müştərinin maşını üçün iş sifarişi açılır, ustaya təyin olunur. Sifarişə **xidmətlər** (əmək) və **hissələr** (anbardan) yazılır.
- Hissə sifarişə yazılanda anbardan çıxır, **maya dəyəri FIFO ilə** hesablanır, yəni ən köhnə partiya birinci gedir.
- Sifariş tamamlananda **mənfəət** = müştərinin ödədiyi − hissələrin FIFO maya dəyəri.

**Rollar:**

| Rol | Nə edə bilər |
|---|---|
| Rəhbər (ADMIN) | Hər şey: müştəri, anbar, alış, tədarükçü, usta, bütün sifarişlər, mənfəət |
| Usta (MECHANIC) | Yalnız ona təyin olunan sifarişləri görür, onlara xidmət və hissə yaza bilər. Alış qiymətini və mənfəəti görmür |

---

## 2. Biznes qaydaları (R1–R8)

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

---

## 3. User story-lər və qəbul meyarları

**US-1. Məhsul əlavə etmək.** Rəhbər olaraq kataloqa ehtiyat hissəsi əlavə etmək istəyirəm ki, sifarişlərdə istifadə olunsun.
- Ad, kod və satış qiyməti məcburidir.
- Eyni kod ikinci dəfə əlavə olunarsa → **409**.
- Yeni məhsulun stoku 0-dır; stok yalnız alışla artır.

**US-2. Alış (qaimə) yazmaq.** Rəhbər olaraq tədarükçüdən gələn malı qeyd etmək istəyirəm.
- Qaimədə ən azı bir sətir olur. Hər sətir yeni **partiya** yaradır və stoku artırır.
- İndi ödənilən məbləğ 0 ilə qaimə məbləği arasındadır; qalanı borcdur (R6).

**US-3. Tədarükçüyə borcu ödəmək.** Rəhbər olaraq borcun bir hissəsini və ya hamısını ödəmək istəyirəm.
- Qalan borcdan çox ödəniş rədd olunur (R6).
- Tədarükçü siyahısında hər tədarükçünün cəmi borcu görünür.

**US-4. Müştəri qeydiyyatı.** Rəhbər olaraq müştərini və maşınını qeydə almaq istəyirəm.
- Ad və telefon məcburidir, telefon unikaldır (təkrar → **409**).
- Ad, telefon və ya dövlət nömrəsi ilə axtarış olur.

**US-5. Sifariş açmaq.** Rəhbər olaraq müştərinin maşını üçün sifariş açıb ustaya təyin etmək istəyirəm.
- Maşın məlumatı müştəridən sifarişə köçürülür (sonra müştəri dəyişsə, köhnə sifariş öz maşınını saxlayır).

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

**US-10. Panel (dashboard).** Rəhbər olaraq bu ayın gəlirini, mənfəətini, anbarın dəyərini, tədarükçü borcunu və azalan məhsulları bir yerdə görmək istəyirəm.

---

## 4. Given–When–Then ssenariləri (S1–S11)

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

**Niyə qaydalar saf funksiyadır?** `rules.py` fayllarındakı funksiyalar bazaya toxunmur: dəyər alır, dəyər qaytarır və ya `RuleError` atır. Ona görə bütün qaydalar `pytest tests/unit` ilə millisaniyələrdə, bazasız yoxlanır. `services.py` bazadan oxuyur, qaydanı çağırır və nəticəni bir tranzaksiyada yazır.
