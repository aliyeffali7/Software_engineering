# Servo Lite — Avtoservis İdarəetmə Sistemi

Kiçik avtoservis üçün veb sistem: **müştərilər**, **anbar (FIFO partiyalar)**, **alışlar və tədarükçü borcu**, **iş sifarişləri** və **mənfəət**.

**Çətin hissə:** anbar və sifariş. Hissə sifarişə yazılanda anbardan **ən köhnə partiyadan** çıxır (FIFO), maya dəyəri buna görə hesablanır. Anbarda olandan artıq hissə vermək olmaz. Son hissəni iki sorğu **eyni anda** istəsə, yalnız biri alır. Tamamlanmış sifariş kilidlənir. Usta alış qiymətlərini görmür.

| Sənəd | Nə var |
|---|---|
| [`docs/requirements.md`](docs/requirements.md) | Biznes qaydaları R1–R10, user story-lər US-1…US-15, Given–When–Then ssenariləri S1–S17, qayda → kod → test xəritəsi |
| [`docs/adr/`](docs/adr) | ADR-001 modul monolit · ADR-002 texnologiya · ADR-003 FIFO + ledger · ADR-004 paralellik · ADR-005 ödəniş və hesabat modulları |
| [`docs/c4.md`](docs/c4.md) | C4 diaqramları (kontekst, konteynerlər, komponentlər) + əsas axının ardıcıllıq diaqramı |
| [`docs/team-workflow.md`](docs/team-workflow.md) | Branch, PR, kod icmalı qaydaları və iş bölgüsü |
| [`docs/cixis-metni.md`](docs/cixis-metni.md) | Çıxış mətni və komanda bölgüsü (PDF: `docs/Servo_Lite_Cixis_Metni.pdf`) |
| [`docs/defense-guide.md`](docs/defense-guide.md) | Müdafiə üçün demo ssenarisi və gözlənilən suallar |
| [`docs/Servo_Lite_Senedler.pdf`](docs/Servo_Lite_Senedler.pdf) | Bütün sənədlər bir PDF-də |
| [`docs/Servo_Lite_Teqdimat.pptx`](docs/Servo_Lite_Teqdimat.pptx) | Təqdimat (PDF: `docs/Servo_Lite_Teqdimat.pdf`) |

## Stek

- **Backend:** Python 3.12, Django 5, Django REST Framework, PostgreSQL 16, JWT, pytest
- **Frontend:** React 18, TypeScript, Vite, React Router, Axios, Vitest
- **Infra:** Docker, docker compose, GitHub Actions (ruff, ESLint, testlər, coverage, Semgrep, Trivy), pre-commit

## Bir komanda ilə işə salmaq

```bash
docker compose up --build
```

| Nə | Ünvan |
|---|---|
| Veb tətbiq | http://localhost:5173 |
| API | http://localhost:8000/api/ |
| API sənədləri (Swagger) | http://localhost:8000/docs |
| Sağlamlıq yoxlaması | `GET http://localhost:8000/health` |

İlk işə salmada demo məlumat yazılır: son 6 ayın uydurma tarixçəsi (70+ müştəri, ~300 sifariş, qaimələr, borclar, qaytarmalar). Bütün adlar və nömrələr uydurmadır. Sürətli və kiçik baza üçün: `python manage.py seed_demo --no-history`.

| Rol | E-poçt | Şifrə |
|---|---|---|
| Rəhbər | `admin@servo.az` | `admin12345` |
| Usta | `rashad@servo.az` | `usta12345` |
| Usta | `aynur@servo.az`, `elvin@servo.az` | `usta12345` |

### Docker-siz (lokal)

PostgreSQL işləməlidir (bax `backend/.env.example`).

```bash
# Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
export POSTGRES_USER=postgres POSTGRES_PASSWORD=... POSTGRES_DB=servo
python manage.py migrate
python manage.py seed_demo
python manage.py runserver 8000

# Frontend (ayrı terminalda)
cd frontend
npm install
npm run dev        # /api sorğuları avtomatik localhost:8000-ə gedir
```

