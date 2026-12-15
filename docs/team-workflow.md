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

## 4. İş bölgüsü (təklif)

Hər üzv öz sahəsinin kodunu, testlərini və sənədini müdafiədə izah edir.

| Üzv | Sahə | Fayllar | Müdafiədə izah edir |
|---|---|---|---|
| Üzv 1 | Anbar və FIFO | `warehouse/rules.py`, `warehouse/services.py`, `tests/unit/test_warehouse_rules.py` | R1, R2, R3, R6, R7, ADR-003 |
| Üzv 2 | Sifarişlər və rollar | `orders/*`, `accounts/*`, `tests/unit/test_order_rules.py` | R4, R5, R8, US-5…US-9 |
| Üzv 3 | Paralellik, baza, infra | `test_concurrency.py`, `docker-compose.yml`, `Dockerfile`-lar, `.github/workflows/ci.yml` | S9, ADR-002, ADR-004, CI |
| Üzv 4 | Frontend və sənədlər | `frontend/src/*`, `docs/*`, təqdimat | US-10, C4, demo |

Komanda 3 nəfərdirsə, Üzv 4-ün işi Üzv 2 və Üzv 3 arasında bölünür.

## 5. Növbəti işlər üçün nümunə issue-lar

- `orders`: sifariş üçün müştəri ödənişləri və borc (debitor).
- `warehouse`: inventarizasiya (sayım) — fərq FIFO ilə silinir və ya yeni partiya kimi yazılır.
- `frontend`: sifarişin çap variantı (PDF).
- `core`: aylıq hesabat (gəlir, maya, mənfəət, ən çox satılan hissələr).
