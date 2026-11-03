# Geliştirme

## Kurulum ve testler
```bash
pip install requests openpyxl pytest
python3 -m pytest -q
```
| Test | Kapsam |
|---|---|
| `tests/test_haram.py` | kategori karşılaştırma (TO ters), herkesle eşleşme, 9 kategori toplamı, sezon puanı (berabere yarım) |
| `tests/test_league_source.py` | kaynak seçimi, hafta dosyalarının biçimi (eşleşmeler, ilk 10) |
| `tests/test_manual.py` | ekran görüntüsü metni ayrıştırma, kısa isim çözme, gerçek W1 metni hatasız |
| `tests/test_site_build.py` | site üretimi (mock), sayfa veri alanları, şablondaki JS sözdizimi (`node --check`), kısa adlar |
| `tests/test_advisor.py`, `tests/test_checks.py` | tavsiye motoru ve rapor kontrolleri (`advisor/checks.py`) |
| `tests/test_events.py` | Claude yorum olayları (`collectors/events.py`: olay seçimi, şablon not) |
| `tests/test_players.py` | oyuncu adları veritabanı (`data/nba/players.json`) |

Ekran testi: `python3 qa/run.py` (cihaz × tema × ekran, `docs/tasarim.md`'deki R kuralları; rapor `qa/out/report.md`).
Siteye dokunan her değişiklikte `--before HEAD --scope <ekranlar>` ile (CLAUDE.md).

## Siteyi yerelde görmek
```bash
LEAGUE_SOURCE=mock python3 site/build.py      # 5 haftalık örnek veri
DEMO_LIVE=1 python3 site/build.py             # "canlı" görünümü dünkü box score'larla taklit et
cd site/out && python3 -m http.server 8765    # http://localhost:8765
```
Ekran görüntüsü için Playwright (Chromium hazırsa `playwright install` gerekmez); cihaz boyutları `qa/run.py → DEVICES`.

## Sık değişiklikler
- **Yeni tavsiye sinyali**: `advisor/signals/x.py` içinde `compute(ctx)` → `signals/__init__.py` REGISTRY.
- **Strateji (punt, ağırlıklar)**: `advisor/strategy.json` — site bunu okumaz.
- **Kısa takım adı**: `data/league/<sezon>/settings.json` → `short_names`.
- **Kadro değişikliği**: `data/league/<sezon>/rosters.json` (+ `updated`) ve `transactions.json`. Kilitli haftalık lineup'lara dokunma.
- **Kaynak değiştirme**: `python3 lib/league_source.py yahoo|manual|mock`.

## Kurallar
- Tavsiye algoritmasında bir kural değişince `docs/tavsiye.md`'ye tarih + vaka + neden ekle; eski bir kuralla çelişiyorsa önce oradaki gerekçeyi oku.
- `site/` 14 takıma eşittir: `advisor/` ve `strategy.json`'u okumaz, Underwood'a özel bilgi göstermez.
- Yahoo entegrasyonuna (`yahoo_feed.py`, `feed.yml`, `auth.yml`) Serhat istemeden dokunulmaz.
- Şablondaki süren hafta hesabı (`weekTable`, `cmp`, `val`) `site/haram.py` ile aynı kalmalı.
- Bir ekran değişince o sekmenin yardım metni de (`template.html → HELP`, `TAKEH`) güncellenir.
- Claude yorum talimatı değişince `docs/claude_yorum.md`'deki kural sürümü 1 artar (pilot set yeniden yazılır).
