# Müdafiə bələdçisi

## 1. Demo ssenarisi (≈ 9 dəqiqə)

Hazırlıq: `docker compose down -v && docker compose up --build` (təmiz demo məlumatlar). Brauzerdə http://localhost:5173.

Demo bazada son 6 ayın uydurma tarixçəsi var: 70-dən çox müştəri, 4 təchizatçı, 23 məhsul, 45-ə yaxın qaimə, 300-ə yaxın sifariş (tamamlanmış, açıq, ləğv olunmuş, endirimli, yenidən açılmış), qaytarmalar, silinmiş mallar, ödənməmiş tədarükçü borcları, müştəri ödənişləri (tam, qismən, ödənilməmiş) və az qalan mallar. Bütün adlar, telefonlar və nömrələr uydurmadır. Tarixçə sistemin öz funksiyaları ilə yaradılır (`backend/core/demo_history.py`), ona görə FIFO, partiyalar və borclar real işləmə ilə eynidir.

| # | Addım | Nə göstəririk | Qayda |
|---|---|---|---|
| 1 | `admin@servo.az` ilə giriş → **Panel** | Bu ayın gəliri, FIFO mənfəəti, yığılan ödəniş, müştəri borcu, anbarın dəyəri, tədarükçü borcu | US-10, US-13 |
| 2 | **Anbar** → "Yağ filtri" → **Partiyalar** | İki partiya: 5 × 10 AZN və 5 × 12 AZN. "növbəti" nişanı ən köhnə partiyadadır | R2 |
| 3 | **Sifarişlər** → siyahıda ən yuxarıdakı **Murad Həsənov** (açıq) → "Əyləc bəndi" × **9** | Qırmızı xəta: `R1: … mövcud: 4` | R1, S1 |
| 4 | Eyni hissədən × 2 | Sətir yazılır, "Maya (FIFO)" sütunu, mənfəət yenilənir | R2, S2 |
| 5 | Sətirdə **Qaytar** | Anbarda partiya əvvəlki qalığına qayıdır | R3, S3 |
| 6 | Endirimə cəmdən böyük rəqəm | `R5: Endirim … çox ola bilməz` | R5, S6 |
| 7 | **Tamamla** → hissə əlavə etməyə çalış | Formalar yoxdur, "kilidlidir (R4)" mesajı | R4, S4 |
| 8 | **Alışlar** → yeni qaimə 100 AZN, 30 AZN ödə | Borc 70 AZN; sonra 80 AZN ödəmə cəhdi rədd olunur | R6, S8 |
| 9 | İstifadə olunmuş qaiməni **Ləğv** | `R7: … istifadə olunub` | R7, S10 |
| 10 | Murad Həsənovun "Qismən ödənilib" sifarişi (borc 63 AZN) → 70 AZN ödəniş | `R9: Ödəniş … borcundan çox ola bilməz` | R9, S12 |
| 11 | **Tam borc** → qəbul et → **Yenidən aç** | Vəziyyət "Ödənilib"; yenidən açma rədd olunur (409 R9) | R9, S14 |
| 12 | **Müştəri borcları** | Borclu sifarişlər, ümumi borc | US-13 |
| 13 | **Hesabatlar** → 12 ay | Aylıq gəlir, FIFO mənfəəti, yığılan; top hissələr, ustalar | R10, US-14, US-15, S16 |
| 14 | Sol altda çıxış düyməsi → `rashad@servo.az` ilə giriş | Yalnız öz sifarişləri, maya dəyəri, mənfəət, ödəniş və hesabat yoxdur | R8, S11 |
| 15 | Terminalda `pytest tests/integration/test_concurrency.py -v` | Son hissəni 2 (və 6) paralel sorğu istəyir, yalnız 1 (3) uğur; iki paralel ödəniş borcu aşmır | S9, S15 |
| 16 | http://localhost:8000/docs | Avtomatik API sənədi | — |
| 17 | GitHub → Actions | Yaşıl CI: lint, testlər, örtük, Semgrep, Trivy | — |

## 2. Gözlənilən suallar və qısa cavablar

**Niyə FIFO?** Eyni hissə fərqli qiymətə alınır. Tək "alış qiyməti" saxlasaq, mənfəət yalan olur. FIFO real həyatda da köhnə malın əvvəl getməsidir (ADR-003).

**S9-u necə həll etdiniz?** `take_stock()` məhsul sətrini `SELECT … FOR UPDATE` ilə kilidləyir. İkinci tranzaksiya gözləyir, sonra stok 0 görür və R1 alır. Üstəlik bazada CHECK məhdudiyyəti var: qalıq mənfi ola bilməz. Kilidi söndürüb testi işlətdik: test düşdü. Deməli test həqiqətən kilidi yoxlayır (ADR-004).

**Niyə SQLite yox, PostgreSQL?** SQLite sətir kilidi vermir, bütün faylı kilidləyir. S9-u real şəkildə test etmək olmur (ADR-002).

**Niyə mikroservis yox?** "Anbardan çıxar + sifarişə yaz" bir tranzaksiya olmalıdır. Mikroservisdə bu, paylanmış tranzaksiya olardı (ADR-001).

**Qaydaları niyə `rules.py`-a çıxardınız?** Bazasız test olunsun deyə: 62 unit test bir saniyədən az işləyir. View yalnız sorğunu oxuyur, service tranzaksiyanı idarə edir, rule isə qərarı verir.

**Qaytarmada niyə ən yeni partiya birinci dolur?** Ən köhnə partiya növbəti çıxış üçün sırada qalmalıdır, yoxsa FIFO sırası pozular.

**Usta xərcləri necə görmür?** Serverdə: `hide_costs()` cavabdan `cost_total`, `cost`, `profit` sahələrini silir. Frontend-də gizlətmək kifayət deyil, çünki API-ni birbaşa çağırmaq olar. Test: `test_s11_*`.

**Başqa ustanın sifarişi üçün niyə 403 yox, 404?** 403 sifarişin mövcud olduğunu göstərir. 404 heç nə açıqlamır.

**Tamamlanmış sifarişi yenidən açanda stok niyə dəyişmir?** Hissələr fiziki olaraq maşındadır. Stok yalnız hissə sətrdən silinəndə və ya sifariş ləğv olunanda qayıdır.

**Alış ləğv edilə bilərmi?** Yalnız heç bir ədədi istifadə olunmayıbsa (R7). Yoxsa maya dəyəri olan sifarişlər "havada" qalardı.

**Müştəri ödənişi niyə yalnız tamamlanmış sifarişə?** Açıq sifarişin cəmi dəyişə bilər, borc bəlli deyil. Ödənişi olan sifariş yenidən açılmır, yoxsa müştəri borcdan çox ödəmiş ola bilər (R9, ADR-005).

**İki paralel ödəniş necə idarə olunur?** `add_payment` sifariş sətrini `SELECT … FOR UPDATE` ilə kilidləyir, borcu kilid altında yenidən hesablayır. Kilidi çıxaranda S15 testi düşdü (S15).

**Hesabatda mənfəət necə hesablanır?** Tamamlanmış sifarişin yekunu (endirimdən sonra) çıxılsın FIFO maya dəyəri. Sifariş tamamlandığı aya (Bakı vaxtı) düşür (R10).

**AI-dan necə istifadə etdiniz?** Hər PR-da qeyd olunub. AI-ın yazdığı kodu oxuduq, testlərlə yoxladıq, lazım olanda dəyişdik. Hər üzv öz sahəsini izah edə bilir.
