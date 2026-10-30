# Mimari

Bu belge sistemin **büyük resmini** anlatır: hangi parça ne yapar, veri nereden gelir, nereye gider, kim neyi değiştirir.
Ayrıntılar: veri biçimleri `docs/veri.md`, Actions `docs/hat.md`, site `docs/site.md`, tavsiye kuralları `docs/tavsiye.md`,
yerelde çalıştırma `docs/gelistirme.md`.

## 1. Bir bakışta

```
                 ┌──────────────── dış kaynaklar ────────────────┐
                 │ ESPN API   NBA.com   Dan'in G-Sheet'i   BBM    │
                 │ Yahoo (ekran görüntüsü → elle; API onay bekler)│
                 └───────────────────────┬────────────────────────┘
                                         │ collectors/
                                         ▼
   data/nba/<sezon>/ (box, sakatlık, kadro, sahiplik, Dan, projeksiyon)    data/league/<sezon>/ (kadrolar, hareketler, haftalar)
                                         │                                              │
                 ┌───────────────────────┴───────────────┐            ┌─────────────────┘
                 ▼                                       ▼            ▼
   advisor/  (SADECE Underwood)                     site/  (14 takım, eşit)
   model → signals → decide/explain → checks → render     haram.py + build.py → site/out/index.html
                 │                                                     │
                 ▼                                                     ▼
   reports/brief.md · detail.md · brief.json           açık repo mihrinba/mihrinba.github.io → mihrinba.github.io
                 │
                 ▼
   Claude (skill: mihrinba-waiver-raporu) — haberle doğrular, kontrol listesini uygular, Serhat'a Türkçe rapor
                 │
                 ▼
   Serhat Yahoo'da hamle yapar → ekran görüntüsü / sohbet → Claude rosters.json + transactions.json'ı günceller → push → hat yeniden çalışır
```

Tek repo (`mihrinba/feed`, özel), tek hat (`hat.yml`), üç ürün: **lig sitesi**, **waiver tavsiyesi**, **Hafta Röntgeni**.

## 2. Temel ilkeler

| İlke | Neden |
|---|---|
| **Site herkese eşit; tavsiye sadece Underwood'un.** `site/` asla `advisor/` ve `strategy.json`'u okumaz. | Site 14 takıma açık; strateji ve tavsiye gizli. |
| **Tek hat, sırayla:** önce veri, sonra tavsiye, sonra site, sonra yayın. | Aynı veri iki ürüne de gider; tutarsızlık olmaz. |
| **Sezon klasörleri:** her şey `data/<alan>/<sezon>/` altında; biten sezona dokunulmaz; güncel sezon `data/season.json`. Yollar sadece `lib/seasons.py`'den. | Geçen sezonu karşılaştırma için bozulmadan tutmak. |
| **Lig verisinin kaynağı değiştirilebilir** (`yahoo` / `manual` / `mock`), tüketiciler sadece hafta dosyası biçimini bilir (`lib/league_source.py`). | Yahoo API onayı gelince hiçbir tüketici değişmeden geçilir. |
| **İnsan döngüde.** Kadrolar şimdilik Serhat'ın ekran görüntülerinden elle; tavsiye bir taslak, son sözü Claude (haberle doğrular) ve Serhat söyler. | Otomatik kadro yok; algoritma hata yapar, gerekçesiyle yargılanabilmeli. |
| **Kurallar belgeli ve denetlenir:** her tavsiye kuralı `docs/tavsiye.md`'de vakasıyla; denetlenebilenler `advisor/checks.py`'de her çalışmada. | Bir düzeltme eski bir kuralı sessizce bozmasın (git-gel olmasın). |
| **Hata yayılmaz:** bir sinyal ya da toplayıcı çökerse diğerleri çalışır, not düşülür. | Sabah raporu her gün çıksın. |

## 3. Parçalar

