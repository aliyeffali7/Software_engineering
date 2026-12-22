# Quliyev Şahin — Paralellik, baza, Docker, arxitektura

Servo Lite · müdafiəyə hazırlıq vərəqi

**Sənin hissən:** eyni anda gələn sorğuların qorunması (S9), PostgreSQL bazası, Docker və docker compose, müştərilər modulu, arxitektura sənədləri (ADR-001, 002, 004 və C4 diaqramları).

Çıxışı Alı edir, amma müəllim bu hissə barədə sualı **sənə** verə bilər. Layihədə ən çətin texniki sual adətən S9 barədə olur.

## 1. Sənin faylların

| Fayl | Nə edir |
|---|---|
| `backend/tests/integration/test_concurrency.py` | Paralel sorğu testləri: S9 (2 və 6 thread), S15 |
| `backend/warehouse/services.py` → `_lock_product()` | `SELECT … FOR UPDATE` ilə məhsul sətrini kilidləyir |
| `backend/warehouse/models.py` → CHECK məhdudiyyətləri | Bazada `remaining_quantity >= 0` və `remaining ≤ quantity` |
| `docker-compose.yml` | 3 konteyner: db (PostgreSQL 16), backend (Django + gunicorn), frontend (nginx) |
| `backend/Dockerfile`, `frontend/Dockerfile` | Image-lərin qurulması |
| `frontend/nginx.conf` | Saytı verir, `/api`-ni backend-ə ötürür |
| `backend/customers/*` | Müştərilər: qeydiyyat, unikal telefon, axtarış |
| `docs/adr/ADR-001`, `ADR-002`, `ADR-004`, `docs/c4.md` | Arxitektura qərarları və C4 diaqramları |

## 2. S9: əsas mövzun

**Problem.** Anbarda son 1 hissə var. İki usta eyni saniyədə onu sifarişə yazır. İki sorğu eyni anda "qalıq 1-dir" görür, ikisi də götürür, qalıq **−1** olur.

**Həll — iki müdafiə xətti:**
1. **Sətir kilidi.** `take_stock()` əvvəl `_lock_product()` çağırır. Bu, məhsulun sətrini `SELECT … FOR UPDATE` ilə kilidləyir. İkinci tranzaksiya kilidin açılmasını gözləyir. Sonra yenidən oxuyur, qalığın 0 olduğunu görür və `R1` alır.
2. **Bazada CHECK.** Kodda səhv olsa belə, baza mənfi qalığı yazmağa icazə vermir.

**Sübut.** Testdə `threading.Barrier` ilə 2 (və 6) thread eyni anda başladılır. Kilidi koddan çıxaranda test **yıxıldı**, geri qaytaranda **keçdi**. Deməli test həqiqətən kilidi yoxlayır, təsadüfən yaşıl deyil.

**S15** eyni ideyadır, müştəri ödənişləri üçün: sifariş sətri kilidlənir, iki kassir eyni borcu iki dəfə ala bilmir.

## 3. Arxitektura

**Konteynerlər (C4 səviyyə 2):** brauzer → frontend (React, nginx) → backend (Django REST, gunicorn) → PostgreSQL. Hamısı `docker compose up -d --build` ilə qalxır.

**Modullar (C4 səviyyə 3):** accounts, customers, warehouse, orders, payments, reports, core. Hər modulda 3 qat var: views (sorğu), services (tranzaksiya, kilid), rules (saf qayda).

**C4 nədir:** sistemi xəritə kimi 3 səviyyədə göstərən diaqram üsuludur. Səviyyə 1: sistemdən kim istifadə edir. Səviyyə 2: sistem hansı hissələrdən ibarətdir. Səviyyə 3: API-nin içində hansı modullar var.

## 4. Sənin ADR-lərin

- **ADR-001. Modul monolit.** Mikroservis yox, çünki "anbardan çıxar + sifarişə yaz" bir tranzaksiya olmalıdır. Mikroservisdə bu, paylanmış tranzaksiya olardı. Modullar sərhədlə ayrılıb: `orders` anbara yalnız `take_stock()` və `return_stock()` ilə toxunur.
- **ADR-002. Django + PostgreSQL.** SQLite sətir kilidi vermir, bütün faylı kilidləyir. S9-u real test etmək üçün PostgreSQL lazımdır.
- **ADR-004. Kilid + DB məhdudiyyəti.** `FOR UPDATE` əsas müdafiədir, CHECK ikinci xəttdir. Optimistik kilid (versiya sahəsi) də mümkün idi, amma təkrar cəhd məntiqi tələb edirdi.

## 5. Testlərin

- `test_s9_only_one_of_two_parallel_orders_gets_the_last_unit`
- `test_s9_many_parallel_requests_never_oversell`
- `test_s15_two_parallel_payments_never_overpay`
- `test_us4_duplicate_customer_phone_is_conflict`, `test_us4_customer_search_by_plate`
- `test_health_checks_database` (`/health` bazanı yoxlayır)

İşlətmək üçün (PostgreSQL lazımdır): `cd backend && pytest tests/integration/test_concurrency.py -v`, serverdə isə `docker compose exec backend pytest tests/integration/test_concurrency.py -v`.

## 6. Demoda sənin hissən

Addım 15: serverdə terminal açılır, paralel testlər işlədilir. Yalnız lazım olan qədər sorğu uğurlu olur, qalanları rədd edilir.

## 7. Gözlənilən suallar və cavablar

**`SELECT FOR UPDATE` nə edir?**
Oxunan sətri tranzaksiya bitənə qədər kilidləyir. Başqa tranzaksiya həmin sətri dəyişmək və ya kilidləmək istəsə, gözləyir.

**Niyə yalnız CHECK kifayət deyil?**
CHECK mənfi qalığı dayandırır, amma istifadəçiyə aydın `R1` mesajı yerinə baza xətası çıxardı. Kilid düzgün qaydada rədd edir, CHECK isə ehtiyat xəttdir.

**Deadlock ola bilərmi?**
Hissə yazan bir sorğu yalnız bir məhsul sətrini kilidləyir, ona görə iki sorğunun bir-birini gözləyib ilişməsi çətindir. Olsa belə, PostgreSQL birini dayandırar və tranzaksiya geri qaytarılar.

**Niyə SQLite yox?**
SQLite bütün bazanı kilidləyir və `FOR UPDATE`-i dəstəkləmir. S9 testi orada mənasız olardı (ADR-002).

**Docker niyə?**
Hər kəsdə və serverdə eyni mühit olur. Bir əmrlə 3 konteyner qalxır, CI da eyni image-ləri qurub `/health`-i yoxlayır və Trivy ilə zəiflikləri axtarır.

**`/health` nə qaytarır?**
`{"status": "ok", "database": "ok"}`. Baza əlçatan deyilsə, 503 qaytarır. Docker və CI bununla sistemin sağ olduğunu yoxlayır.
