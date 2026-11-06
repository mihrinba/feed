## Sezon klasörleri
Her sezon kendi klasöründe; biten sezona bir daha dokunulmaz. Hangi sezonun güncel olduğu `data/season.json → current` (şu an `2026-27`). Tüm betikler yolları `lib/seasons.py`'den alır.

```
data/season.json                {"current": "2026-27"}
data/league/<sezon>/            settings, rosters, transactions, schedule, draft, source + sources/<kaynak>/weeks/W<n>.json (+ raw/)
data/nba/<sezon>/               box.jsonl (maç maç oyuncu satırları), snapshots/, raw/, projections/
data/nba/<sezon>/season.json    biten sezonun oyuncu ortalamaları + bizim yöntemle z / sıra (2025-26: BBM dışa aktarımı, collectors/bbm_season.py)
data/nba/players.json           sezonlar arası ortak
```
Yeni sezon: `data/league/<yeni>/` ve `data/nba/<yeni>/` klasörlerini aç, `current`'ı değiştir. Geçen sezonun draft'ı (`data/league/<geçen>/draft.json`) yeni sezon draft'ı girilene kadar yedek olarak kullanılır; geçen sezonun `season.json`'ı oyuncu kartlarında "Last season" satırı olur.

# Veri

## NBA verisi (ESPN, herkes için ortak)
`collectors/espn.py`, her hat çalışmasında:

| Dosya | İçerik |
|---|---|
| `data/nba/<sezon>/box.jsonl` | Oyuncu başına maç satırı (dakika, 9-cat, isabet/deneme, PF, DNP sebebi). Her maç bitince bir kez, **ertesi gün bir kez daha** çekilir (ESPN istatistik düzeltmeleri; satırda `rechecked: true`). |
| `data/nba/<sezon>/raw/espn_schedule_cache.json` | Gün → maçlar (geçmiş günler önbellekten). Site "kalan maç" hesabında kullanır. |
| `data/nba/<sezon>/raw/espn_injuries.json` | Sakatlık listesi (`Out`, `Day-To-Day`…). Site rozetleri (O, DTD) ve "Out oyuncunun kalan maçı sayılmaz" kuralı buradan. |
| `data/nba/<sezon>/raw/espn_rosters.json` | Oyuncu → NBA takımı, pozisyon |
| `data/nba/<sezon>/raw/espn_ownership.json` | ESPN fantasy sahiplik ve değişimi (tavsiye: piyasa sinyali) |
| `data/nba/<sezon>/raw/dan.json` | Dan'in "Injury Replacement Board"u ve streaming takvimi (`collectors/sources.json`; sadece tavsiye) |
| `data/nba/<sezon>/raw/news.json` | Oyuncu haber başlıkları (`collectors/news.py`: ESPN fantasy akışı + RotoWire RSS; sadece başlık, tarih, link) |
| `data/nba/<önceki sezon>/espn_avgs.json` | Geçen sezon ortalamaları, BBM'de olmayanlar (`collectors/prev_avgs.py`) |
| `data/nba/career.json`, `career_ranks.json` | Eski sezon ortalamaları ve her sezonun kendi havuzundaki sıra (`collectors/career.py`; kart → More seasons) |
| `data/nba/<sezon>/projections/` | Sezon öncesi BBM projeksiyonu |

## Lig verisi: üç kaynak, tek seçim
`data/league/<sezon>/source.json` → `"active"`: `yahoo` | `manual` | `mock`
(değiştirmek: `python3 lib/league_source.py manual`; tek seferlik: `LEAGUE_SOURCE=mock python3 site/build.py`)

- **yahoo** — Yahoo API (onay bekleniyor, `collectors/yahoo_feed.py`, workflow `feed.yml`) → `data/league/<sezon>/sources/yahoo/weeks/`
- **manual** — Serhat'ın Yahoo ekran görüntüleri. Şu an aktif.
- **mock** — `python3 site/mock.py` ile üretilen 5 örnek hafta (test, tasarım)

