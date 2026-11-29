# Mimari

Bu belge sistemin **büyük resmini** anlatır: hangi parça ne yapar, veri nereden gelir, nereye gider, kim neyi değiştirir.
Ayrıntılar: veri biçimleri `docs/veri.md`, Actions `docs/hat.md`, site `docs/site.md`, site kuralları `docs/tasarim.md`,
tavsiye kuralları `docs/tavsiye.md`, Claude yorumları `docs/claude_yorum.md`, ölçüm ve iyileştirme döngüsü `docs/iyilestirme_sistemi.md` (KR-73), iş listesi `docs/backlog.md`, yerelde çalıştırma `docs/gelistirme.md`.

## 1. Bir bakışta

```
                 ┌──────────────── dış kaynaklar ────────────────┐
                 │ ESPN API   NBA.com   Dan'in G-Sheet'i   BBM    │
                 │ RotoWire RSS (haber başlığı)                   │
                 │ Yahoo (ekran görüntüsü → elle; API onay bekler)│
                 └───────────────────────┬────────────────────────┘
                                         │ collectors/
                                         ▼
   data/nba/<sezon>/ (box, sakatlık, kadro, sahiplik, haber, Dan, olaylar, Claude yorumları)   data/league/<sezon>/ (kadrolar, hareketler, haftalar)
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

   Claude yorumları (siteye, herkese aynı): events.py olayları seçer → zamanlanmış Claude görevi (07:30, 18:30 Amsterdam)
   docs/claude_yorum.md'ye göre advice.json + player_state.json + player_notes.json yazar → check_takes.py → push → site "Claude's take"
```

Tek repo (`mihrinba/feed`, özel), tek hat (`hat.yml`), üç ürün: **lig sitesi** (Claude yorumlarıyla), **waiver tavsiyesi**, **Hafta Röntgeni**.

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
| `news.py` | Oyuncu haber başlıkları (ESPN fantasy akışı + RotoWire RSS; sadece başlık, tarih, link) → `raw/news.json` | Her çalışmada |
| `prev_avgs.py` | Geçen sezon ortalamaları (BBM'de olmayan oyuncular, ESPN) → `data/nba/<önceki>/espn_avgs.json` | Eksik oyuncular, bir kez |
| `career.py` | Eski sezonlar (kart → More seasons) → `data/nba/career.json`; her sezon kendi havuzunda sıra (K52) → `data/nba/career_ranks.json` | Eksik oyuncular, bir kez (koşu başına sınırlı) |
| `dan.py` | Dan'in G-Sheet'i (Injury Replacement Board, streaming takvimi) → `raw/dan.json` (sadece tavsiye) | Her çalışmada (`advisor/run.py` içinden) |
| `events.py` | Claude yorumu bekleyen olaylar (maç, sakatlık, takas, review: eski kural / dönemi biten / eski görüş) + bağlam → `events.json`; haftalık lab anlık görüntüsü → `lab/` | Her çalışmada |
| `experts.py` | Dış kaynak görüşleri (Dan'in board'u otomatik; BBM / Yahoo / Dan bölümü elle) → `experts/` | Her çalışmada (dan-board) |
| `take_eval.py` | Bütün görüşlerin değerlendirmesi (dönem farkında, no-AI referanslı) → `evals/`, `take_summary.json`, `reports/yorum_karnesi.md` | take_export içinden |
| `lab.py` | Kural laboratuvarı: replay, mantık denetçisi, kapı, terfi (`docs/yorum_sistemi.md`) | İyileştirme turu |
| `take_export.py` | advice.json → `takes/` arşivi; değerlendirme; panel verisi `reports/take_export.json` (repoya girmez) | Her çalışmada |
| `check_takes.py` | Yazılan yorumların kontrolü (sakat takım arkadaşı, üslup, veride olmayan sayı, görüş cümlesi) | Claude yorum görevi, push'tan önce |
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
            (F15, 9 Kas: yalnız OLGU — taslakta "veride" satırları ve lineup / rakip sırası; al / bırak kararına girmez)
            form · role (dakika/ilk 5) · opportunity (sakat takım arkadaşı) · injury · schedule (maç sayısı)
            market (ESPN sahiplik trendi) · expert (Dan) · night (dünkü maç)
  ▼
pool.py     F15: aday havuzu, bırakma sırası, hamle taslağı → Claude'un görüş arşivinden (player_state.json;
            lib/view_value.py: oynayacağı haftanın kademesi). Hamle sayısı = kalan ekleme hakkı; teklif = rekabet işaretine göre aralık
