# Alızadə Alı — Sifarişlər, rollar, frontend, testlər, CI

Servo Lite · müdafiəyə hazırlıq vərəqi

**Sənin hissən:** komanda rəhbəri. Sifarişlər modulu, giriş və rollar, bütün veb interfeys, test strukturu, CI/CD, demo baza, README. Modulları bir-birinə sən bağlamısan. Çıxışı və demonu da sən edirsən.

## 1. Sənin faylların

| Fayl | Nə edir |
|---|---|
| `backend/orders/models.py` | Order, OrderService, OrderProduct. Sifariş maşın məlumatını müştəridən köçürür |
| `backend/orders/rules.py` | **Saf qaydalar:** `order_totals()`, `check_editable()`, `check_discount()`, `check_can_complete()`, `check_can_reopen()`, `check_can_cancel()`, `can_view_order()`, `hide_costs()` |
| `backend/orders/services.py` | `create_order`, `add_service`, `add_product` (anbardan `take_stock` çağırır), `remove_product` (`return_stock`), `complete`, `reopen`, `cancel` |
| `backend/accounts/*` | İstifadəçi, rollar (ADMIN / MECHANIC), JWT ilə giriş, `IsAdmin` icazəsi |
| `backend/core/*` | `/health`, panel (`/api/dashboard/`), `RuleError` → `{rule, detail}` cavabı, `seed_demo` |
| `frontend/src/*` | Bütün React tətbiqi: Layout, Login, Panel, Sifarişlər, Sifariş detalı, Müştərilər, Ustalar və s. |
| `backend/tests/integration/test_api.py` | API testləri (25 test) |
| `backend/tests/unit/test_order_rules.py` | Sifariş qaydalarının unit testləri (18 test) |
| `.github/workflows/ci.yml` | CI: Backend, Frontend, Semgrep, Docker + Trivy |
| `.github/pull_request_template.md`, `.pre-commit-config.yaml` | PR şablonu (AI sahəsi ilə), pre-commit |
| `README.md`, `docs/requirements.md` | Əsas sənədlər |

## 2. Sənin qaydaların

**R4. Kilid.** Yalnız açıq sifariş dəyişə bilər. Tamamlanmış və ləğv edilmiş sifarişə xidmət/hissə əlavə etmək, silmək, endirim dəyişmək olmaz. Tamamlanmışı **yalnız rəhbər** yenidən aça bilər. Yalnız açıq sifariş ləğv olunur.
Kodda: `check_editable()`, `check_can_reopen()`, `check_can_cancel()`.

**R5. Tamamlama və endirim.** Boş sifariş tamamlanmır. Endirim 0-dan kiçik və cəmdən böyük ola bilməz.
Kodda: `check_can_complete()`, `check_discount()`.

**R8. Usta görünüşü.** Usta yalnız ona təyin olunan sifarişləri görür. Başqasınınkı üçün 404 alır. API ustaya alış qiyməti, maya dəyəri və mənfəəti heç vaxt göndərmir.
Kodda: `can_view_order()` və `hide_costs()`. Sonuncu cavabdan `cost`, `cost_total`, `profit` sahələrini rekursiv silir. Ödəniş, hesabat, anbar və alış API-ləri `IsAdmin` ilə bağlıdır.

## 3. Sənin ssenariləriniz

**S4.** Sifariş tamamlanıb → hissə yazılmaq istənir → **409**, `R4`, anbar dəyişmir.
**S5.** Usta öz tamamlanmış sifarişini açmaq istəyir → **403**, `R4`.
**S6.** Cəm 15 AZN → 16 AZN endirim → `R5`.
**S7.** Boş sifariş → "Tamamla" → `R5`.
**S11.** Rəşad Aynurun sifarişini açır → **404**. Öz sifarişində `cost_total`, `cost`, `profit` yoxdur.

## 4. Modullar necə bağlanıb (sən bağlamısan)

- `orders` → `warehouse`: hissə yazılanda `take_stock()`, silinəndə `return_stock()`. Hər ikisi eyni tranzaksiyada. Xəta olsa, hər şey geri qaytarılır.
- `orders` → `payments`: yenidən açmadan əvvəl ödənilən məbləğ yoxlanır (R9).
- `core` → hamısı: panel bütün modullardan rəqəm toplayır (gəlir, mənfəət, yığılan, anbar dəyəri, borclar).
- Hər qayda pozuntusu `RuleError(rule, message, http_status)` olur. Ümumi handler onu `{"rule": "R1", "detail": "..."}` JSON-a çevirir. Frontend bu mesajı qırmızı qutuda göstərir.

## 5. Testlər və CI

- Cəmi **99 backend testi** (62 unit + 37 integration), örtük **95%**. Frontend-də **16 test** (Vitest).
- Test piramidası: əsas qaydalar unit testlərdə (bazasız, sürətli), API və paralellik integration testlərdə (real PostgreSQL ilə).
- **CI hər PR-da və main-ə push-da işləyir.** 4 iş:
  1. Backend: ruff (lint), pytest, örtük 85%-dən azdırsa yıxılır.
  2. Frontend: eslint, typecheck, vitest, build.
  3. Semgrep: kodda təhlükəsizlik problemləri axtarır.
  4. Docker: image-ləri qurur, `/health`-i yoxlayır, Trivy ilə zəiflikləri axtarır (HIGH/CRITICAL olsa yıxılır).

## 6. Gözlənilən suallar və cavablar

**Niyə JWT?**
Frontend və API ayrı konteynerlərdədir. JWT ilə hər sorğu öz tokenini daşıyır, server sessiya saxlamır.

**Usta xərcləri necə görmür, yalnız ekranda gizlədirsiniz?**
Xeyr, API səviyyəsində. `hide_costs()` serverdə həmin sahələri cavabdan silir. Brauzerin dev tools-unda da görünmür. S11 testi bunu yoxlayır.

**Sifariş yenidən açılanda hissələr anbara qayıdırmı?**
Xeyr. Hissələr hələ də maşındadır. Yalnız sifariş yenidən redaktə edilə bilən olur. Hissə silinsə, o zaman anbara qayıdır (R3).

**Ləğv edəndə nə olur?**
Bütün hissələr eyni partiyalara qayıdır (R3), sifariş "ləğv edilib" olur və hesabata düşmür.

**Örtük 95%-dir, qalan 5% nədir?**
Əsasən admin panel konfiqurasiyası və nadir xəta budaqları. Qaydaların hamısı test olunub.

**AI-dan istifadə etmisiniz?**
Düz cavab ver: bəli, köməkçi kimi istifadə etmişik. PR şablonunda bunun üçün ayrıca sahə var. Kodu oxuyub başa düşdük, testlərlə yoxladıq, hər üzv öz hissəsini izah edə bilir.

**Niyə React + Vite?**
Sürətli, sadə, TypeScript ilə səhvlər tez tutulur. Əlavə UI kitabxanası yoxdur, CSS özümüzündür.
