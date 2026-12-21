# ADR-001: Modul monolit arxitekturası

**Status:** Qəbul olunub

## Kontekst
Komanda kiçikdir, müddət bir semestrdir. Anbar, sifariş və tədarükçü borcu eyni məlumatlara baxır: hissə sifarişə yazılanda anbar, maya dəyəri və sifarişin hesabı **eyni anda** dəyişməlidir.

## Qərar
Bir Django layihəsi, içində ayrı modullar (Django app-ları):

| Modul | Məsuliyyət |
|---|---|
| `accounts` | İstifadəçi, rollar (Rəhbər / Usta), giriş (JWT) |
| `customers` | Müştərilər və maşınları |
| `warehouse` | Məhsullar, partiyalar, alışlar, ledger, tədarükçü borcu |
| `orders` | Sifarişlər, xidmətlər, hissə sətirləri, tamamlanma |
| `payments` | Müştəri ödənişləri, sifariş borcu, borclular siyahısı (ADR-005) |
| `reports` | Aylıq gəlir/mənfəət, ən çox satılan hissələr, ustalar (ADR-005) |
| `core` | `/health`, panel, ümumi xəta formatı |

**Sərhəd qaydası:** modul başqa modulun cədvəlinə birbaşa yazmır. `orders` anbara yalnız `warehouse.services.take_stock()` və `return_stock()` vasitəsilə toxunur. `StockMovement.order_product_id` xarici açar (FK) deyil, adi rəqəmdir: anbar modulu sifariş cədvəllərini tanımır.

## Alternativlər
- **Mikroservislər:** anbar və sifariş ayrı servis olsa, "hissəni götür + sifarişə yaz" əməliyyatı paylanmış tranzaksiya tələb edər. Bu müddətə görə çox mürəkkəbdir.
- **Modulsuz tək blok:** tez başlayır, amma qaydalar qarışır və test etmək çətinləşir.

## Nəticələr
- ✅ "Anbardan çıxar + sifariş sətrini yaz" bir DB tranzaksiyasıdır: ya hamısı olur, ya heç biri (S1, S9).
- ✅ Bir backend konteyneri, sadə deploy.
- ➖ Modul sərhədlərinə komanda özü nəzarət edir (kod icmalı, PR).
