# Servo Lite: çıxış mətni və bölgü

Komanda: **Alızadə Alı · Əliyev Raul · Quliyev Şahin · Fətəliyev Sakif · Əliyev Tural**

Ümumi vaxt təxminən 17 dəqiqədir: Raul ~2.5 dəqiqə, Şahin ~2.5 dəqiqə, Sakif ~1.5 dəqiqə, Tural ~1.5 dəqiqə, Alı ~9 dəqiqə (slaydlar və canlı demo), sonra suallar.

Sayt: http://13.140.176.82:8090 · API sənədi: http://13.140.176.82:8091/docs

## 1. Bölgü: kim nə danışır

Hər üzv bir dəfə, ardıcıl danışır. Söz bir dəfə ötürülür və geri qayıtmır.

| Sıra | Üzv | Nə danışır | Vaxt | Kodda cavabdeh olduğu sahə | Suallarda cavab verir |
|---|---|---|---|---|---|
| 1 | **Əliyev Raul** | Slayd 1–4: giriş, sistem, 10 qayda, FIFO | ~2.5 dəq | Anbar və FIFO: `warehouse/rules.py`, `warehouse/services.py`, `tests/unit/test_warehouse_rules.py` | R1, R2, R3, R6, R7, ADR-003 |
| 2 | **Quliyev Şahin** | Slayd 5–7: S9, arxitektura, modullar | ~2.5 dəq | Paralellik, baza, Docker: `test_concurrency.py`, `docker-compose.yml`, `Dockerfile`-lar | S9, ADR-001, ADR-002, ADR-004, C4 |
| 3 | **Fətəliyev Sakif** | Slayd 8: müştəri ödənişləri və borc | ~1.5 dəq | Ödənişlər: `payments/*`, `tests/unit/test_payment_rules.py`, `DebtsPage.tsx`, ödəniş paneli | R9, S12–S15, ADR-005 |
| 4 | **Əliyev Tural** | Slayd 9: hesabatlar | ~1.5 dəq | Hesabatlar: `reports/*`, `tests/unit/test_report_rules.py`, `ReportsPage.tsx`, `charts.tsx` | R10, S16, S17, ADR-005 |
| 5 | **Alızadə Alı** | Slayd 10–15: ekranlar, testlər, CI, ADR, nəticə + bütün canlı demo | ~9 dəq | Sifarişlər, rollar, frontend, testlər, CI: `orders/*`, `accounts/*`, `frontend/src/*`, `.github/workflows/ci.yml` | R4, R5, R8, testlər, CI, demo |

Qaydalar:
- Hər kəs öz hissəsini əzbər yox, öz sözləri ilə danışsın. Aşağıdakı mətn nümunədir.
- Müəllim istənilən üzvə istənilən sual verə bilər. Hər kəs ən azı FIFO-nu (slayd 4) və S9-u (slayd 5) izah edə bilməlidir.

## 2. Slaydlar

### Slayd 1 — Başlıq · Raul

> Salam. Biz Alızadə Alı, Əliyev Raul, Quliyev Şahin, Fətəliyev Sakif və Əliyev Tural. Mən Raulam, layihəni təqdim edəcəm. Sonra Şahin arxitekturanı, Sakif ödənişləri, Tural hesabatları danışacaq, Alı isə ekranları, testləri və canlı demonu göstərəcək. Layihəmizin adı Servo Lite-dır. Bu, kiçik avtoservisin müştərilərini, anbarını və iş sifarişlərini idarə edən veb sistemdir.

### Slayd 2 — Sistem nə edir · Raul

> Sistemin üç əsas hissəsi var. Birincisi müştərilərdir: müştərini və maşınını qeyd edirik, ad, telefon və nömrə ilə axtarırıq. İkincisi anbardır: hissələr tədarükçüdən qaimə ilə gəlir, partiyalarla saxlanılır, tədarükçüyə borc izlənir. Üçüncüsü sifarişlərdir: maşın servisə gəlir, ustaya iş təyin olunur, xidmət və hissə əlavə edilir, sonda mənfəət hesablanır. Üstəlik müştərinin ödənişlərini və borcunu izləyirik, aylıq hesabat çıxarırıq. Sistemdə iki rol var: rəhbər hər şeyi görür, usta isə yalnız öz işlərini görür.

