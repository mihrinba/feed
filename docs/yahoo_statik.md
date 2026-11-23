# Yahoo'dan elle aldığımız (statik) bilgiler

Serhat 22 Kas 19:34: "benden statik olarak aldığın şeyleri not et; Yahoo API gelince otomatik alacağın şeyler bunlar."
Serhat'tan ekran görüntüsü ya da sohbetle aldığımız ve Yahoo'nun kendisinde duran her bilgi burada listelenir. Yeni bir şey elle alındığında bu listeye eklenir.
Yahoo'dan otomatik okuma gelince (API ya da `collectors/yahoo_pages.py`'ye yeni sayfa) satırın durumu güncellenir.

Not: Yahoo API başvurusu reddedildi (yalnız ABD / Kanada, K285). Şu an otomatik olanlar Yahoo'nun herkese açık lig sayfalarından okunuyor (`yahoo_pages.py`).
API gelirse bu sayfa okumaları da ona geçer. Yahoo entegrasyon dosyalarına (`yahoo_feed.py`, `feed.yml`, `auth.yml`) Serhat söylemeden dokunulmaz.

## Elle tutulanlar (otomatiğe geçecek)

| # | Bilgi | Nerede | Nereden geldi | Otomatikte kaynak |
|---|---|---|---|---|
| Y1 | **Hafta takvimi:** her Yahoo haftasının başlangıç–bitiş günü, iki haftalık eşleşmeler (K575) | `settings.json` → `season_start`, `week1_end`, `long_weeks` (`lib/weeks.py`) | Serhat 22 Kas ekranları: W1 20–25 Eki; W2–W6 7 gün; **W7 30 Kas – 13 Ara (iki hafta)**; W8 14–20 Ara; W9 21–27 Ara; … W16 8–14 Şub; **W17 15–28 Şub (iki hafta)**; W18 1–7 Mar; W19 8–14, W20 15–21, W21 22–28 Mar | API: league `game_weeks` / `scoreboard;week=N` (`week_start`, `week_end`). Sayfa: `matchup?week=N` başlığındaki günler |
| Y2 | **Playoff haftaları ve yapısı:** Week 19 QF, 20 SF, 21 Final (8–28 Mar); kaç takım girer, bye | `settings.json` → `playoff_weeks` [19,20,21]; sitede ilk 8 | BBM tablosu + Serhat 18 Kas; Yahoo "Select week" ekranı 22 Kas | API: league settings `playoff_start_week`, `num_playoff_teams`, `has_playoff_consolation_games` |
| Y3 | **Eşleşme programı** (W2–W18 kim kiminle) | `schedule.json` → `weeks` | Yahoo League ekranı (30 Eki) | API: `scoreboard;week=N`. Sayfa: `matchup?week=N` |
| Y4 | **Lig ayarları:** kadro yuvaları (3G/3F/1C/3UTIL + 2 BN + 1 IL), haftada 3 ekleme, 100$ FAAB, waiver saati (09:00 Amsterdam), 9 kategori | `settings.json` → `roster`, `adds_per_week`, `faab_total`, `il_slots`; kategoriler kodda (`lib/defter.py` CATS) | Draft kuralları / Serhat | API: league `settings` (`roster_positions`, `stat_categories`, `max_weekly_adds`, `uses_faab`, `waiver_time`) |
| Y5 | **Birleşik haftada ekleme hakkı ve kilit** (iki haftalık eşleşmede 3 mü, 6 mı; ikinci Pazartesi lineup değişir mi) | eşleşme başına 3 (teyit bekliyor); kilit her Pazartesi, ikinci Pazartesi de (Serhat 22 Kas 20:16, K577) | Bilinmiyor; Yahoo'dan teyit edilecek | API: `max_weekly_adds` + hafta takvimi |
| Y6 | **Yahoo pozisyon uygunluğu** (G / F / C, ör. Reaves G,F) | `rosters.json` → `positions` | Serhat'ın ekranları, tek tek | API: player `eligible_positions`. Sayfa: starting rosters satırındaki pozisyon |
| Y7 | **Bekleyen takaslar** (Yahoo'da işlenmemiş) | `sources/manual/pending_trades.json` | Serhat'ın söylediği | API: `transactions;type=pending_trade` (yalnız kendi takımımız) |
| Y8 | **Draft fiyatları** | `draft.json` | Draft gecesi tablosu | API: `draftresults` |
| Y9 | **Takım adları ve sahipleri** (Ufuk = UC, Ekin = GTD…), takım logoları | `settings.json` → `short_names` / `abbr` (kısaltmalar bizim; adlar Yahoo'dan) | Serhat / Yahoo ekranları | API: `teams` (`name`, `managers`, `team_logos`) |
| Y10 | **Yahoo sakatlık etiketi** (O / Q / DTD; K343: Yahoo bizden önce değiştiriyor) | Kendi etiketimiz ESPN'den | Serhat'ın ekranları (karşılaştırma) | API: player `status`. Sayfa: starting rosters'taki kırmızı etiket |
| Y11 | **İstatistik düzeltmeleri** (Yahoo sonradan düzeltiyor, K182) | hafta dosyaları | Serhat'ın Team Stats ekranları | API: `scoreboard` / team `stats;type=week` yeniden okunur |
| Y12 | **İlk hafta dosyaları W1–W4** (lineup + skor ekran görüntüsünden) | `sources/manual/raw/W*.txt` → `weeks/W*.json` | Serhat'ın Matchups ekranları | Artık sayfadan (W5'ten beri kısmen); API: `roster;week=N` + `scoreboard` |

## Zaten otomatik olanlar (Yahoo herkese açık sayfaları, `yahoo_pages.py`)

- Kadrolar ve IL → `rosters.json` (starting rosters, gelecek Pazartesi)
- Hareketler, FAAB teklifleri → `transactions.json`
- Haftanın kilitli ilk 10'u → `sources/manual/weeks/W<N>.json`
- Gelecek haftanın dizilişi → `sources/yahoo_next.json`
- Sezon kategori toplamları → `sources/yahoo_totals/<gün>.json` (headtoheadstats)
- Hafta sonuçları (eşleşme başına W-L-T, Yahoo'nun kendi skoru) → `sources/yahoo_results/W<N>.json` (lig ana sayfası, F209, 23 Kas; `collectors/yahoo_results.py`)
