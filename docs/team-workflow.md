# Komanda iş qaydası

## 1. Repozitoriya ayarları (bir dəfə, repo sahibi edir)

1. **Settings → Collaborators:** bütün komanda üzvlərini və müəllimi əlavə edin.
2. **Settings → Branches → Add branch protection rule** (`main` üçün):
   - ✅ Require a pull request before merging → **1 approval**
   - ✅ Require status checks to pass → `Backend …`, `Frontend …`, `Semgrep`, `Docker build + Trivy scan`
   - ✅ Do not allow bypassing the above settings
3. Hər üzv öz kompüterində: `pip install pre-commit && pre-commit install`.

## 2. Gündəlik iş

```bash
git checkout main && git pull
git checkout -b feature/us-6-hisse-qaytarma     # budaq adı: feature/…, fix/…, docs/…
# … kod + test …
pre-commit run --all-files
git commit -m "orders: hissə qaytarılanda eyni partiyaya düşür (R3)"
git push -u origin feature/us-6-hisse-qaytarma
```

GitHub-da PR açın. Şablonu doldurun, **AI-ın yazdığı hissəni mütləq qeyd edin**.

**Qaydalar:**
- Bir PR = bir iş (bir user story, bir qayda, bir düzəliş). 400 sətirdən böyük PR-ı bölün.
- Yeni qayda → əvvəl test (`tests/unit/`), sonra kod.
- PR-ı yazan özü merge etmir; təsdiq verən başqa üzvdür.
- CI qırmızıdırsa merge yoxdur. Testi söndürmək və ya silmək olmaz.

## 3. Kod icmalı (review) yoxlama siyahısı

- [ ] Modul sərhədi pozulmayıb: `orders` anbara yalnız `warehouse.services` ilə toxunur.
- [ ] Biznes qaydası `rules.py`-dadır (saf funksiya), view-da deyil.
- [ ] Stoku dəyişən kod `@transaction.atomic` içindədir və kilid alır.
- [ ] Ustaya xərc sahəsi getmir (R8).
- [ ] Testlər qaydanı və ssenarini (S…) adında göstərir.

## 4. İş bölgüsü: kim nəyi yazıb

Hər üzv öz hissəsinin kodunu, testlərini və sənədini yazıb və müdafiədə onu izah edir.

| Üzv | Hissə | Əsas fayllar | Qaydalar və sənədlər |
|---|---|---|---|
| **Alızadə Alı** (komanda rəhbəri) | Sifarişlər, rollar və giriş, bütün frontend, testlər, CI/CD, demo baza | `orders/*`, `accounts/*`, `frontend/src/*`, `tests/integration/test_api.py`, `.github/workflows/ci.yml`, `core/demo_history.py` | R4, R5, R8 · US-5…US-10 · S4–S7, S11 · README |
| **Əliyev Raul** | Anbar: məhsul, partiya, FIFO, alış, tədarükçü borcu | `warehouse/rules.py`, `warehouse/services.py`, `warehouse/views.py`, `tests/unit/test_warehouse_rules.py` | R1, R2, R3, R6, R7 · S1–S3, S8, S10 · ADR-003 |
| **Quliyev Şahin** | Paralel sorğular, baza, Docker, arxitektura | `tests/integration/test_concurrency.py`, `docker-compose.yml`, `backend/Dockerfile`, `frontend/Dockerfile`, `customers/*` | S9 · ADR-001, ADR-002, ADR-004 · C4 diaqramları |
| **Fətəliyev Sakif** | Müştəri ödənişləri və borc | `payments/*`, `tests/unit/test_payment_rules.py`, `frontend/src/pages/DebtsPage.tsx`, sifarişdəki ödəniş paneli | R9 · US-11…US-13 · S12–S15 · ADR-005 (ödəniş) |
| **Əliyev Tural** | Hesabatlar və qrafiklər | `reports/*`, `tests/unit/test_report_rules.py`, `frontend/src/pages/ReportsPage.tsx`, `frontend/src/components/charts.tsx` | R10 · US-14, US-15 · S16, S17 · ADR-005 (hesabat) |

Çıxışı Alızadə Alı tək edir, mətni: [`cixis-metni.md`](cixis-metni.md).

## 5. Növbəti işlər üçün nümunə issue-lar

- `warehouse`: inventarizasiya (sayım) — fərq FIFO ilə silinir və ya yeni partiya kimi yazılır.
- `frontend`: sifarişin çap variantı (PDF).
- `reports`: hesabatı Excel (CSV) faylı kimi yükləmək.
- `payments`: ödənişi geri qaytarma (refund) — yalnız admin, səbəb yazılmaqla.

Hər üzvün müdafiəyə hazırlıq vərəqi (faylları, qaydaları, testləri, gözlənilən suallar): [`docs/bolmeler/`](bolmeler/).
