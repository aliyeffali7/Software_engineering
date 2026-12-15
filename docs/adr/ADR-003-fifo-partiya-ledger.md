# ADR-003: Anbar partiyalarla (FIFO) və dəyişməz ledger ilə saxlanılır

**Status:** Qəbul olunub

## Kontekst
Eyni hissə fərqli vaxtlarda fərqli qiymətə alınır. Məhsulda tək "alış qiyməti" sahəsi saxlasaq, mənfəət səhv çıxır: köhnə ucuz mal satılanda yeni bahalı qiymət yazılır. Hissə qaytarılanda da hansı qiymətlə qayıtdığını bilməliyik.

## Qərar
1. Hər alış sətri bir **`ProductBatch`** yaradır: `unit_cost`, `quantity`, `remaining_quantity`.
2. Çıxış **ən köhnə partiyadan** başlayır (FIFO, R2). Sətrin maya dəyəri partiyalardan hesablanır və `OrderProduct.cost_total`-da saxlanılır.
3. Hər stok dəyişikliyi **`StockMovement`** cədvəlinə yazılır (bir partiya = bir sətir, işarəli say). Bu cədvəl heç vaxt dəyişdirilmir və silinmir.
4. Qaytarmada (R3) ledger-dən "bu sifariş sətri hansı partiyadan neçə götürüb" hesablanır və hissələr **eyni partiyalara** qayıdır.
5. `Product.stock_quantity` həmişə partiya qalıqlarının cəminə bərabərdir. Bunu yalnız `warehouse/services.py` dəyişir, hər dəfə bir tranzaksiyada.
6. **Qaydalar saf funksiyalardır** (`warehouse/rules.py`, `orders/rules.py`): bazaya toxunmur, unit testlərlə bazasız yoxlanır.

## Alternativlər
- **Orta çəkili qiymət:** sadədir, amma qaytarmada və alışın ləğvində (R7) hesab mürəkkəbləşir, real partiya izlənmir.
- **LIFO:** mühasibat baxımından az istifadə olunur, köhnə mal anbarda "unudulur".

## Nəticələr
- ✅ Mənfəət real alış qiymətinə görə hesablanır.
- ✅ Ledger audit imkanı verir: hər ədədin hara getdiyi görünür.
- ✅ Alışın ləğvi sadə yoxlanır: partiyada qalan = gələn (R7).
- ➖ Cədvəl sayı çoxdur; stoku dəyişən hər kod `services.py`-dan keçməlidir.
