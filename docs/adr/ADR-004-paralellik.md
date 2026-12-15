# ADR-004: Eyni anda gələn sorğular: sətir kilidi + DB məhdudiyyəti

**Status:** Qəbul olunub

## Kontekst
İki usta son hissəni eyni saniyədə sifarişə yaza bilər (S9). Kilid olmasa, hər iki sorğu "stok = 1" oxuyur, hər ikisi götürür və stok **mənfi** olur.

## Qərar
İki müdafiə xətti:

1. **Pessimist kilid:** `take_stock()` əvvəlcə məhsul sətrini `SELECT … FOR UPDATE` ilə kilidləyir, sonra partiyaları da kilidləyib oxuyur. İkinci tranzaksiya birincinin bitməsini gözləyir, sonra stok = 0 görür və `R1` alır. Sifariş sətri də `select_for_update()` ilə kilidlənir ki, bir sifarişin iki dəyişikliyi qarışmasın.
2. **Baza məhdudiyyətləri:** `remaining_quantity` müsbət tam ədəddir (PostgreSQL CHECK ≥ 0) və `remaining_quantity ≤ quantity`; alışda `0 ≤ paid_amount ≤ total`. Kodda səhv olsa belə, baza mənfi stoku və ya artıq ödənişi qəbul etmir.

## Yoxlama
`tests/integration/test_concurrency.py` iki (və altı) thread-i `threading.Barrier` ilə eyni anda başladır, hər biri öz DB bağlantısı ilə. Nəticə: dəqiq bir uğur, qalanları `R1`, stok 0.
Biz kilidi müvəqqəti söndürüb testi işlətdik: test **düşdü** (baza CHECK xətası verdi). Deməli test həqiqətən kilidi yoxlayır, kilid isə lazımdır.

## Alternativlər
- **Optimist kilid (versiya sahəsi):** toqquşmada sorğunu təkrarlamaq lazımdır, kod mürəkkəbləşir.
- **Yalnız atomik `UPDATE … WHERE remaining >= n`:** bir partiya üçün işləyir, amma FIFO bir neçə partiyaya bölünəndə bütöv əməliyyatı qorumur.

## Nəticələr
- ✅ Stok heç vaxt mənfi olmur, S9 testlə sübut olunur.
- ➖ Eyni məhsula gələn sorğular növbə ilə işləyir (kiçik servis üçün problem deyil).