## Testlər

```bash
cd backend
pytest tests/unit                 # bazasız, saf qayda testləri (millisaniyələr)
pytest                            # hamısı: unit + inteqrasiya + S9 paralellik (PostgreSQL lazımdır)
pytest --cov                      # örtük hesabatı (~95%)

cd frontend
npm test                          # Vitest
npm run lint && npm run typecheck

# Docker ilə:
docker compose run --rm backend pytest
```

| | Say |
|---|---|
| Backend testləri | 99 (62 unit + 37 inteqrasiya, o cümlədən 3 paralellik testi) |
| Frontend testləri | 16 |
| Backend örtüyü | ~95% (CI-da minimum 85%) |

## Kodun keyfiyyəti

```bash
pip install pre-commit && pre-commit install     # bir dəfə
pre-commit run --all-files
```

- Backend: `ruff check .` və `ruff format .` (konfiqurasiya `backend/pyproject.toml`)
- Frontend: `npm run lint` (ESLint), `npm run typecheck` (TypeScript)
- CI (`.github/workflows/ci.yml`): lint → testlər + örtük → frontend build → Semgrep → Docker build + `/health` yoxlaması → Trivy

## Qovluq strukturu

```
backend/
  config/          # Django ayarları, URL-lər
  accounts/        # istifadəçi, rollar (Rəhbər / Usta), JWT giriş
  customers/       # müştərilər
  warehouse/       # məhsul, partiya, ledger, alış, tədarükçü borcu
    rules.py       #   ← saf qaydalar: R1, R2, R3, R6, R7
    services.py    #   ← tranzaksiyalar, sətir kilidləri
  orders/          # sifariş, xidmət, hissə, tamamlama
    rules.py       #   ← saf qaydalar: R4, R5, R8
    services.py
  payments/        # müştəri ödənişləri, borc, borclular
    rules.py       #   ← saf qaydalar: R9
    services.py    #   ← sifariş sətrini kilidləyir (S15)
  reports/         # aylıq gəlir/mənfəət, top hissələr, ustalar
    rules.py       #   ← saf qaydalar: R10
  core/            # /health, panel, RuleError formatı
  tests/unit/          # bazasız qayda testləri
  tests/integration/   # HTTP + PostgreSQL testləri, test_concurrency.py (S9, S15)
frontend/
  src/pages/       # Login, Panel, Sifarişlər, Sifariş, Müştərilər, Anbar, Alışlar, Tədarükçülər, Ustalar, Müştəri borcları, Hesabatlar
  src/components/charts.tsx  # SVG qrafiklər (sütun, zolaq), tooltip, cədvəl görünüşü
  src/api.ts       # axios, JWT, xəta mesajları ("R1: ...")
docs/              # tələblər, ADR, C4, PDF, təqdimat
.github/           # CI, PR şablonu
docker-compose.yml
```

## Biznes qaydalarının koda uyğunluğu

