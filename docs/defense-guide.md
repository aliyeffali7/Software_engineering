# Müdafiə bələdçisi

## 1. Demo ssenarisi (≈ 7 dəqiqə)

Hazırlıq: `docker compose down -v && docker compose up --build` (təmiz demo məlumatlar). Brauzerdə http://localhost:5173.

Demo bazada son 6 ayın uydurma tarixçəsi var: 70-dən çox müştəri, 4 təchizatçı, 23 məhsul, 45-ə yaxın qaimə, 300-ə yaxın sifariş (tamamlanmış, açıq, ləğv olunmuş, endirimli, yenidən açılmış), qaytarmalar, silinmiş mallar, ödənməmiş borclar və az qalan mallar. Bütün adlar, telefonlar və nömrələr uydurmadır. Tarixçə sistemin öz funksiyaları ilə yaradılır (`backend/core/demo_history.py`), ona görə FIFO, partiyalar və borclar real işləmə ilə eynidir.

| # | Addım | Nə göstəririk | Qayda |
|---|---|---|---|
| 1 | `admin@servo.az` ilə giriş → **Panel** | Bu ayın gəliri, FIFO mənfəəti, anbarın dəyəri, tədarükçü borcu | US-10 |
| 2 | **Anbar** → "Yağ filtri" → **Partiyalar** | İki partiya: 5 × 10 AZN və 5 × 12 AZN. "növbəti" nişanı ən köhnə partiyadadır | R2 |
| 3 | **Sifarişlər** → siyahıda ən yuxarıdakı **Murad Həsənov** (açıq) → "Əyləc bəndi" × **9** | Qırmızı xəta: `R1: … mövcud: 4` | R1, S1 |
| 4 | Eyni hissədən × 2 | Sətir yazılır, "Maya (FIFO)" sütunu, mənfəət yenilənir | R2, S2 |
| 5 | Sətirdə **Qaytar** | Anbarda partiya əvvəlki qalığına qayıdır | R3, S3 |
| 6 | Endirimə cəmdən böyük rəqəm | `R5: Endirim … çox ola bilməz` | R5, S6 |
| 7 | **Tamamla** → hissə əlavə etməyə çalış | Formalar yoxdur, "kilidlidir (R4)" mesajı | R4, S4 |
| 8 | **Alışlar** → yeni qaimə 100 AZN, 30 AZN ödə | Borc 70 AZN; sonra 80 AZN ödəmə cəhdi rədd olunur | R6, S8 |
| 9 | İstifadə olunmuş qaiməni **Ləğv** | `R7: … istifadə olunub` | R7, S10 |
| 10 | Çıxış → `rashad@servo.az` ilə giriş | Yalnız öz sifarişləri, maya dəyəri və mənfəət yoxdur | R8, S11 |
| 11 | Terminalda `pytest tests/integration/test_concurrency.py -v` | Son hissəni 2 (və 6) paralel sorğu istəyir, yalnız 1 (3) uğur | S9 |
| 12 | http://localhost:8000/docs | Avtomatik API sənədi | — |
| 13 | GitHub → Actions | Yaşıl CI: lint, testlər, örtük, Semgrep, Trivy | — |

## 2. Gözlənilən suallar və qısa cavablar

**Niyə FIFO?** Eyni hissə fərqli qiymətə alınır. Tək "alış qiyməti" saxlasaq, mənfəət yalan olur. FIFO real həyatda da köhnə malın əvvəl getməsidir (ADR-003).

**S9-u necə həll etdiniz?** `take_stock()` məhsul sətrini `SELECT … FOR UPDATE` ilə kilidləyir. İkinci tranzaksiya gözləyir, sonra stok 0 görür və R1 alır. Üstəlik bazada CHECK məhdudiyyəti var: qalıq mənfi ola bilməz. Kilidi söndürüb testi işlətdik: test düşdü. Deməli test həqiqətən kilidi yoxlayır (ADR-004).

**Niyə SQLite yox, PostgreSQL?** SQLite sətir kilidi vermir, bütün faylı kilidləyir. S9-u real şəkildə test etmək olmur (ADR-002).

**Niyə mikroservis yox?** "Anbardan çıxar + sifarişə yaz" bir tranzaksiya olmalıdır. Mikroservisdə bu, paylanmış tranzaksiya olardı (ADR-001).

**Qaydaları niyə `rules.py`-a çıxardınız?** Bazasız test olunsun deyə: 40 unit test 0.05 saniyəyə işləyir. View yalnız sorğunu oxuyur, service tranzaksiyanı idarə edir, rule isə qərarı verir.

**Qaytarmada niyə ən yeni partiya birinci dolur?** Ən köhnə partiya növbəti çıxış üçün sırada qalmalıdır, yoxsa FIFO sırası pozular.

**Usta xərcləri necə görmür?** Serverdə: `hide_costs()` cavabdan `cost_total`, `cost`, `profit` sahələrini silir. Frontend-də gizlətmək kifayət deyil, çünki API-ni birbaşa çağırmaq olar. Test: `test_s11_*`.

**Başqa ustanın sifarişi üçün niyə 403 yox, 404?** 403 sifarişin mövcud olduğunu göstərir. 404 heç nə açıqlamır.

**Tamamlanmış sifarişi yenidən açanda stok niyə dəyişmir?** Hissələr fiziki olaraq maşındadır. Stok yalnız hissə sətrdən silinəndə və ya sifariş ləğv olunanda qayıdır.

**Alış ləğv edilə bilərmi?** Yalnız heç bir ədədi istifadə olunmayıbsa (R7). Yoxsa maya dəyəri olan sifarişlər "havada" qalardı.

**AI-dan necə istifadə etdiniz?** Hər PR-da qeyd olunub. AI-ın yazdığı kodu oxuduq, testlərlə yoxladıq, lazım olanda dəyişdik. Hər üzv öz sahəsini izah edə bilir.