### Slayd 3 — 10 biznes qaydası · Raul

> Layihənin çətin hissəsi sadə əlavə et-sil əməliyyatları deyil, bu 10 qaydadır. Ən çətini anbarla sifarişin birgə işidir.
>
> R1: anbarda olandan çox hissə vermək olmaz.
> R2: FIFO, yəni əvvəl ən köhnə alınmış hissə gedir və maya dəyəri onun qiyməti ilə hesablanır.
> R3: hissə qaytarılanda götürüldüyü partiyaya geri düşür.
> R4: tamamlanmış sifariş kilidlənir, onu yalnız rəhbər yenidən aça bilər.
> R5: boş sifariş tamamlanmır, endirim cəmdən çox ola bilməz.
> R6: ödənilməmiş alış tədarükçüyə borcdur, borcdan çox ödəmək olmaz.
> R7: hissələri istifadə olunmuş alışı ləğv etmək olmaz.
> R8: usta yalnız öz sifarişlərini görür, alış qiymətini və mənfəəti görmür.
> R9: müştəri yalnız tamamlanmış sifarişə ödəyir, borcdan çox ödəmək olmaz.
> R10: hesabata yalnız tamamlanmış sifarişlər düşür, dövr 1–24 ay olur.
>
> Hər qaydanın kodda yeri və testi var. Hansı qaydanın harada yazıldığını və hansı testin onu yoxladığını tələblər sənədində cədvəl şəklində vermişik.

### Slayd 4 — FIFO nümunəsi · Raul

> Eyni yağ filtrini müxtəlif vaxtlarda müxtəlif qiymətə alırıq: əvvəl 10 manata, sonra 12 manata. Tək bir alış qiyməti saxlasaq, mənfəət yanlış çıxar. Ona görə hər alışı ayrıca partiya kimi saxlayırıq.
>
> Sifarişə 3 filtr yazılanda sistem əvvəl köhnə partiyadan 2 ədədi 10 manata, sonra yeni partiyadan 1 ədədi 12 manata götürür. Maya dəyəri 32 manat olur. 3 filtri 54 manata satmışıq, deməli mənfəət 22 manatdır. Bu nümunə testlərimizdə də var.

Sonra Şahinə ötür: "Bu qaydaların ən çətin halını və arxitekturanı Şahin danışacaq." Raulun hissəsi burada bitir.

### Slayd 5 — S9: eyni anda iki sorğu · Şahin

> Anbarda son 1 hissə qalıb və iki usta onu eyni saniyədə istəyir. Diqqət etməsək, hər ikisi alar və anbarda qalıq mənfi olar.
>
> Bunun qarşısını iki yolla alırıq. Birincisi: məhsulun sətrini bazada `SELECT FOR UPDATE` ilə kilidləyirik. İkinci sorğu gözləyir, sonra qalığın 0 olduğunu görür və rədd olunur. İkincisi: bazada CHECK qaydası var, qalıq mənfi ola bilməz.
>
> Testin həqiqətən işlədiyini sübut etmək üçün kilidi koddan çıxardıq və test yıxıldı. Kilidi geri qaytardıq, test keçdi.

Bu slayd ən güclü slayddır. Yavaş və aydın danış.

### Slayd 6 — Arxitektura (C4, səviyyə 2) · Şahin

> Sistem üç konteynerdən ibarətdir: React frontend nginx ilə, Django REST API və PostgreSQL bazası. Hamısı bir əmrlə qalxır: `docker compose up`.
>
> Mikroservis seçmədik, çünki anbardan hissə çıxarmaq və sifarişə yazmaq bir tranzaksiya olmalıdır. Mikroservisdə bu çox mürəkkəbləşərdi. Bu qərarı ADR-001-də yazmışıq. SQLite yox, PostgreSQL seçdik, çünki SQLite sətir kilidi vermir. Bu da ADR-002-dədir.

