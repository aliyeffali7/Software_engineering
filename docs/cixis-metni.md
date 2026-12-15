# Servo Lite: çıxış mətni və bölgü

Komanda: **Alızadə Alı · Əliyev Raul · Quliyev Şahin**

Ümumi vaxt təxminən 15 dəqiqədir: Raul ~3 dəqiqə, Şahin ~2.5 dəqiqə, Alı ~9.5 dəqiqə (slaydlar və canlı demo), sonra suallar.

Sayt: http://13.140.176.82:8090 · API sənədi: http://13.140.176.82:8091/docs

## 1. Bölgü: kim nə danışır

Hər üzv bir dəfə, ardıcıl danışır. Söz bir dəfə ötürülür və geri qayıtmır.

| Sıra | Üzv | Nə danışır | Vaxt | Kodda cavabdeh olduğu sahə | Suallarda cavab verir |
|---|---|---|---|---|---|
| 1 | **Əliyev Raul** | Slayd 1–4: giriş, sistem, 8 qayda, FIFO | ~3 dəq | Anbar və FIFO: `warehouse/rules.py`, `warehouse/services.py`, `tests/unit/test_warehouse_rules.py` | R1, R2, R3, R6, R7, ADR-003 |
| 2 | **Quliyev Şahin** | Slayd 5–7: S9, arxitektura, modullar | ~2.5 dəq | Paralellik, baza, Docker: `test_concurrency.py`, `docker-compose.yml`, `Dockerfile`-lar | S9, ADR-001, ADR-002, ADR-004, C4 |
| 3 | **Alızadə Alı** | Slayd 8–13: ekranlar, testlər, CI, ADR, nəticə + bütün canlı demo | ~9.5 dəq | Sifarişlər, rollar, frontend, testlər, CI: `orders/*`, `accounts/*`, `frontend/src/*`, `.github/workflows/ci.yml` | R4, R5, R8, testlər, CI, demo |

Qaydalar:
- Hər kəs öz hissəsini əzbər yox, öz sözləri ilə danışsın. Aşağıdakı mətn nümunədir.
- Müəllim istənilən üzvə istənilən sual verə bilər. Hər kəs ən azı FIFO-nu (slayd 4) və S9-u (slayd 5) izah edə bilməlidir.

## 2. Slaydlar

### Slayd 1 — Başlıq · Raul

> Salam. Biz Alızadə Alı, Əliyev Raul və Quliyev Şahin. Mən Raulam, layihəni təqdim edəcəm, sonra Şahin arxitekturanı, Alı isə ekranları, testləri və canlı demonu göstərəcək. Layihəmizin adı Servo Lite-dır. Bu, kiçik avtoservisin müştərilərini, anbarını və iş sifarişlərini idarə edən veb sistemdir.

### Slayd 2 — Sistem nə edir · Raul

> Sistemin üç əsas hissəsi var. Birincisi müştərilərdir: müştərini və maşınını qeyd edirik, ad, telefon və nömrə ilə axtarırıq. İkincisi anbardır: hissələr tədarükçüdən qaimə ilə gəlir, partiyalarla saxlanılır, tədarükçüyə borc izlənir. Üçüncüsü sifarişlərdir: maşın servisə gəlir, ustaya iş təyin olunur, xidmət və hissə əlavə edilir, sonda mənfəət hesablanır. Sistemdə iki rol var: rəhbər hər şeyi görür, usta isə yalnız öz işlərini görür.

### Slayd 3 — 8 biznes qaydası · Raul

> Layihənin çətin hissəsi sadə əlavə et-sil əməliyyatları deyil, bu 8 qaydadır. Ən çətini anbarla sifarişin birgə işidir.
>
> R1: anbarda olandan çox hissə vermək olmaz.
> R2: FIFO, yəni əvvəl ən köhnə alınmış hissə gedir və maya dəyəri onun qiyməti ilə hesablanır.
> R3: hissə qaytarılanda götürüldüyü partiyaya geri düşür.
> R4: tamamlanmış sifariş kilidlənir, onu yalnız rəhbər yenidən aça bilər.
> R5: boş sifariş tamamlanmır, endirim cəmdən çox ola bilməz.
> R6: ödənilməmiş alış tədarükçüyə borcdur, borcdan çox ödəmək olmaz.
> R7: hissələri istifadə olunmuş alışı ləğv etmək olmaz.
> R8: usta yalnız öz sifarişlərini görür, alış qiymətini və mənfəəti görmür.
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

