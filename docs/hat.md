# Hat (GitHub Actions)

| Workflow | Ne zaman | Ne yapar |
|---|---|---|
| `hat.yml` "Günlük hat" | Sabah zamanlaması yok (K598, 23 Kas: GitHub ~8 saat geç çalıştırıyordu): sabah verisini şef ister, gece maçları bitince (`tools/akis.py karar`) + 10:30 UTC (waiver sonrası) + 16:20 UTC (maç öncesi sakatlıklar, akşam Claude yorumundan önce); elle; sadece `data/run_request.txt` push'u (kod / kadro push'u hattı çalıştırmaz — Actions dakikası). `timeout-minutes: 10` | `nba_pos.py` → `news.py` → `prev_avgs.py` → `career.py` → `advisor/run.py` (ESPN, Dan → tavsiye) → `events.py` → `take_scorecard.py` → `take_export.py` → `collectors/checks.py` → `site/build.py` → `data/` + `reports/` commit → siteyi `mihrinba/mihrinba.github.io`'ya kopyala (`.prod-paused` yoksa) → `dev.yml`'i başlat. Tavsiye ve site dışındaki adımlar `continue-on-error`: biri çökerse hat sürer |
| `dev.yml` "Test sitesi (dev)" | `dev` dalına push + her hattın sonunda | Dev dalının site kodu + main'in verisi → `ssolak/mihrinba-dev` (aşağıda) |
| `tests.yml` | Elle ya da PR (her commit öncesi yerelde koşar) | `pytest` |
| `qa.yml` | Elle | Ekran testi (`qa/run.py`; normalde yerelde) |
| `yahoo_pages.yml` "Yahoo sayfaları" | 04:45, 09:25, 15:50 UTC (hat saatlerinden önce) + haftalık kilit için Pzt 18:20 / 20:20 / 22:20 ve Salı 00:10 / 00:40 UTC; elle. `timeout-minutes: 6`, ~1,5 dk | `collectors/yahoo_pages.py`: Yahoo'nun herkese açık lig sayfalarını girişsiz okur (Transactions, FAB teklifleri, Starting Rosters) → `transactions.json`, `rosters.json`, Salı'dan sonra `weeks/W<N>.json`; sonuç `sources/yahoo_pages.json`. Hattı yalnız yeni haftanın lineup'ı ilk yazıldığında bir kez başlatır (haftada 1); engel / bayat sayfa → yazmaz, kırmızı |
| `feed.yml` | Kapalı (Yahoo onayı bekleniyor); `data/yahoo_test.txt` push'u debug çalıştırır | Yahoo API'den lig verisi |
| `auth.yml` | Elle, tek seferlik | Yahoo OAuth: kod → şifreli token (`auth/token.enc`, anahtar `FEED_KEY`) |

## Secret'lar / değişkenler
- `SITE_TOKEN` — `mihrinba/mihrinba.github.io` (canlı site) için; `DEV_TOKEN` — `ssolak/mihrinba-dev` (dev sitesi) için. İkisi de *Contents: read & write* yetkili fine-grained token (site yayını).
- `YAHOO_CLIENT_ID` (var ya da secret), `YAHOO_CLIENT_SECRET`, `FEED_KEY` — Yahoo.
Secret'lar sohbete yazılmaz; doğrudan GitHub ayarlarına girilir.

## Elle tetikleme
`data/run_request.txt` dosyasına şu anki zamanı yaz, commit, push. `gh run list -L1` ile bitişini bekle.
Hata: `gh api repos/mihrinba/feed/check-runs/<job_id>/annotations`.

## Maliyet
**6 Kas 2026 (Serhat; bilinen sınır K177, kota kalkınca geri alınır):** Kasım'ın ilk 6 gününde ~570 dk (ayda ~2.800, hak 2.000): yorum push'larıyla günde ~12 hat; her birinde haber adımı ~100 sn ve ardından dev sitesi yeniden kuruluyordu. Şimdi: haberler son 60 dk'da çekildiyse atlanır (`NEWS_MIN_AGE_MIN`, elle çalıştırmada 0), dev sitesi sadece zamanlanmış / elle çalışmalarda yeniden kurulur. Hedef ayda ~1.700 dk.

Özel repo Actions dakikası harcar (ücretsiz: ayda ~2.000 dk; her iş en az 1 dk sayılır). Bir hat çalışması ~1–2 dk, günde 6 + yorum push'larındaki `run_request` → ayda ~250 dk; dev sitesi her hattan sonra +1 dk → toplam ~400 dk/ay. Ekim 2026'da kota doldu (ekran testi push başına 10 dk, main'e her push hat + test): bu yüzden push tetikleyicileri kaldırıldı. ESPN istekleri ücretsiz; maç başına
özet bir kez + ertesi gün bir kez. Canlı veriyi ziyaretçinin tarayıcısı çeker (Actions harcamaz).

## Dev / prod
- `hat.yml` (main) canlı siteyi depo köküne yayınlar; `dev/` klasörüne dokunmaz.
- `dev.yml`: `dev` dalına push'ta ve her hat çalışmasının sonunda (hat.yml son adımı `gh workflow run dev.yml`; workflow_run tetiklemesi çalışmıyordu), dev dalının site koduyla main'in güncel verisini birleştirip
  ayrı açık repo `ssolak/mihrinba-dev`'e yayınlar → https://ssolak.github.io/mihrinba-dev/ (DEV etiketli).
- `qa.yml`: sadece elle (workflow_dispatch); ekran testi normalde yerelde koşar (CLAUDE.md).
- Canlıya alma: dev → main birleştirme ("proda aktar", CLAUDE.md).