### Slayd 7 — Modullar və qatlar (C4, səviyyə 3) · Şahin

> Backend-də 6 modul var: hesablar, müştərilər, anbar, sifarişlər, ödənişlər və hesabatlar. Hər modulda üç qat var. Views sorğunu qəbul edir. Services tranzaksiyanı və kilidi idarə edir. Rules isə saf qaydalardır, bazaya toxunmurlar, ona görə 62 unit test bir saniyədən az vaxtda işləyir.
>
> Sifariş modulu anbara birbaşa toxunmur. O, anbara yalnız iki funksiya ilə müraciət edir: `take_stock` və `return_stock`.

Sonra Sakifə ötür: "Sonra əlavə etdiyimiz iki modul var. Birincisini Sakif danışacaq." Şahinin hissəsi burada bitir.

### Slayd 8 — Müştəri ödənişləri və borc · Sakif

> Sifariş tamamlanandan sonra müştəri pulu bir dəfəyə və ya hissə-hissə ödəyə bilər. Hər ödəniş ayrıca yazılır: məbləğ, üsul (nağd, kart, köçürmə) və kim qəbul edib. Sifarişin üç vəziyyəti var: ödənilməyib, qismən ödənilib, ödənilib.
>
> Burada R9 qaydası işləyir. Ödəniş yalnız tamamlanmış sifarişə edilir, 0-dan böyük olmalıdır və borcdan çox ola bilməz. Ekranda görürsünüz: borc 63 manatdır, 70 manat yazanda sistem R9 xətası verir.
>
> İki vacib hal da var. Ödənişi olan sifarişi yenidən açmaq olmaz, çünki pul artıq alınıb. Və iki nəfər eyni sifarişə eyni anda ödəniş yazsa, sifariş sətri kilidlənir, ikinci ödəniş borcu yenidən yoxlayır. Bunu paralel testlə sübut etmişik. Rəhbər bütün borcluları ayrıca səhifədə görür.

Sonra Turala ötür: "Bu ödənişlər hesabatlara da düşür, onu Tural danışacaq." Sakifin hissəsi burada bitir.

### Slayd 9 — Hesabatlar · Tural

> Rəhbər üçün hesabat səhifəsi düzəltdik. Orada ay-ay gəlir, mənfəət və yığılan ödənişlər görünür. Bundan başqa, ən çox satılan hissələr və hər ustanın gördüyü iş var.
>
> R10 qaydası: hesabata yalnız tamamlanmış sifarişlər düşür və tamamlandığı aya yazılır. Mənfəət gəlirdən FIFO maya dəyəri çıxılmaqla hesablanır, yəni Raulun danışdığı FIFO burada da işləyir. Dövr 1-dən 24 aya qədər ola bilər, başqa rəqəm yazılsa sistem xəta verir.
>
> Qrafiki heç bir kitabxana olmadan, SVG ilə özümüz çəkdik. Siçanı sütunun üstünə gətirəndə dəqiq rəqəm çıxır, altında eyni məlumat cədvəl şəklində də var.

Sonra Alıya ötür: "İndi bütün bunların ekranda necə işlədiyini Alı göstərəcək." Turalın hissəsi burada bitir.

### Slayd 10 — Sifariş ekranı · Alı

> Qayda pozulanda istifadəçi qaydanın nömrəsini görür. Məsələn, 9 əyləc bəndi istənir, anbarda isə 4 var. Sistem R1 xətası verir və anbar dəyişmir. Hissə yazılanda maya dəyəri FIFO ilə hesablanır. "Qaytar" düyməsi basılanda hissə götürüldüyü partiyaya geri qayıdır.

### Slayd 11 — Usta görünüşü · Alı

> Usta yalnız öz sifarişlərini görür. Alış qiyməti və mənfəət ona ümumiyyətlə göndərilmir. Bu, sadəcə ekranda gizlədilmir, serverdə silinir. Çünki ekranda gizlətsək, API-ni birbaşa çağırıb yenə görmək olardı.
>
> Usta başqa ustanın sifarişini açmağa çalışsa, "tapılmadı", yəni 404 cavabı alır. Tamamlanmış sifarişi də yenidən aça bilmir, bunu yalnız rəhbər edə bilər.


