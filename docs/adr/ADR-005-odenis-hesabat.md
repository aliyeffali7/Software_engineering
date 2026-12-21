# ADR-005: Müştəri ödənişləri və hesabatlar ayrı modullardır, hesabat saxlanılmır, hər dəfə hesablanır

**Status:** Qəbul olunub

## Kontekst
Komanda 5 nəfərə çatdı və sistemə iki yeni ehtiyac əlavə olundu:
1. Müştəri sifarişi hissə-hissə ödəyə bilər. Kimin nə qədər borclu olduğu görünməlidir (R9).
2. Rəhbər ay-ay gəliri, mənfəəti, ən çox satılan hissələri və ustaların işini görmək istəyir (R10).

Hər iki ehtiyac sifarişlərin məlumatına baxır, amma sifarişin özünü dəyişmir.

## Qərar
- **İki yeni modul:** `payments` və `reports`. Hər birinin öz `rules.py` (saf qaydalar), `services.py` və API-si var. Hər modulun bir sahibi var.
- **`payments`** öz cədvəlini saxlayır: `CustomerPayment` (sifariş, məbləğ, üsul, kim qəbul edib, nə vaxt). Borc saxlanılmır, hər dəfə hesablanır: borc = sifarişin yekunu − ödənişlərin cəmi. Beləcə borc heç vaxt sifarişlə "ayrışmır".
- Ödəniş yazanda sifariş sətri `SELECT … FOR UPDATE` ilə kilidlənir: iki kassir eyni borcu iki dəfə ala bilməz (S15). Bazada `amount > 0` CHECK var.
- `orders` modulu `payments`-i import etmir. Yenidən açmaq qaydası ödənişlərə Django-nun əks əlaqəsi (`order.payments`) ilə baxır. Ödəniş vəziyyətinin özü `payments/rules.py`-dadır.
- **`reports`** öz cədvəli olmayan, yalnız oxuyan moduldur. Hər sorğuda tamamlanmış sifarişləri oxuyur və `reports/rules.py` ilə ay-ay toplayır. Gəlir və mənfəət sifariş modulunun öz `order_totals()` funksiyası ilə hesablanır, yəni paneldə, sifarişdə və hesabatda rəqəmlər eynidir.

## Alternativlər
- **Ödənişi `Order` cədvəlinə sahə kimi yazmaq (`paid_amount`):** sadədir, amma kim, nə vaxt, hansı üsulla ödədiyi itir və hissə-hissə ödəniş tarixçəsi qalmır.
- **Hesabatı hazır cədvəldə saxlamaq (gecə yenilənən):** böyük həcmdə sürətlidir, amma sifariş yenidən açılıb dəyişəndə köhnə rəqəmlər qalır. Bizim həcmdə (yüzlərlə sifariş) hər dəfə hesablamaq 100 ms-dən azdır.
- **Hazır qrafik kitabxanası (Chart.js, Recharts):** daha çox imkan verir, amma frontend-ə böyük asılılıq əlavə edir. İki sadə qrafik üçün kiçik SVG komponenti yazdıq (`frontend/src/components/charts.tsx`).

## Nəticələr
- ✅ Borc həmişə sifarişin cari yekunu ilə uyğundur.
- ✅ Hesabat, panel və sifariş eyni funksiya ilə hesablanır: rəqəmlər bir-birini təkrarlayır.
- ✅ Yeni modulların qaydaları bazasız unit testlərlə yoxlanır (`test_payment_rules.py`, `test_report_rules.py`).
- ➖ Sifariş sayı on minlərlə olsa, hesabatı hazır cədvəldə saxlamağa keçmək lazım olacaq.