> Backend-də 4 modul var: hesablar, müştərilər, anbar və sifarişlər. Hər modulda üç qat var. Views sorğunu qəbul edir. Services tranzaksiyanı və kilidi idarə edir. Rules isə saf qaydalardır, bazaya toxunmurlar, ona görə 40 unit test bir saniyədən az vaxtda işləyir.
>
> Sifariş modulu anbara birbaşa toxunmur. O, anbara yalnız iki funksiya ilə müraciət edir: `take_stock` və `return_stock`.

Sonra Alıya ötür: "İndi bunun ekranda necə işlədiyini Alı göstərəcək." Şahinin hissəsi burada bitir.

### Slayd 8 — Sifariş ekranı · Alı

> Qayda pozulanda istifadəçi qaydanın nömrəsini görür. Məsələn, 9 əyləc bəndi istənir, anbarda isə 4 var. Sistem R1 xətası verir və anbar dəyişmir. Hissə yazılanda maya dəyəri FIFO ilə hesablanır. "Qaytar" düyməsi basılanda hissə götürüldüyü partiyaya geri qayıdır.

### Slayd 9 — Usta görünüşü · Alı

> Usta yalnız öz sifarişlərini görür. Alış qiyməti və mənfəət ona ümumiyyətlə göndərilmir. Bu, sadəcə ekranda gizlədilmir, serverdə silinir. Çünki ekranda gizlətsək, API-ni birbaşa çağırıb yenə görmək olardı.
>
> Usta başqa ustanın sifarişini açmağa çalışsa, "tapılmadı", yəni 404 cavabı alır. Tamamlanmış sifarişi də yenidən aça bilmir, bunu yalnız rəhbər edə bilər.


### Slayd 10 — Testlər · Alı

> Backend-də 68 test var: 40 unit test və 28 inteqrasiya testi. Kodun 94%-i testlə yoxlanır, CI-da minimum 85% tələb olunur. Frontend-də 11 test var.
>
> Hər qayda üçün ən azı bir unit test və bir API testi yazmışıq. Test adları ssenarinin nömrəsini göstərir, məsələn `test_s9_...`. Demo bazasının da düzgünlüyünü ayrıca testlə yoxlayırıq.

### Slayd 11 — CI/CD · Alı

> Hər pull request-də GitHub Actions avtomatik işləyir. Əvvəl kodun stilini yoxlayır, sonra bütün testləri işlədir və örtüyü ölçür. Semgrep kodda təhlükəsizlik səhvlərini axtarır. Sonra Docker image-ləri qurulur və Trivy onlarda zəif kitabxanaları yoxlayır. Bir addım yıxılsa, kod `main`-ə düşə bilməz.

### Slayd 12 — ADR-lər · Alı

> Vacib qərarları ADR şəklində yazmışıq. Dörd ADR var: modul monolit, texnologiya seçimi, FIFO partiyaları və paralel sorğuların idarəsi. Hər birində problemi, seçdiyimiz həlli və imtina etdiyimiz variantları səbəbi ilə göstərmişik.


### Slayd 13 — Nəticə · Alı

> Nəticədə 8 biznes qaydası olan, testlərlə qorunan və bir əmrlə qalxan işlək bir sistem qurduq. Sistem indi serverdə işləyir. İndi onu canlı göstərim.

## 3. Canlı demo · Alı

Demonun hamısını Alı aparır, 13 addımı ardıcıl. Terminal (SSH ilə serverə qoşulmuş) əvvəlcədən açıq olsun.

Hazırlıq (təqdimatdan əvvəl serverdə):
```bash
cd /opt/servo-lite
docker compose down -v
docker compose up -d
```
Bu əmrlər bazanı təmiz demo məlumata qaytarır. 1–2 dəqiqə gözləyin.