### Slayd 12 — Testlər · Alı

> Backend-də 99 test var: 62 unit test və 37 inteqrasiya testi. Kodun 95%-i testlə yoxlanır, CI-da minimum 85% tələb olunur. Frontend-də 16 test var.
>
> Hər qayda üçün ən azı bir unit test və bir API testi yazmışıq. Test adları ssenarinin nömrəsini göstərir, məsələn `test_s9_...`. Demo bazasının da düzgünlüyünü ayrıca testlə yoxlayırıq.

### Slayd 13 — CI/CD · Alı

> Hər pull request-də GitHub Actions avtomatik işləyir. Əvvəl kodun stilini yoxlayır, sonra bütün testləri işlədir və örtüyü ölçür. Semgrep kodda təhlükəsizlik səhvlərini axtarır. Sonra Docker image-ləri qurulur və Trivy onlarda zəif kitabxanaları yoxlayır. Bir addım yıxılsa, kod `main`-ə düşə bilməz.

### Slayd 14 — ADR-lər · Alı

> Vacib qərarları ADR şəklində yazmışıq. Beş ADR var: modul monolit, texnologiya seçimi, FIFO partiyaları, paralel sorğuların idarəsi və ödəniş-hesabat modulları. Hər birində problemi, seçdiyimiz həlli və imtina etdiyimiz variantları səbəbi ilə göstərmişik.


### Slayd 15 — Nəticə · Alı

> Nəticədə 10 biznes qaydası olan, testlərlə qorunan və bir əmrlə qalxan işlək bir sistem qurduq. Sistem indi serverdə işləyir. İndi onu canlı göstərim.

## 3. Canlı demo · Alı

Demonun hamısını Alı aparır, 17 addımı ardıcıl. Terminal (SSH ilə serverə qoşulmuş) əvvəlcədən açıq olsun.

Hazırlıq (təqdimatdan əvvəl serverdə):
```bash
cd /opt/servo-lite
docker compose down -v
docker compose up -d
```
Bu əmrlər bazanı təmiz demo məlumata qaytarır. 1–2 dəqiqə gözləyin.

### Saytda: addım 1–14

| # | Nə edirsən | Nə deyirsən |
|---|---|---|
| 1 | `admin@servo.az` / `admin12345` ilə gir → **Panel** | "Rəhbər paneli: bu ayın gəliri, FIFO ilə hesablanmış mənfəət, bu ay yığılan ödəniş, müştərilərin borcu, anbarın dəyəri, tədarükçü borcu və azalan məhsullar." |
| 2 | **Anbar** → "Yağ filtri" (OF-100) → **Partiyalar** | "İki partiya var, 10 və 12 manatlıq. Növbəti satış köhnə partiyadan gedəcək." |
| 3 | **Sifarişlər** → ən yuxarıdakı **Murad Həsənov** (açıq) → "Əyləc bəndi (ön)", say **9** | Qırmızı xəta çıxır: "R1 … mövcud: 4". De: "Anbarda olandan çox vermək olmaz." |
| 4 | Eyni hissədən say **2** | "Sətir yazıldı, maya dəyəri FIFO ilə hesablandı, mənfəət yeniləndi (R2)." |
| 5 | Həmin sətirdə **Qaytar** | "Hissə götürüldüyü partiyaya qayıtdı (R3)." |
| 6 | Endirim sahəsinə cəmdən böyük rəqəm yaz | Xəta çıxır: "R5: endirim cəmdən çox ola bilməz." |
| 7 | **Tamamla**, sonra hissə əlavə etməyə çalış | "Sifariş kilidləndi, artıq dəyişmək olmaz (R4)." |
| 8 | **Alışlar** → yeni qaimə (cəmi 100 ₼), 30 ₼ ödə, sonra 80 ₼ ödəməyə çalış | "Borc 70 ₼-dir. Borcdan çox ödəmək olmaz (R6)." |
| 9 | **AP-001** qaiməsini **Ləğv** et | Xəta çıxır: "R7: … istifadə olunub." |
| 10 | **Sifarişlər** → Murad Həsənovun **"Qismən ödənilib"** nişanlı sifarişi (borc 63 ₼) → Ödənişlər bölməsində **70** yaz → **Ödənişi qəbul et** | Xəta çıxır: "R9: … borcundan çox ola bilməz." De: "Borcdan çox ödəmək olmaz." |
| 11 | **Tam borc** → **Ödənişi qəbul et**, sonra **Yenidən aç** | Vəziyyət "Ödənilib" olur. Yenidən açanda R9 xətası: "Ödənişi olan sifariş açılmır." |
| 12 | **Müştəri borcları** | "Bütün borclu sifarişlər, ən çox borcu olan yuxarıda. Paneldəki rəqəm buradan gəlir." |
| 13 | **Hesabatlar** → dövrü **12 ay** seç, sütunun üstünə gəl | "Ay-ay gəlir, FIFO mənfəəti və yığılan pul. Altda ən çox satılan hissələr və ustalar (R10)." |
| 14 | Sol altda çıxış düyməsi (ox işarəsi) → `rashad@servo.az` / `usta12345` ilə gir | "Usta yalnız öz sifarişlərini görür, maya dəyəri, mənfəət, ödəniş və hesabat menyusu yoxdur (R8)." |