### Hafta dosyası `sources/<kaynak>/weeks/W<n>.json`
```json
{"week": 1, "start": "2026-10-20", "end": "2026-10-25", "final": false, "source": "manual",
 "snapshot": "2026-10-25T01:13+02:00",
 "teams":    {"Underwood": {"gp": 20, "fg": 0.489, "ft": 0.798, "tpm": 35, "pts": 330, "reb": 114, "ast": 55, "stl": 15, "blk": 18, "tov": 44}},
 "matchups": [["Underwood", "Adi"]],
 "lineups":  {"Underwood": [{"pos": "G", "player": "Austin Reaves", "nba": "LAL", "starter": true}]}}
```
- `teams`: yüzdeler hazır (`fg`) ya da isabet/deneme (`fgm`/`fga`) olabilir; `site/haram.py: val()` ikisini de okur.
- `lineups`: o haftanın **kilitli** kadrosu. Sadece `starter` olan 10 oyuncu sayılır (BN/IL sayılmaz).
- `final: true` olmayan hafta "süren hafta"dır: site o haftayı ESPN box score'larından ve tarayıcıda canlı veriyle hesaplar.

### Ekran görüntüsünden hafta dosyası (manual)
1. Yahoo → Matchups (her eşleşme, Week Totals) ekran görüntülerini metne dök: `sources/manual/raw/W<n>_<tarih>.txt`
   ```
   [Underwood] .489 .798 35 330 114 55 15 18 44 2 | gp 20
   G A. Reaves LAL ; G T. Herro MIL ; … ; BN B. Lopez LAC
   MATCHUPS: Underwood-Adi ; …
   ```
2. `python3 collectors/manual.py <raw.txt> --week N [--final] --snapshot "<ISO zaman>"`
   — kısa isimleri tam ada çevirir (ESPN kadroları + rosters.json; belirsizse o fantezi takımın kadrosu kazanır),
   her eşleşmenin kategori skorunu ekrandakiyle karşılaştırır, tutmazsa durur.
3. Commit + push → hat siteyi yeniden üretir.

## Güncel kadrolar `data/league/<sezon>/rosters.json`
`{"updated": "YYYY-MM-DD", "teams": {"Underwood": ["Austin Reaves", …]}, "il": {…}, "positions": {…}}`
- **Pazartesi'den geçerli** kadro: hafta içi alınan/bırakılan buradadır. Tavsiye motoru bunu kullanır.
- Yahoo API gelene kadar elle güncellenir: Yahoo → League → **Transactions** ekran görüntüsü → dosyayı düzelt → `updated`.
- Site, kilitli lineup ile bu dosyanın farkını oyuncu tablosunun altında "From Monday −… +…" diye gösterir.

## Kısa takım adları
`data/league/<sezon>/settings.json` → `short_names` (ör. `TheHouseNegroCollective → THNC`, `Young Bloods → Y. Bloods`).
Liste dışındaki 12 harften uzun adlar baş harflerle kısalır (`site/build.py: short_name`).

## Oyuncu adları — `data/nba/players.json`

Oyuncu adlarının tek kaynağı: tam ad, orta ad (`S. Gilgeous-Alexander`), kısa ad (`SGA`), draft anındaki NBA takımı, pozisyon, draft rank'i. 2026 draft tablosunun OYUNCULAR sekmesinden alındı. Site kadrodaki oyuncuları `core.norm` ile eşleyip `pnames` olarak gömer; orta ad 14 harfi geçerse kısa adı gösterir. Havuzda olmayan (sonradan eklenen) oyuncuyu site kendisi kısaltır — gerekirse buraya satır ekle.