### 3.1 Toplayıcılar — `collectors/`
| Dosya | Kaynak → çıktı | Ne zaman |
|---|---|---|
| `espn.py` | ESPN: takvim, box score, sakatlık, NBA kadroları, fantasy sahiplik → `data/nba/<sezon>/box.jsonl`, `raw/` | Her hat çalışmasında (box: maç bitince bir kez + ertesi gün düzeltme) |
| `nba_pos.py` | NBA.com ilk beş pozisyonları (PG…C) → `raw/nba_starter_pos.json` | Her çalışmada, biten maçlar önbellekte |
| `dan.py` | Dan'in G-Sheet'i (Injury Replacement Board, streaming takvimi) → `raw/dan.json` | Her çalışmada |
| `manual.py` | Serhat'ın Yahoo ekran görüntüsünden yazılan metin → `sources/manual/weeks/W<n>.json` | Elle (Claude) |
| `checks.py` | Yahoo takım toplamı ↔ bizim ESPN hesabımız farkları → `data/league/<sezon>/checks.json` | Her çalışmada (birikmeli) |
| `draft.py`, `bbm_season.py` | Draft fiyatları; geçen sezon BBM ortalamaları → `season.json` | Sezonda bir kez, elle |
| `yahoo_feed.py` | Yahoo API (lig, kadrolar, hareketler) | Kapalı — onay bekleniyor (`feed.yml`, `auth.yml`) |

### 3.2 Lig verisi — `data/league/<sezon>/`
Kadro için **üç ayrı bilgi** var, karıştırılmaz:
1. **Kilitli haftalık lineup:** `sources/<kaynak>/weeks/W<n>.json → lineups`. Pazartesi kilitlenir; o haftanın skoru sadece bundan.
2. **Şu anki kadro:** `rosters.json → teams` (aktif + yedek) ve `il`; `positions` (Yahoo uygunluğu); `updated` / `processed` (son işlenen Transactions ekranı).
3. **Hareket günlüğü:** `transactions.json → moves` (`add | drop | il | il_off`, FAAB, `from_week`).

Ayrıca `settings.json` (lig kuralları: kadro, IL yeri, ekleme hakkı, FAAB), `schedule.json`, `draft.json`, `source.json`.

### 3.3 Tavsiye motoru — `advisor/` (sadece Underwood)
```
run.py      toplayıcıları çağırır, günlük kaydı tutar (snapshots/<gün>.json: günün İLK çalışmasında yazılır), sırayı yönetir
  │
model.py    Context: tek oyuncu tablosu — maç satırları, sezon/son 7/son 3 ortalamaları, BBM projeksiyonu (dakikaya ölçekli),
  │         harmanlanmış maç başı çizgi ve değer, sahip (NameIndex ile isim eşleştirme), haftalık maç takvimi, IL, lig ayarları
  ▼
signals/    her biri compute(ctx) → {oyuncu: [Evidence(signal, score, text, tags)]}; birbirinden bağımsız
            form · role (dakika/ilk 5) · opportunity (sakat takım arkadaşı) · injury · schedule (maç sayısı)
            market (ESPN sahiplik trendi) · expert (Dan) · night (dünkü maç)
  ▼
decide.py   skorları toplar → tutma/alma skoru; IL fırsatı ve boş yer; hamleler (bırak/al, teklif);
            radar; sakatlık haberleri (önemli olanlar her zaman); Dan'in board'u; lineup (rakibe karşı
            kategori kazanma olasılığı + sakatlık yastığı); eşleşme durumu
explain.py  kararı cümleye çevirir: neden dikkat çekti, geçici mi kalıcı mı, hangi kategoriyi kazandırır/kaybettirir,
            AL / SPEKÜLATİF AL / BEKLE / ALMA
checks.py   rapor kontrolü: docs/tavsiye.md'deki denetlenebilir kurallar → "Kontrol" bölümü + Actions uyarısı
render.py   reports/brief.md (taslak), detail.md (ham tablo), brief.json (makine-okur)
strategy.json  sadece Underwood: kategori ağırlıkları (AST punt), eşikler, rakipler
hafta_tahmin.py  ayrı araç: bu haftanın eşleşme tahmini / kilit öncesi en iyi 10
```
Genişletme: yeni sinyal = `signals/<ad>.py` + `REGISTRY`; yeni kural = kod + `docs/tavsiye.md` (vaka) + mümkünse `checks.py`.