### Terminal və GitHub: addım 15–17

| # | Nə edirsən | Nə deyirsən |
|---|---|---|
| 15 | Serverdə: `cd /opt/servo-lite && docker compose exec backend pytest tests/integration/test_concurrency.py -v` | "Paralel sorğular son hissələri istəyir, iki paralel ödəniş eyni borcu ödəmək istəyir. Yalnız lazım olan qədəri uğurlu olur, qalanları rədd edilir." |
| 16 | http://13.140.176.82:8091/docs | "API sənədi koddan avtomatik yaranır." |
| 17 | GitHub → **Actions** | "Hər PR-da CI işləyir: lint, testlər, örtük, Semgrep, Trivy. Hamısı yaşıldır." |

Demo bazanı dəyişir. Növbəti çıxışdan əvvəl bazanı yenidən sıfırlayın.

## 4. Suallar: kim cavab verir

**Raul cavab verir**
- **Niyə FIFO?** Eyni hissə müxtəlif qiymətə alınır. Tək qiymət saxlasaq, mənfəət yalan olar. Real anbarda da köhnə mal əvvəl gedir (ADR-003).
- **Qaytarmada niyə ən yeni partiya birinci dolur?** Ən köhnə partiya növbəti çıxış üçün sırada qalmalıdır, yoxsa FIFO sırası pozular.
- **Alış ləğv edilə bilərmi?** Yalnız heç bir ədədi istifadə olunmayıbsa (R7). Yoxsa onun maya dəyəri ilə yazılmış sifarişlər "havada" qalardı.
- **Borc necə hesablanır?** Qaimənin cəmindən ödənmiş məbləğ çıxılır. Ödəmə 0-dan böyük, borcdan isə kiçik və ya ona bərabər olmalıdır (R6).

**Alı cavab verir**
- **Usta xərcləri necə görmür?** Server cavabdan `cost`, `cost_total` və `profit` sahələrini silir (`hide_costs`). Yalnız ekranda gizlətmək kifayət deyil, çünki API-ni birbaşa çağırmaq olar.
- **Başqa ustanın sifarişi üçün niyə 403 yox, 404?** 403 sifarişin mövcud olduğunu açıqlayır. 404 heç nə açıqlamır.
- **Tamamlanmış sifarişi yenidən açanda anbar niyə dəyişmir?** Hissələr fiziki olaraq maşındadır. Anbar yalnız hissə sifarişdən silinəndə və ya sifariş ləğv olunanda geri dolur.
- **Giriş necə işləyir?** JWT token ilə. E-poçt və parolla girilir, token brauzerdə saxlanılır və hər sorğuya əlavə olunur.
- **CI nə yoxlayır?** Lint, testlər, minimum 85% örtük, Semgrep və Docker build ilə Trivy. Biri yıxılsa, `main`-ə birləşdirmək olmur.
- **Testləri necə yazdınız?** Qaydalar üçün bazasız unit testlər, API üçün inteqrasiya testləri, S9 üçün real PostgreSQL ilə thread testi. Test adları ssenari nömrəsini daşıyır.