### Saytda: addım 1–10

| # | Nə edirsən | Nə deyirsən |
|---|---|---|
| 1 | `admin@servo.az` / `admin12345` ilə gir → **Panel** | "Rəhbər paneli: bu ayın gəliri, FIFO ilə hesablanmış mənfəət, anbarın dəyəri, tədarükçü borcu və azalan məhsullar." |
| 2 | **Anbar** → "Yağ filtri" (OF-100) → **Partiyalar** | "İki partiya var, 10 və 12 manatlıq. Növbəti satış köhnə partiyadan gedəcək." |
| 3 | **Sifarişlər** → ən yuxarıdakı **Murad Həsənov** (açıq) → "Əyləc bəndi (ön)", say **9** | Qırmızı xəta çıxır: "R1 … mövcud: 4". De: "Anbarda olandan çox vermək olmaz." |
| 4 | Eyni hissədən say **2** | "Sətir yazıldı, maya dəyəri FIFO ilə hesablandı, mənfəət yeniləndi (R2)." |
| 5 | Həmin sətirdə **Qaytar** | "Hissə götürüldüyü partiyaya qayıtdı (R3)." |
| 6 | Endirim sahəsinə cəmdən böyük rəqəm yaz | Xəta çıxır: "R5: endirim cəmdən çox ola bilməz." |
| 7 | **Tamamla**, sonra hissə əlavə etməyə çalış | "Sifariş kilidləndi, artıq dəyişmək olmaz (R4)." |
| 8 | **Alışlar** → yeni qaimə (cəmi 100 ₼), 30 ₼ ödə, sonra 80 ₼ ödəməyə çalış | "Borc 70 ₼-dir. Borcdan çox ödəmək olmaz (R6)." |
| 9 | **AP-001** qaiməsini **Ləğv** et | Xəta çıxır: "R7: … istifadə olunub." |
| 10 | Çıx → `rashad@servo.az` / `usta12345` ilə gir | "Usta yalnız öz sifarişlərini görür, maya dəyəri və mənfəət yoxdur (R8)." |

### Terminal və GitHub: addım 11–13

| # | Nə edirsən | Nə deyirsən |
|---|---|---|
| 11 | Serverdə: `cd /opt/servo-lite && docker compose exec backend pytest tests/integration/test_concurrency.py -v` | "İki və altı paralel sorğu son hissələri istəyir. Yalnız lazım olan qədəri uğurlu olur, qalanları rədd edilir." |
| 12 | http://13.140.176.82:8091/docs | "API sənədi koddan avtomatik yaranır." |
| 13 | GitHub → **Actions** | "Hər PR-da CI işləyir: lint, testlər, örtük, Semgrep, Trivy. Hamısı yaşıldır." |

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

**Şahin cavab verir**
- **S9-u necə həll etdiniz?** `SELECT FOR UPDATE` ilə sətir kilidi qoyduq, bazada da CHECK var. Kilidi söndürüb testi işlətdik, test yıxıldı (ADR-004).
- **Niyə SQLite yox?** SQLite sətir kilidi vermir, bütün faylı kilidləyir. S9-u real yoxlamaq olmur (ADR-002).
- **Niyə mikroservis yox?** "Anbardan çıxar + sifarişə yaz" bir tranzaksiyadır. Mikroservisdə bu, paylanmış tranzaksiya olardı (ADR-001).
- **Qaydaları niyə `rules.py`-a çıxardınız?** Bazasız test olunsun deyə. View sorğunu oxuyur, service tranzaksiyanı idarə edir, rule isə qərarı verir.

**Hər kəs bilməlidir**
- **Demo məlumatları realdırmı?** Xeyr. Bütün adlar və nömrələr uydurmadır. 6 aylıq tarixçə sistemin öz funksiyaları ilə yaradılıb, ona görə hesablamalar real işdəki kimidir.
- **AI-dan istifadə etdinizmi?** Bəli. Hər PR-da hansı hissəni AI-ın yazdığını qeyd etdik. Kodu oxuduq, testlərlə yoxladıq və hər üzv öz hissəsini izah edə bilir.