### 3.4 Lig sitesi — `site/`
`haram.py` (haram kontrol, şans endeksi, sıralar, rekorlar) + `build.py` (veriyi tek HTML'e gömer) + `template.html`
(tek sayfa uygulama: My team, Matchups, Games, League, Haram, Players; takım sayfası, oyuncu kartı). Canlı maç verisini ziyaretçinin tarayıcısı
ESPN'den çeker (Actions harcamaz). `rontgen/` haftalık paylaşım resmini üretir. Yayın: `site/out/` → açık repo `mihrinba/mihrinba.github.io`.

### 3.5 Hat — `.github/workflows/`
`hat.yml`: sabah 05:10–06:30 UTC (09:00 waiver'ından önce, 4 deneme) + 10:30 UTC (waiver sonrası) + kod/veri push'u +
`data/run_request.txt` (elle tetikleme). Adımlar: `nba_pos.py` → `advisor/run.py` → `collectors/checks.py` → `site/build.py`
→ `data/` ve `reports/` commit → siteyi yayınla. `tests.yml`: her push'ta pytest. Ayrıntı: `docs/hat.md`.

## 4. Claude'un rolü (skill'ler)

| Skill | Ne yapar |
|---|---|
| `mihrinba-waiver-raporu` | Hattı tetikler, taslağı okur, haberlerle doğrular, otomatik kontrolü ve `docs/tavsiye.md` kontrol listesini uygular, Türkçe rapor yazar. Serhat'ın hamlelerini `rosters.json` + `transactions.json`'a işler. Onaylanan algoritma düzeltmelerini yapar. |
| `mihrinba-hafta-tahmini` | Bu haftanın eşleşme tahmini / lineup kurma (`advisor/hafta_tahmin.py`). |
| `mihrinba-hafta-rontgeni` | Biten haftanın paylaşılabilir resmi (`site/rontgen/`). |
| `mihrinba-draft-asistani` | Draft hazırlığı (ayrı repo `ssolak/mihrinba-board`, claude.ai projesi). |

Claude repoya bulut oturumunda `add_repo` ile erişir; zamanlanmış görevlerde bu yok, o yüzden rapor etkileşimli sohbette üretilir.

## 5. Günlük akış

1. **05:10–06:30 UTC** hat çalışır: ESPN/Dan verisi → tavsiye taslağı → site.
2. **Sabah** Serhat skill'i çağırır → Claude hattı yeniden tetikler (taze veri), taslağı okur, haberle doğrular, kontrol eder, raporu yazar.
3. **09:00 Amsterdam** Yahoo waiver'ları işler. Serhat Transactions ekran görüntüsü atar ya da hamlesini söyler → Claude kadroyu/hareketleri günceller → push → hat yeniden çalışır, site güncellenir.
4. **10:30 UTC** hat waiver sonrası tekrar çalışır.
5. **Pazartesi** lineup kilitlenir (rapor o sabah bu haftanın lineup'ını önerir); Serhat haftanın lineup ekran görüntülerini atar → `manual.py` ile hafta dosyası.

## 6. Durum ve kayıt (nerede ne saklanır)

| Ne | Nerede | Kim yazar |
|---|---|---|
| Maç satırları | `data/nba/<sezon>/box.jsonl` | hat |
| Günlük sakatlık/Dan/radar kaydı (dünle karşılaştırma) | `data/nba/<sezon>/snapshots/<gün>.json` (günün ilk çalışması) | hat |
| Kadrolar, IL, pozisyonlar | `data/league/<sezon>/rosters.json` | Claude (elle, ekran görüntüsünden) |
| Hareket günlüğü | `data/league/<sezon>/transactions.json` | Claude |
| Haftalık lineup ve skorlar | `data/league/<sezon>/sources/<kaynak>/weeks/W<n>.json` | Claude (`manual.py`) / ileride Yahoo |
| Strateji | `advisor/strategy.json` | Serhat + Claude |
| Kurallar ve nedenleri | `docs/tavsiye.md` | Claude (her kural değişikliğinde) |
| Tavsiye çıktısı | `reports/` | hat |

## 7. Bilinen sınırlar
- Kadrolar elle güncellenir; `updated` sonrası hamleler dosyada yoktur (Yahoo API onayı bekleniyor).
- Rakibin gerçek lineup'ı bilinmiyor; tahminlerde skora göre en iyi 10 varsayılır.
- Kalan ekleme hakkı ve FAAB tavsiye algoritmasında yok (Claude raporda elle uygular); site bunları `transactions.json`'dan gösterir.
- ESPN pozisyonları kaba (G/F/C); Yahoo uygunluğu `rosters.json → positions`'ta elle tutulur.
