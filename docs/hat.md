# Hat (GitHub Actions)

| Workflow | Ne zaman | Ne yapar |
|---|---|---|
| `hat.yml` "Günlük hat" | Sabah 05:10–06:30 UTC (09:00 waiver'ından önce, 4 deneme) + 10:30 UTC (waiver sonrası); kod/veri push'u; `data/run_request.txt` | `advisor/run.py` (ESPN, Dan → tavsiye) → `site/build.py` → commit → siteyi `ssolak/mihrinba`'ya kopyala |
| `tests.yml` | Kod değişince (push / PR) | `pytest` |
| `feed.yml` | Kapalı (Yahoo onayı bekleniyor); `data/yahoo_test.txt` push'u debug çalıştırır | Yahoo API'den lig verisi |
| `auth.yml` | Elle, tek seferlik | Yahoo OAuth: kod → şifreli token (`auth/token.enc`, anahtar `FEED_KEY`) |

## Secret'lar / değişkenler
- `SITE_TOKEN` — sadece `ssolak/mihrinba` için *Contents: read & write* yetkili fine-grained token (site yayını).
- `YAHOO_CLIENT_ID` (var ya da secret), `YAHOO_CLIENT_SECRET`, `FEED_KEY` — Yahoo.
Secret'lar sohbete yazılmaz; doğrudan GitHub ayarlarına girilir.

## Elle tetikleme
`data/run_request.txt` dosyasına şu anki zamanı yaz, commit, push. `gh run list -L1` ile bitişini bekle.
Hata: `gh api repos/ssolak/mihrinba-feed/check-runs/<job_id>/annotations`.

## Maliyet
Özel repo Actions dakikası harcar: bir hat çalışması ~30 sn, günde ~5 çalışma. ESPN istekleri ücretsiz; maç başına
özet bir kez + ertesi gün bir kez. Canlı veriyi ziyaretçinin tarayıcısı çeker (Actions harcamaz).