decide.py   IL fırsatı ve boş yer; pool.build; radar (olgu); sakatlık haberleri (önemli olanlar her zaman); Dan'in board'u;
            lineup (rakibe karşı kategori kazanma olasılığı + sakatlık yastığı); eşleşme durumu
explain.py  olguyu cümleye çevirir: neden dikkat çekti, geçici mi kalıcı mı (o maçta kim yoktu, fark açık maç),
            hangi kategoriyi kazandırır / kaybettirir (eski AL / BEKLE / ALMA kararı 9 Kas'ta kaldırıldı)
checks.py   rapor kontrolü: docs/tavsiye.md'deki denetlenebilir kurallar → "Kontrol" bölümü + Actions uyarısı
render.py   reports/brief.md (taslak), detail.md (ham tablo), brief.json (makine-okur)
strategy.json  sadece Underwood: kategori ağırlıkları (AST punt), lineup ayarları, rakipler (F15: aday / hamle eşikleri kaldırıldı)
hafta_tahmin.py  ayrı araç: bu haftanın eşleşme tahmini / kilit öncesi en iyi 10
```
Genişletme: yeni sinyal = `signals/<ad>.py` + `REGISTRY` (olgu); yeni kural = kod + `docs/tavsiye.md` (vaka) + mümkünse `checks.py`.
Kuru çalıştırma: `python3 advisor/run.py --offline [--now <UTC>] [--out <klasör>]` — ağ yok, veri dosyalarına yazmaz.

### 3.4 Lig sitesi — `site/`
`haram.py` (haram kontrol, şans endeksi, sıralar, rekorlar) + `build.py` (veriyi tek HTML'e gömer; Claude yorumlarının dayanak satırını
veriden yazar) + `template.html` (tek sayfa uygulama: My team, Matchups, NBA, League, Haram, Players; takım sayfası, oyuncu kartı, takım
haberleri). Canlı maç verisini ve oyuncu haberini ziyaretçinin tarayıcısı ESPN'den çeker (Actions harcamaz). `rontgen/` haftalık paylaşım
resmini üretir. Yayın: `site/out/` → açık repo `mihrinba/mihrinba.github.io`; dev sitesi `ssolak/mihrinba-dev`. Site kuralları
`docs/tasarim.md`, ekran testi `qa/run.py`.

### 3.5 Claude yorumları ("Claude's take", F22) — `docs/claude_yorum.md`
Siteye giden, herkese aynı yorumlar (G12: tavsiye değil). Talimat ve **kural sürümü** `docs/claude_yorum.md`'de (sürüm artınca sadece
pilot set — Underwood kadrosu + en iyi 10 boştaki — yeniden yazılır; günlük koşular bütün kadroları kapsar). Hat `events.py` ile olayları
ve bağlamı hazırlar (yapay zekâ yok); zamanlanmış Claude görevi (07:30 ve 18:30 Amsterdam) yorumları yazar:
`advice.json` (yorumlar), `player_state.json` (etiket Lock / Rental / Stream / Stash / Radar / Fade + kademe Top 25…Top 150 / Below 150),
`player_notes.json` (oyuncu dosyası), `take_runs.json` (çalıştırma kaydı). Kontrol: `check_takes.py` (iki eksen: ifade / mantık); değerlendirme: `take_eval.py`; ayrıntı `docs/yorum_sistemi.md`;
Take Tracker (özel claude.ai sayfası, `tools/take_tracker.html` + `take_export.py`). Pazartesi ayrı bir görev haftalık öz değerlendirme
yapar ve dersleri talimata yazar.

### 3.6 Hat — `.github/workflows/`
`hat.yml`: sabah verisini şef ister, gece maçları bitince (K598; GitHub'ın sabah zamanlamaları ~8 saat gecikiyordu, kaldırıldı) + 10:30 UTC (waiver sonrası) + 16:20 UTC (maç öncesi sakatlıklar,
akşam Claude yorumundan önce) + elle + `data/run_request.txt` push'u (kod / kadro push'u hattı çalıştırmaz). Adımlar: `nba_pos.py` →
`news.py` → `prev_avgs.py` → `career.py` → `advisor/run.py` (ESPN, Dan → tavsiye) → `events.py` → `experts.py` → `check_takes.py --store` → `take_export.py` (→ `take_eval.py`)
→ `collectors/checks.py` → `site/build.py` → `data/` ve `reports/` commit → canlı siteyi yayınla (`.prod-paused` yoksa) → `dev.yml`'i
başlat. `tests.yml` / `qa.yml`: sadece elle ya da PR (testler yerelde koşar). Ayrıntı: `docs/hat.md`.

## 4. Claude'un rolü (skill'ler)

| Skill | Ne yapar |
|---|---|
| `mihrinba-waiver-raporu` | Hattı tetikler, taslağı okur, haberlerle doğrular, otomatik kontrolü ve `docs/tavsiye.md` kontrol listesini uygular, Türkçe rapor yazar. Serhat'ın hamlelerini `rosters.json` + `transactions.json`'a işler. Onaylanan algoritma düzeltmelerini yapar. |
| `mihrinba-hafta-tahmini` | Bu haftanın eşleşme tahmini / lineup kurma (`advisor/hafta_tahmin.py`). |
| `mihrinba-hafta-rontgeni` | Biten haftanın paylaşılabilir resmi (`site/rontgen/`). |
| `mihrinba-draft-asistani` | Draft hazırlığı (ayrı repo `ssolak/mihrinba-board`, claude.ai projesi). |

Zamanlanmış Claude görevleri (her biri yeni bir oturum, talimatı repoda):
| Görev | Ne zaman (Amsterdam) | Ne yapar |
|---|---|---|
| Claude yorumları (sabah) | ~07:30 | `events.json` → yorumlar, görüşler, oyuncu dosyası; `check_takes.py`; push (`docs/claude_yorum.md`) |
| Claude yorumları (akşam) | ~18:30 | Aynısı; 16:20 UTC hattının bulduğu maç öncesi sakatlıklar. Olay yoksa hemen biter |
| Haftalık öz değerlendirme | Pazartesi | Notlu yorumlardan ortak hatayı bulur, `docs/claude_yorum.md` → Dersler'e yazar |

Waiver raporu zamanlanmış değildir: Serhat'ın sohbetinde üretilir.

## 5. Günlük akış

1. **Gece maçları bitince** (şef 05:40 / 10:40 / 18:40 Amsterdam bakar, KR-75; 10:40 waiver sonrası Yahoo + hat; son tip-off + 2 s 20 dk) şef hattı ister: ESPN/Dan/haber verisi → tavsiye taslağı → olaylar → site.
   Aynı saatin :47'sinde Claude yorum görevi hattı bekler, gecenin olaylarını yorumlar → push → site (K598).
2. **Sabah** Serhat skill'i çağırır → Claude hattı yeniden tetikler (taze veri), taslağı okur, haberle doğrular, kontrol eder, raporu yazar.
3. **09:00 Amsterdam** Yahoo waiver'ları işler. Serhat Transactions ekran görüntüsü atar ya da hamlesini söyler → Claude kadroyu/hareketleri günceller → push → hat yeniden çalışır, site güncellenir.
4. **10:30 UTC** hat waiver sonrası tekrar çalışır. **16:20 UTC** maç öncesi sakatlıklar için; ardından ~18:30 Amsterdam akşam yorumları.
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
| Tavsiye çıktısı | `reports/brief.md`, `detail.md`, `brief.json` | hat |
| Claude yorum olayları | `data/nba/<sezon>/events.json`, `events_state.json`, `lab/snap_*` | hat (`events.py`) |
| Claude yorumları, görüşler, oyuncu dosyası | `data/nba/<sezon>/advice.json`, `player_state.json`, `player_notes.json`, `take_runs.json` | Claude yorum görevi |
| Yorum arşivi, değerlendirme, dış kaynaklar | `takes/`, `evals/`, `experts/`, `take_summary.json`, `reports/yorum_karnesi.md`, `reports/lint.json` | hat |
| Yorum talimatı ve kural sürümü | `docs/claude_yorum.md` | Claude (Serhat'ın onayıyla), haftalık öz değerlendirme |
| Site kuralları / iş listesi | `docs/tasarim.md`, `docs/backlog.md` | Claude (her site isteğinde) |

## 7. Bilinen sınırlar
- Kadrolar elle güncellenir; `updated` sonrası hamleler dosyada yoktur (Yahoo API onayı bekleniyor).
- Rakibin gerçek lineup'ı bilinmiyor; tahminlerde skora göre en iyi 10 varsayılır.
- Kalan ekleme hakkı ve FAAB `transactions.json`'dan (dosyaya işlenmemiş hamleler sayılmaz); 9 Kas'tan beri hamle sayısı kalan hakla sınırlı (K222).
- ESPN pozisyonları kaba (G/F/C); Yahoo uygunluğu `rosters.json → positions`'ta elle tutulur. Yoksa BBM / ESPN tahmini kullanılır
  ve taslakta "†  doğrulanmadı" diye işaretlenir (K226).
