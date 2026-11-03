# mihrinba-feed (özel)

MihriNBA (Yahoo, 14 takım, H2H 9-cat) için tek veri hattı ve onu kullanan üç ürün:

| Ürün | Ne yapar | Kimin için | Nerede |
|---|---|---|---|
| **Lig sitesi** | My team, Matchups (canlı), NBA maçları, League (Standings · Team stats · Transactions · Budgets), Haram, Players; oyuncu kartında Claude's take | 14 takım, eşit | `site/` → açık repo `mihrinba/mihrinba.github.io` → https://mihrinba.github.io |
| **Waiver tavsiyesi** | Günlük bırak/al taslağı | Sadece Underwood | `advisor/` → `reports/` · Claude skill: `mihrinba-waiver-raporu` |
| **Hafta Röntgeni** | Paylaşılabilir haftalık resim | Lig grubu | `site/rontgen/` · Claude skill: `mihrinba-hafta-rontgeni` |

Draft (açık artırma) araçları bu repoda değil: board `ssolak/mihrinba-board`, belgeler claude.ai "Fantasy NBA" projesinde (`claude/01–07`, `arac/`). Sezon sisteminin proje tarafı özeti: `sezon/SISTEM.md`.

```
collectors/   veri toplama: espn.py (takvim, box score, sakatlık, kadro, sahiplik), nba_pos.py, news.py (haber başlıkları),
              career.py / prev_avgs.py (eski sezonlar), dan.py (Dan'in G-Sheet'i, sadece tavsiye), checks.py (Yahoo ↔ ESPN),
              manual.py (Yahoo ekran görüntüsü metni → hafta dosyası), yahoo_feed.py (Yahoo API, onay bekleniyor);
              Claude yorumları: events.py, check_takes.py, take_eval.py, take_export.py, experts.py, lab.py (docs/yorum_sistemi.md)
lib/          core.py (isim eşleştirme, takvim, 9-cat değer, dosya yolları), league_source.py (lig verisi kaynağı)
data/nba/<sezon>/     ESPN/Dan/haber/projeksiyon verisi (hat yazar), Claude yorumları (advice, player_state, player_notes);
              data/nba/players.json, career.json, career_ranks.json ortak
data/league/<sezon>/  settings.json (lig kuralları), rosters.json (güncel kadrolar), source.json + sources/ (haftalık lig verisi) — sezon: data/season.json
advisor/      SADECE Underwood: strategy.json + model → signals → decide/explain → render → reports/
site/         haram.py (hesaplar), template.html (tek sayfa uygulama), build.py → site/out/, rontgen/ (resim), mock.py
qa/           ekran testi (run.py: cihaz × tema × ekran, R kuralları), known.json
tools/        take_tracker.html (Claude yorumlarını izleyen özel claude.ai sayfası)
tests/        pytest
docs/         ayrıntılı belgeler (aşağıda)
```

## Belgeler
- [docs/mimari.md](docs/mimari.md) — **büyük resim**: parçalar, veri akışı, ilkeler, Claude'un rolü, günlük akış, durum nerede saklanır
- [docs/tavsiye.md](docs/tavsiye.md) — tavsiye motorunun gereksinimleri ve karar kuralları (her kural + onu doğuran vaka). **Algoritmayı değiştirmeden önce oku, değiştirince güncelle.**
- [docs/veri.md](docs/veri.md) — veri kaynakları, dosya biçimleri, üç lig kaynağı (yahoo / manual / mock), haftalık iş akışı
- [docs/site.md](docs/site.md) — sitenin ekranları, hesaplar (haram, GP, canlı veri)
- [docs/tasarim.md](docs/tasarim.md) — site kuralları (G / S / R); siteye dokunmadan önce oku
- [docs/claude_yorum.md](docs/claude_yorum.md) — Claude yorumlarının talimatı ve kural sürümü (zamanlanmış görev bunu okur)
- [docs/backlog.md](docs/backlog.md) — özellikler (F) ve sorunlar (K/B), öncelik ve dal
- [docs/hat.md](docs/hat.md) — GitHub Actions, zamanlama, secret'lar, yayın, maliyet
- [docs/gelistirme.md](docs/gelistirme.md) — yerelde çalıştırma, testler, sık yapılan değişiklikler

## Hızlı başlangıç
```bash
pip install requests openpyxl pytest
python3 -m pytest -q                       # testler (~2 sn)
python3 qa/run.py --only android,desk --light --views mu,lg   # hızlı ekran testi (tam koşu: CLAUDE.md)
python3 site/build.py                      # site → site/out/index.html  (LEAGUE_SOURCE=mock ile örnek veri)
python3 advisor/run.py                     # tavsiye → reports/  (ağ gerekir)
python3 lib/league_source.py manual        # lig verisi kaynağını değiştir
```

## Sürümler
Kararlı haller git etiketiyle işaretlenir (`vX.Y`): bu repoda (hat + tavsiye + site kaynağı) ve açık site reposunda (`mihrinba/mihrinba.github.io`, yayınlanan site) aynı numara.
İlk sürüm: **1.0** (28 Ekim 2026). Hattın otomatik `hat:` commit'leri sürüm sayılmaz.
