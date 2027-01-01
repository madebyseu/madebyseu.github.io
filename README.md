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
| Woven Roads | `content/wovenroads.json` | `wovenroads/img/` (yatay) | `/wovenroads-privacy/` (`madebyseu/wovenroads-privacy`) |
| Jiggle Tower | `content/jiggletower.json` | `jiggletower/img/` | `madebyseu/jiggletower-privacy` |
| Steady Crane | `content/steadycrane.json` | `steadycrane/img/` | `madebyseu/steadycrane-privacy` |
| Mahalloria | `content/mahalloria.json` | `mahalloria/img/` | `madebyseu/mahalloria-privacy` |

Adımlar:

1. `content/<uygulama>.json` içindeki metni değiştir. Her metin `{"tr": "...", "en": "..."}` şeklindedir; ikisini birlikte güncelle.
   - `card`, `home_status`: ana sayfadaki kart.
   - `line_color`: uygulama hattındaki renk; kartın üst şeridi de bu renkle çizilir. Renk koyu temada çok soluk kalıyorsa isteğe bağlı `card_accent` yaz (kart şeridi bunu kullanır, hat yine `line_color`ı kullanır).
   - `kicker`, `lead`, `status`, `features`, `privacy_facts`, `description`: uygulama sayfası.
   - `play_url`: Google Play'e çıkınca mağaza linkini yaz; sayfaya "Google Play'den indir" düğmesi ve ana sayfa kartına Play linki kendiliğinden eklenir. Yayında değilse `null` bırak.
   - `in_development` (isteğe bağlı): `true` ise uygulama ana sayfada "Yakında" bölümünde durur ve "Kapalı teste katıl" düğmesi çıkmaz. Google Play'e çıkınca satırı sil.
   - `screenshots`: ekran görüntüsü yolları (en fazla 2 gösterilir), ör. `["img/ana.webp", "img/detay.webp"]`; ekranlar dile göre değişiyorsa `{"tr": [...], "en": [...]}`. Görselleri `<uygulama>/img/` klasörüne WebP olarak koy; oran 540×960 değilse `screenshot_size: [genişlik, yükseklik]` yaz. Liste boşsa sayfada uygulamaya özel çizim gösterilir.
   - `privacy_facts`: gizlilik sayfasındaki maddelerin kısa özeti. Gizlilik politikası değişirse bunu da güncelle.
   - `faq` (isteğe bağlı): `[{"q": {...}, "a": {...}}]` listesi; doluysa sayfada gizlilik bölümünden sonra "Sık sorulanlar" bölümü çıkar. Altına küçük bir not için `faq_note`.
2. Sayfaları yeniden üret: `python3 tools/build.py` (yalnızca Python 3, kurulum gerekmez). Türkçe sayfalar kökte (`/`, `/makas/`), İngilizce sayfalar `/en/` altında (`/en/`, `/en/makas/`) üretilir.
3. Değişen `content/`, `<uygulama>/`, `en/`, `index.html` ve `sitemap.xml` dosyalarını commit'le ve `main`'e gönder.

`sitemap.xml` da `build.py` ile üretilir (TR ve EN sayfalar `hreflang` karşılıklarıyla, son değişiklik tarihi git'ten). Yasal sayfalar (gizlilik, KVKK, koşullar) sitemap'e yazılmaz; geliştiricinin adının yazdığı sayfalar kendi depolarında `noindex` etiketi taşır ve aramada çıkmaz. Gizlilik reposunda ayrıca bir sayfa varsa (örn. kullanım şartları) adresini `content/<uygulama>.json` içindeki `privacy_extra` listesine ekle. Şartlar sayfası bu repoda kendi adresindeyse (örn. `/makas-terms/`) adresi `terms` alanına yazılır; bağlantısı oradan üretilir. `robots.txt` elle yazılmış sabit bir dosyadır.

`<uygulama>/index.html` ve ana sayfadaki `BUILD` işaretleri arasındaki bölümler **elle düzenlenmez**; `tools/build.py` onları her seferinde baştan yazar.

## Yeni uygulama eklemek

1. Var olan bir dosyayı kopyala: `content/<yeni>.json`. `slug`, `name`, `order` (ana sayfadaki sıra), `line_color`, `privacy`, metinler ve renkleri (`theme_color`, `style_vars`) güncelle. Ayrı sayfası olmayacaksa `"has_page": false`.
2. Logoyu `assets/logos/<slug>.svg` (ya da `.png`) olarak ekle.
3. `python3 tools/build.py`, sonra paylaşım görseli için `python3 tools/make_og.py` (`assets/og/<slug>.png`).

## Gizlilik politikaları

Gizlilik politikalarının tam metni bu repoda değil, her uygulamanın kendi `<uygulama>-privacy` reposundadır ve `seustudios.com/<uygulama>-privacy/` adresinden yayınlanır (Makas'ınki bu repoda `makas-privacy/`). Politika değişince o repoyu güncelle, burada da `privacy_facts` özetini eşitle.

## Stüdyo metinleri ve ana sayfa

Ana sayfa artık **tamamen üretilir**: `content/_site.json` (başlık, giriş, "Nasıl yapıyoruz", iletişim, kapalı test e-posta düğmesi, dil çubuğu) + uygulama dosyaları. `index.html` ve `en/index.html` elle düzenlenmez. `_site.json`'daki `test_signup: true` kapalı testteki uygulamaların sayfasına "Kapalı teste katıl" (e-posta) düğmesi koyar; istemezsen `false` yap.

## Diğer dosyalar

- `assets/`: `base.css` (ortak), `home.css` (ana sayfa, "hat haritası"), `app.css` (uygulama sayfaları), `site.js` (dil tercihi, hat çizimi), `fonts/` (OFL), `logos/`, `og/` (paylaşım görselleri; `tools/make_og.py` üretir, `og.png` yedektir).
- `assets/badges/google-play-tr.svg|png` ve `google-play-en.svg|png`: resmî Google Play rozetleri. Google'dan indirip bu adlarla koyarsan `build.py` düz yazı düğmesi yerine rozeti kullanır.
- `CNAME`: alan adı (seustudios.com). DNS Cloudflare'da, GitHub Pages IP'lerine yönlenir. Search Console doğrulaması için Cloudflare'daki TXT kaydını silme.