Draft board şimdilik adları hâlâ Excel'in FEED sekmesinden okuyor. Board GitHub'dan beslenecek olursa bu dosyayı okumalı (önce adlar burada güncellenir, Excel'e buradan aktarılır).

## Kadro: üç ayrı bilgi (karıştırma)
1. **Haftanın kilitli lineup'ı** — `data/league/<sezon>/sources/<kaynak>/weeks/WN.json → lineups`. Pazartesi ilk maçta kilitlenir; o haftanın skoru sadece bundan (ilk 10) hesaplanır. Kilitten sonra IL'e atılan oyuncu bu hafta sayılmaya devam eder.
2. **Şu anki kadro** — `data/league/<sezon>/rosters.json`: `teams` (aktif + yedek) ve `il`. Bir oyuncu ikisinde birden olamaz (build kontrol eder). Hafta içi alınan oyuncu buraya hemen girer ama ancak gelecek Pazartesi lineup'a girebilir.
3. **Hareket günlüğü** — `data/league/<sezon>/transactions.json → moves`: `{date, team, type: add|drop|il|il_off, player, faab, from_week}`. Site: oyuncu kartında "Waiver 27 Oct · $5 · plays from W3", Matchups'taki Waiver satırında "+ McCain from W3".

Transfer ekranı gelince: rosters.json'ı güncelle (+ `updated`), transactions.json'a hareketi ekle, kilitli hafta dosyasına dokunma.

## Claude yorumları — `data/nba/<sezon>/` (ayrıntı `docs/claude_yorum.md`)
| Dosya | Kim yazar | İçerik |
|---|---|---|
| `events.json`, `events_state.json` | hat (`events.py`) | Yorum bekleyen olaylar + bağlam (`ctx.rank.adjusted` / `rank.luck`, `seasons`, `notes`, `view`); pilot set |
| `auto_takes.json` | hat (`events.py`) | Şablon notlar (sitede gösterilmez, kayıt) |
| `advice.json` | Claude yorum görevi | Oyuncu başına en yeni 5 yorum, takım notları; her girdide `rv` (kural sürümü) |
| `player_state.json` | Claude yorum görevi | Oyuncu başına görüş: `tag`, `tier` (Top 25…Top 150 / Below 150), `window`, `changes`, `history` |
| `player_notes.json` | Claude yorum görevi | Oyuncu dosyası (F40, v8): `story` (3–6 cümle), `question`, `watch`, `answered`, `profile`, `injuries`, `opportunity` (+ `again`), tarihli `log`, ay ay `arc`, `draft` (docs/claude_yorum.md) |
| `player_facts.json` | `collectors/player_facts.py` (hat, yapay zekâsız) | Oyuncu olguları: takımlar, ay ay ortalama, fırsat (24+ dk oynayan takım arkadaşı yokken dakika farkı, `also_out`), blowout dakikaları, DNP sebepleri; `events.json` → `ctx.facts` |
| `team_context.json` | `collectors/team_context.py` (hat, yapay zekâsız; OD4 / OD5, 6 Kas) | Takım dosyası: kayıt, tempo, kullanım / yaratıcı sırası, ilk 5, rotasyon, fark açık maç, DNP-CD, B2B dinlenmesi, yıldız yokken kimin dakikası artar (iki sezon), dönüşler (mevki), önümüzdeki 14 gün; `ctx.team_ctx` |
| `team_notes.json` | Claude yorum görevi (kural 12) | Claude'un takım notları: kimlik, top kimde, koçun rotasyonu, gidişat, tarihli log; `ctx.team_notes`. Dış yorumcular girdi değil |
| `../player_history.json` | `collectors/player_history.py` (hat) | Üç sezon: rol, yokluk, with/without, kategori oynaklığı, ay ay + son 3 ay (OD2), faul (OD6), şut bölgeleri (OD1), yaş (OD7), kurgu değeri (OD8), piyasa (OD9), görüş geçmişi; sıra box'tan (bu sezonla aynı yöntem) |
| `take_runs.json` | Claude yorum görevi | Çalıştırma kaydı (model, olay / yorum sayısı, tahmini token) |
| `take_log.json`, `take_scorecard.json` | hat (`take_export.py`, `take_scorecard.py`) | Bütün yorumların geçmişi; 14+ günlük kademelerin karnesi (+ `reports/take_export.json`, `reports/yorum_karnesi.md`) |
