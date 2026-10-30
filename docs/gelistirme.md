# Geliştirme

## Kurulum ve testler
```bash
pip install requests openpyxl pytest
python3 -m pytest -q tests
```
| Test | Kapsam |
|---|---|
| `tests/test_haram.py` | kategori karşılaştırma (TO ters), herkesle eşleşme, 9 kategori toplamı, sezon puanı (berabere yarım) |
| `tests/test_league_source.py` | kaynak seçimi, hafta dosyalarının biçimi (eşleşmeler, ilk 10) |
| `tests/test_manual.py` | ekran görüntüsü metni ayrıştırma, kısa isim çözme, gerçek W1 metni hatasız |
| `tests/test_site_build.py` | site üretimi (mock), sayfa veri alanları, şablondaki JS sözdizimi (`node --check`), kısa adlar |

## Siteyi yerelde görmek
```bash
LEAGUE_SOURCE=mock python3 site/build.py      # 5 haftalık örnek veri
DEMO_LIVE=1 python3 site/build.py             # "canlı" görünümü dünkü box score'larla taklit et
cd site/out && python3 -m http.server 8765    # http://localhost:8765
```
Ekran görüntüsü için Playwright (Chromium hazırsa `playwright install` gerekmez), telefon boyutu 390×750.

## Sık değişiklikler
- **Yeni tavsiye sinyali**: `advisor/signals/x.py` içinde `compute(ctx)` → `signals/__init__.py` REGISTRY.
- **Strateji (punt, ağırlıklar)**: `advisor/strategy.json` — site bunu okumaz.
- **Kısa takım adı**: `data/league/settings.json` → `short_names`.
- **Kadro değişikliği**: `data/league/rosters.json` (+ `updated`). Kilitli haftalık lineup'lara dokunma.
- **Kaynak değiştirme**: `python3 lib/league_source.py yahoo|manual|mock`.

## Kurallar
- Tavsiye algoritmasında bir kural değişince `docs/tavsiye.md`'ye tarih + vaka + neden ekle; eski bir kuralla çelişiyorsa önce oradaki gerekçeyi oku.
- `site/` 14 takıma eşittir: `advisor/` ve `strategy.json`'u okumaz, Underwood'a özel bilgi göstermez.
- Yahoo entegrasyonuna (`yahoo_feed.py`, `feed.yml`, `auth.yml`) Serhat istemeden dokunulmaz.
- Şablondaki süren hafta hesabı (`weekTable`, `cmp`, `val`) `site/haram.py` ile aynı kalmalı.
