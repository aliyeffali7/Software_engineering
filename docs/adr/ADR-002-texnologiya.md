# ADR-002: Texnologiya seçimi (Django + DRF, PostgreSQL, React)

**Status:** Qəbul olunub

## Kontekst
Dil sərbəstdir. API tez qurulmalı, admin paneli faydalıdır, eyni anda gələn sorğular (S9) real bazada test olunmalıdır.

## Qərar
- **Backend:** Python 3.12, Django 5 + Django REST Framework. Səbəb: ORM, miqrasiyalar, admin panel hazırdır; `select_for_update()` birbaşa dəstəklənir. Sənədləşmə: drf-spectacular (OpenAPI, `/docs`).
- **Verilənlər bazası:** PostgreSQL 16. Səbəb: sətir kilidləri (`SELECT … FOR UPDATE`) və CHECK məhdudiyyətləri etibarlı işləyir.
- **Frontend:** React 18 + TypeScript + Vite. Sadə CSS, əlavə UI kitabxanası yoxdur.
- **Giriş:** JWT (djangorestframework-simplejwt), e-poçt + şifrə.
- **Testlər:** pytest + pytest-django (backend), Vitest + Testing Library (frontend).
- **Keyfiyyət:** ruff (lint + format), ESLint, pre-commit, GitHub Actions, Semgrep, Trivy.

## Alternativlər
- **SQLite:** sadədir, amma bütün faylı kilidləyir; sətir səviyyəli kilid yoxdur, S9-u real şəkildə test etmək olmur. (İlkin Servo layihəsi SQLite işlədirdi, bu layihədə PostgreSQL-ə keçdik.)
- **FastAPI:** sürətlidir, amma ORM, miqrasiya və admin paneli ayrıca qurmaq lazımdır.
- **Node.js/Express + Prisma:** mümkündür, amma komanda Python-u daha yaxşı bilir.

## Nəticələr
- ✅ S9 real PostgreSQL-də test olunur (CI-da `postgres` servisi).
- ➖ Lokal işləmək üçün PostgreSQL və ya Docker lazımdır. `docker compose up` bunu həll edir.
