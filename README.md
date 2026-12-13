# SEU Studios — seustudios.com

Stüdyo ana sayfası ve her uygulamanın kendi sayfası. GitHub Pages ile `main` dalından yayınlanır; `main`'e giren her değişiklik birkaç dakika içinde seustudios.com'da görünür.

## Bir uygulamanın bilgisini güncellemek

Her uygulamanın bütün site içeriği **tek bir dosyada** durur:

| Uygulama | İçerik dosyası | Ekran görüntüleri | Gizlilik sayfası (ayrı repo) |
|---|---|---|---|
| Makas | `content/makas.json` | `makas/img/` | `/makas-privacy/` (bu repoda) |
| AidatCepte | `content/aidatcepte.json` | `aidatcepte/img/` | `madebyseu/aidatcepte-privacy` |
| MetroPlay | `content/metroplay.json` | (sitesi metroplay.web.app) | `madebyseu/metroplay-privacy-policy` |
| Billbye | `content/billbye.json` | `billbye/img/` | `madebyseu/billbye-privacy` |
| AfterRoll | `content/afterroll.json` | `afterroll/img/` | `madebyseu/afterroll-privacy` |
| Karo4 | `content/karo4.json` | `karo4/img/` | `madebyseu/karo4-privacy` |
| Homepapers (eski adıyla CepArşiv) | `content/homepapers.json` | `homepapers/img/` | `madebyseu/homepapers-privacy` (eski `/ceparsiv/` ve `/ceparsiv-privacy/` yolları yönlendirme sayfasıdır) |
| Pocket Worlds | `content/pocketworlds.json` | (henüz yok) | (henüz yok) |

Adımlar:

1. `content/<uygulama>.json` içindeki metni değiştir. Her metin `{"tr": "...", "en": "..."}` şeklindedir; ikisini birlikte güncelle.
   - `card`, `home_status`: ana sayfadaki kart.
   - `line_color`: uygulama hattındaki renk; kartın üst şeridi de bu renkle çizilir. Renk koyu temada çok soluk kalıyorsa isteğe bağlı `card_accent` yaz (kart şeridi bunu kullanır, hat yine `line_color`ı kullanır).
   - `kicker`, `lead`, `status`, `features`, `privacy_facts`, `description`: uygulama sayfası.
   - `play_url`: Google Play'e çıkınca mağaza linkini yaz; sayfaya "Google Play'den indir" düğmesi ve ana sayfa kartına Play linki kendiliğinden eklenir. Yayında değilse `null` bırak.
   - `screenshots`: ekran görüntüsü yolları (en fazla 2 gösterilir), ör. `["img/ana.webp", "img/detay.webp"]`. Görselleri `<uygulama>/img/` klasörüne 540×960 WebP olarak koy. Liste boşsa sayfada uygulamaya özel çizim gösterilir.
   - `privacy_facts`: gizlilik sayfasındaki maddelerin kısa özeti. Gizlilik politikası değişirse bunu da güncelle.
   - `faq` (isteğe bağlı): `[{"q": {...}, "a": {...}}]` listesi; doluysa sayfada gizlilik bölümünden sonra "Sık sorulanlar" bölümü çıkar. Altına küçük bir not için `faq_note`.
2. Sayfaları yeniden üret: `python3 tools/build.py` (yalnızca Python 3, kurulum gerekmez).
3. Değişen `content/`, `<uygulama>/` ve `index.html` dosyalarını commit'le ve `main`'e gönder.

`sitemap.xml` da `build.py` ile üretilir (ana sayfa, uygulama sayfaları, gizlilik sayfaları TR+EN). Gizlilik reposunda ayrıca bir sayfa varsa (örn. kullanım şartları) adresini `content/<uygulama>.json` içindeki `privacy_extra` listesine ekle. `robots.txt` elle yazılmış sabit bir dosyadır.

`<uygulama>/index.html` ve ana sayfadaki `BUILD` işaretleri arasındaki bölümler **elle düzenlenmez**; `tools/build.py` onları her seferinde baştan yazar.

## Yeni uygulama eklemek

1. Var olan bir dosyayı kopyala: `content/<yeni>.json`. `slug`, `name`, `order` (ana sayfadaki sıra), `line_color`, `privacy`, metinler ve renkleri (`theme_color`, `style_vars`) güncelle. Ayrı sayfası olmayacaksa `"has_page": false`.
2. Logoyu `assets/logos/<slug>.svg` olarak ekle.
3. `python3 tools/build.py`.

## Gizlilik politikaları

Gizlilik politikalarının tam metni bu repoda değil, her uygulamanın kendi `<uygulama>-privacy` reposundadır ve `seustudios.com/<uygulama>-privacy/` adresinden yayınlanır (Makas'ınki bu repoda `makas-privacy/`). Politika değişince o repoyu güncelle, burada da `privacy_facts` özetini eşitle.

## Diğer dosyalar

- `index.html`: ana sayfa (TR/EN, açık ve koyu). `BUILD` işaretleri dışındaki kısımlar (giriş, "Nasıl çalışıyoruz", iletişim) elle düzenlenir.
- `assets/`: ortak CSS (`base.css`, `app.css`), sitede barındırılan yazı tipleri (OFL lisanslı), logolar ve `site.js` (dil düğmesi, kaydırınca beliren öğeler).
- `CNAME`: alan adı (seustudios.com). DNS Cloudflare'da, GitHub Pages IP'lerine yönlenir.