| Qayda | Qısa | Kod | Test |
|---|---|---|---|
| R1 | Stokdan artıq vermək olmaz | `warehouse/rules.py#plan_fifo` | S1 (unit + API) |
| R2 | FIFO maya dəyəri | `warehouse/rules.py#plan_fifo`, `plan_cost` | S2 |
| R3 | Qaytarma eyni partiyalara | `warehouse/rules.py#plan_return`, `services.py#return_stock` | S3 |
| R4 | Tamamlanmış sifariş kilidlidir, yalnız rəhbər açır | `orders/rules.py#check_editable`, `check_can_reopen` | S4, S5 |
| R5 | Boş sifariş tamamlanmır, endirim ≤ cəm | `orders/rules.py#check_can_complete`, `check_discount` | S6, S7 |
| R6 | Tədarükçü borcu, artıq ödəniş olmaz | `warehouse/rules.py#check_debt_payment` | S8 |
| R7 | İstifadə olunmuş alış ləğv edilmir | `warehouse/rules.py#check_can_cancel_purchase` | S10 |
| R8 | Usta yalnız öz sifarişini görür, xərcləri görmür | `orders/rules.py#can_view_order`, `hide_costs` | S11 |
| R9 | Ödəniş yalnız tamamlanmış sifarişə, ≤ borc; ödənişli sifariş açılmır | `payments/rules.py#check_payment`, `orders/rules.py#check_can_reopen` | S12, S13, S14 |
| R10 | Hesabat: yalnız tamamlanmış sifarişlər, 1–24 ay | `reports/rules.py#check_months`, `monthly` | S16, S17 |
| S9 | Paralel sorğular | `warehouse/services.py#_lock_product` (`SELECT … FOR UPDATE`) + DB CHECK | `tests/integration/test_concurrency.py` |
| S15 | Paralel ödənişlər | `payments/services.py#add_payment` (sifariş sətri `FOR UPDATE`) | `test_s15_two_parallel_payments_never_overpay` |

Qayda pozulanda API belə cavab verir: `{"rule": "R1", "detail": "..."}`. Frontend bunu "R1: ..." kimi göstərir.

## Komanda: kim nəyi yazıb

| Üzv | Hissə | Əsas fayllar | Qaydalar və sənədlər |
|---|---|---|---|
| **Alızadə Alı** (komanda rəhbəri) | Sifarişlər, rollar və giriş, bütün frontend, testlər, CI/CD, demo baza | `orders/*`, `accounts/*`, `frontend/src/*`, `tests/integration/test_api.py`, `.github/workflows/ci.yml`, `core/demo_history.py` | R4, R5, R8 · US-5…US-10 · S4–S7, S11 · README |
| **Əliyev Raul** | Anbar: məhsul, partiya, FIFO, alış, tədarükçü borcu | `warehouse/rules.py`, `warehouse/services.py`, `warehouse/views.py`, `tests/unit/test_warehouse_rules.py` | R1, R2, R3, R6, R7 · S1–S3, S8, S10 · ADR-003 |
| **Quliyev Şahin** | Paralel sorğular, baza, Docker, arxitektura | `tests/integration/test_concurrency.py`, `docker-compose.yml`, `backend/Dockerfile`, `frontend/Dockerfile`, `customers/*` | S9 · ADR-001, ADR-002, ADR-004 · C4 diaqramları |
| **Şahmalıyev Ülvi** | Müştəri ödənişləri və borc | `payments/*`, `tests/unit/test_payment_rules.py`, `frontend/src/pages/DebtsPage.tsx`, sifarişdəki ödəniş paneli | R9 · US-11…US-13 · S12–S15 · ADR-005 (ödəniş) |
| **Əliyev Tural** | Hesabatlar və qrafiklər | `reports/*`, `tests/unit/test_report_rules.py`, `frontend/src/pages/ReportsPage.tsx`, `frontend/src/components/charts.tsx` | R10 · US-14, US-15 · S16, S17 · ADR-005 (hesabat) |

## Komanda və iş qaydası

Əsas budağa birbaşa push qadağandır. Hər dəyişiklik kiçik pull request ilə gedir, bir təsdiq və yaşıl CI tələb olunur. PR şablonunda: nə dəyişdi, niyə, necə test olundu, **hansı hissəni AI yazıb**. Ətraflı: [`docs/team-workflow.md`](docs/team-workflow.md).

## Layihənin mənşəyi

Bu layihə komanda üzvünün real işləyən avtoservis CRM-inin (Servo) ideyası və domen məntiqi əsasında **sıfırdan, kiçildilmiş formada** yazılıb. Real məhsulun kodu və müştəri məlumatları bu repoda yoxdur. Fərqlər: SQLite əvəzinə PostgreSQL, qaydalar saf funksiyalara çıxarılıb, tam maliyyə və usta maaşı modulları çıxarılıb, əvəzində sadə müştəri ödənişləri və hesabat modulu var.