**Sakif cavab verir**
- **Niyə ödəniş yalnız tamamlanmış sifarişə?** Açıq sifarişin cəmi hələ dəyişə bilər. Yekun məbləğ bəlli olmadan borcu düzgün hesablamaq olmur (R9).
- **Borc necə hesablanır?** Sifarişin yekunundan (endirimdən sonra) bütün ödənişlərin cəmi çıxılır.
- **İki nəfər eyni anda ödəsə nə olur?** Sifariş sətri `SELECT FOR UPDATE` ilə kilidlənir. İkinci ödəniş gözləyir, sonra yeni borcu görür. Artıq ödəniş olmur (S15).
- **Ödənişi olan sifariş niyə yenidən açılmır?** Açıb hissə silsək, müştəri borcdan çox ödəmiş olar. Ona görə 409 R9 xətası verilir (S14).
- **Ödənişi silmək olarmı?** İndi yox. Bu, növbəti iş kimi yazılıb: geri qaytarma ayrıca əməliyyat olacaq, silmə yox.

**Tural cavab verir**
- **Mənfəət necə hesablanır?** Gəlir (endirimdən sonra yekun) çıxılsın FIFO maya dəyəri. Maya dəyəri hissə yazılanda partiyadan götürülür (R2).
- **Niyə yalnız tamamlanmış sifarişlər?** Açıq sifariş hələ dəyişə bilər. Hesabat dəyişməyən rəqəmlərə əsaslanmalıdır (R10).
- **Ay necə müəyyən olunur?** Sifarişin tamamlandığı tarixə görə, Bakı vaxtı ilə. Gecə saat 00:30-da tamamlanan sifariş yeni aya düşür.
- **Niyə 24 ay limiti?** Çox böyük sorğu serveri yükləyər. 1-dən az və ya 24-dən çox olsa 400 R10 xətası qaytarılır (S17).
- **Qrafiki necə çəkdiniz?** Kitabxanasız, React-da SVG ilə. Hər sütunun üzərinə gələndə tooltip çıxır, eyni rəqəmlər cədvəldə də var.

**Şahin cavab verir**
- **S9-u necə həll etdiniz?** `SELECT FOR UPDATE` ilə sətir kilidi qoyduq, bazada da CHECK var. Kilidi söndürüb testi işlətdik, test yıxıldı (ADR-004).
- **Niyə SQLite yox?** SQLite sətir kilidi vermir, bütün faylı kilidləyir. S9-u real yoxlamaq olmur (ADR-002).
- **Niyə mikroservis yox?** "Anbardan çıxar + sifarişə yaz" bir tranzaksiyadır. Mikroservisdə bu, paylanmış tranzaksiya olardı (ADR-001).
- **Qaydaları niyə `rules.py`-a çıxardınız?** Bazasız test olunsun deyə. View sorğunu oxuyur, service tranzaksiyanı idarə edir, rule isə qərarı verir.

**Hər kəs bilməlidir**
- **Demo məlumatları realdırmı?** Xeyr. Bütün adlar və nömrələr uydurmadır. 6 aylıq tarixçə (ödənişlər də daxil) sistemin öz funksiyaları ilə yaradılıb, ona görə hesablamalar real işdəki kimidir.
- **AI-dan istifadə etdinizmi?** Bəli. Hər PR-da hansı hissəni AI-ın yazdığını qeyd etdik. Kodu oxuduq, testlərlə yoxladıq və hər üzv öz hissəsini izah edə bilir.
