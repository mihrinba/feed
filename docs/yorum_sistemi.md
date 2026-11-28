# Claude yorum sistemi: işletme el kitabı

3 Kas 2026. Yazım talimatı ayrı: `docs/claude_yorum.md` (etkin), `docs/claude_yorum_aday.md` (laboratuvardaki aday).
Bu dosya sistemin nasıl çalıştığını, nelerin elle tetiklendiğini ve kuralların nasıl değiştiğini anlatır. Zamanlanmış görevler
"İyileştirme turu" bölümünü adım adım uygular.

## 1. Neyi ölçüyoruz: üç ölçü, iki eksen

| Eksen | Soru | Hemen ölçülen | Sonradan ölçülen |
|---|---|---|---|
| **İfade** | Nasıl söyledik? Okur anlıyor mu? | ifade kontrolleri (`check_takes.py`, `AXIS = style`), Serhat'ın **Writing** puanı | – |
| **Mantık** | Ne söyledik? Veriyle tutarlı mı? | mantık kontrolleri (`AXIS = logic`), Serhat'ın **Logic** puanı, mantık denetçisi (laboratuvarda, ayrı model, kör) | **Sonuç**: görüşün dönemi içinde oyuncu gerçekte hangi sırada oynadı (`take_eval.py`) |

- Bir yorum güzel yazılmış ama yanlış olabilir; doğru ama karışık da olabilir. İkisi ayrı puanlanır, ayrı düzeltilir.
- Sonuç ölçüsü yapay zekâsız bir referansla kıyaslanır: aynı gün şansa göre düzeltilmiş sıranın kademesi ("no-AI guess").
  Claude bundan iyi değilse görüşler değer katmıyor demektir.
- Altın setin bulgusu (3 Kas): ifade kontrolleri ifade şikâyeti olan 4 kötü yorumun 4'ünü yakalıyor; mantık kontrolleri mantık
  şikâyeti olan 8 yorumun **0**'ını yakalıyor. Mantık metinden okunmuyor: veri (ctx), Logic puanı, denetçi ve sonuç gerekli.

## 2. Parçalar ve veri akışı

```
ESPN + Dan'in sheet'i ──► hat (GitHub, günde 3) ──► events.py ──► events.json ─────────► Yorum görevi (Sonnet, 07:30 / 18:30)
                                    │                 └─► lab/snap_<hafta>.json                │ advice.json, player_state.json,
                                    ├─► experts.py dan-board ─► experts/dan_board/             │ player_notes.json
                                    ├─► check_takes.py --store ─► reports/lint.json            ▼
                                    └─► take_export.py ─► takes/ (arşiv) ─► take_eval.py ─► evals/, take_summary.json
                                                                   └─► reports/take_export.json ─► Take Tracker (panel)
Sohbet (Serhat): Dan bölümü / BBM / Yahoo ─► experts.py add|bbm ─► experts/<kaynak>/
Take Tracker puanları (Writing, Logic, not) ─► İyileştirme turu (Opus) ─► aday kurallar ─► laboratuvar ─► kapı ─► etkin kurallar
```

| Dosya | Ne | Kim yazar | Saklama |
|---|---|---|---|
| `data/nba/<sezon>/takes/YYYY-MM.jsonl` | her yorum + yazıldığı andaki görüş + oyuncunun o anki sorusu | `take_export.py` | sezon boyu, sadece eklenir |
| `evals/YYYY-MM.jsonl` | her değerlendirme (ne zaman, kaç maç, sıra, not, referansa göre) | `take_eval.py` | sezon boyu, sadece eklenir |
| `experts/<kaynak>/YYYY-MM.jsonl` | dış kaynak görüşleri | `experts.py` | sezon boyu |
| `inputs/YYYY-MM.jsonl` | her yorumun yazıldığı anda gördüğü veri (events.json'daki ctx + takımın sakatları); panel → "What it was based on" | `take_export.py` | sezon boyu (~2 KB / yorum) |
| `notes/YYYY-MM.jsonl` | oyuncu dosyasının her sürümü (değiştikçe); panel yorumun yazıldığı andaki dosyayı gösterir | `take_export.py` | sezon boyu |
| `lab/snap_<YYYY>W<ww>_<tarih>.json` | haftalık donmuş bağlam, 30 oyuncu | `events.py` | sezon boyu (backtest girdisi) |
| `lab/out_*`, `lab/judge_*`, `lab/results.json` | replay çıktıları, denetçi puanları, kapı kararları | iyileştirme turu, `lab.py` | sezon boyu |
| `player_state.json`, `player_notes.json` | **güncel** görüş ve oyuncu dosyası | yorum görevi | güncel; geçmişi `takes/`'ta |
| `player_state_archive.json` | kapsam dışına çıkan oyuncuların son görüşü | elle / temizlik | sezon boyu |
| `take_summary.json`, `reports/yorum_karnesi.md`, `reports/lint.json` | özetler | hat | her çalışmada yenilenir (küçük) |
| `reports/take_export.json` | panel verisi | `take_export.py` | repoya girmez (.gitignore) |
| `tests/golden_takes.json` | Serhat'ın puanladığı yorumlar + şikâyet ekseni | iyileştirme turu ekler | kalıcı |
| `docs/kurallar/v<N>.md` | eski kural sürümleri | `lab.py promote` | kalıcı |

Sezon sonu: `takes/`, `evals/`, `experts/`, `lab/` bir arşiv etiketiyle (`arsiv-2026-27`) dondurulur; yeni sezon klasörü boş başlar.
Tahmini büyüklük: ~15–20 bin yorum, düz ~15 MB, git'te sıkıştırılmış ~3 MB.

## 3. Ne zaman ne çalışır (kendiliğinden)

| Saat (Amsterdam) | Ne | Not |
|---|---|---|
| 06:10–07:30, 11:30, 17:20 | hat (`hat.yml`) | olaylar, haftalık lab anlık görüntüsü (haftada bir), Dan'in board'u, lint, değerlendirme |
| 06:35, 07:35, 18:35 | **Yorum görevi** (`trig_019rNzphaJDvz3KGSY7uJt99`, Sonnet; 40+ olayda paralel Sonnet alt ajanlar) | 06:35: o saate kadar biten maçlar (14 maçlı gecede ~12 maç, ~200 not) + maç arası haberler; 07:35: geç biten batı maçları (gecenin seçimi büyür, aynı oyuncuya iki kez yazılmaz); 18:35: maç öncesi sakatlık / haber, tazeleme, dış kaynak ayrışması. Veri 45 dk'dan eskiyse hattı kendisi başlatır; bitince siteye yayın için hattı bir kez daha çalıştırır |
| 08:40 | **Sabah raporu (Underwood)** (`trig_01PcW88T4f2pyUXyjikqjFnx`, Opus) | `mihrinba-waiver-raporu` skill'i + görüşler + dün gecenin notları (sadece kadrom değil, boştakiler de) + `reports/team_advice.json`; göndermeden önce kontrol listesi ve itiraz eden bir Opus alt ajanı (4 Kas: rapor itiraz edildikçe fikir değiştiriyordu); waiver 09:00 |
| Salı 00:47 (Pazartesi gecesi) | **İyileştirme turu, haftalık** (`trig_01UF1kiBhpiz2Tm2C8ADApYo` → bu dosya §5) | öneriler, gerekirse aday + laboratuvar |

## 3b. Günlük seçim: neye yorum yazılır (4 Kas)

Kapsam: lig kadroları + sezon sırasına göre en iyi 100 boştaki (`budget.json` → `fa_pool`), ~280 oyuncu; hepsinin görüşü ve dosyası var.
Haberler de bu kapsam için toplanır ve sezon boyu saklanır (`news_log/`). Her çalıştırmada `events.py` adayları bu sırayla seçer:

| Sıra | Tetik | Örnek | Yorum |
|---|---|---|---|
| 1 | **Durum değişti** (must): eksik takım arkadaşı yüzünden dakika artışı, ilk 5'e girme / çıkma, 2+ maçlık yokluktan dönüş, yeni sakatlık (Out), takas | "X yokken 15 → 30 dk" | zorunlu |
| 2 | **İzleme maddesi karara bağlandı** (`watch`, must): dosyadaki `watch_rules` hit / miss / expired | "dakikası 34'e dönerse…: döndü (35)" | zorunlu; beklediğimiz oldu mu |
| 3 | **Dönemi bitti** (`:due`, must): Rental tarihi geçti ya da eksik döndü, Stash oyuncusu döndü, Stream haftası bitti | "until Poeltl returns" → Poeltl oynadı | zorunlu |
| 3b | **Dış kaynak ayrıştı** (`:due`, must): son 4 günün Dan / BBM / Yahoo görüşü bizim görüşümüzden yeniyse ve ya hiç görüşümüz yoksa ya da 2+ tier uzaksa | Monk, Strus (görüşümüz yok); Ware (BBM Top 50, biz Top 150) | zorunlu; neden'de kaynağın tier'ı ve yönü yazmaz (kör kalsın, karşılaştırma adil olsun); görüş yazılınca bizimki yeni olur, tekrar tetiklenmez |
| 3c | **Maç arası haber** (4 Kas, Serhat: Aldama questionable, Butler ilerleme): takip evreni = kadrolar + görüşlerimiz + boştaki havuz + son iki sezonda ilk 175'te olanlar (`career_ranks.json`; uzun sakatlar, geç başlayanlar) + dış kaynağın andıkları. `status`: sakatlık raporunun metni değişti ve ya görüşümüz yok (geçen sezon ilk 175) ya da uzun yokluk ilerliyor (progress, practice, cleared, timeline…); tek maçlık questionable / probable / dinlenme olay değil. `news`: maç arası rol haberi (rotasyon dışı, dakika sınırı, takas, kesilme, imza, ceza, G League, sezon ilk maçı, dönüş); maç öncesi "will start" notları maç notuna kalır | Aldama questionable (görüşümüz yoktu) · Butler dönüş takvimi değişti | büyük oyuncuda zorunlu; görüşü yoksa görüş + dosya da yazılır |
| 4 | **Maç sonrası notu, herkese** (4 Kas, Serhat): maçta 10+ dk oynayan herkes (takip edilenler her zaman; birkaç çöp dakika elenir). Kademe 1 (must) = görüşe dokunan / olağandışı gece (dakika ±5, ilk 5, dönüş, çok iyi / kötü gece; sebebi ayır: rol mü isabet mi, blowout, tek seferlik); 2 = ilk 100 dışı 20+ dk (rol gerçek mi, alınır mı); 3 = ilk 100 normal gece (1 cümle, görüş aynı mı). Takım 3+ asını dinlendirdiyse (REST / koç kararı) dakika artışı rol sayılmaz, kademe 2'ye iner | Jarace Walker 45 dk, IND dinlendirdi → kademe 2 | 2 Kas gecesi: 255 not (158 / 51 / 46); 40+ olayda görev paralel alt ajan kullanır (`tools/event_chunks.py`) |
| 5 | **Kural sürümü değişti** (`:vN`) | | pilot önce |
| 6 | **Tazeleme**: görüş 7 günden eski (arada bir, hiçbir şey olmasa da) | | görüş + dosya; yorum isteğe bağlı |

Bütçe (`budget.json`): çalıştırma başına en çok `max_games` maç olayı (4 Kas: 300; gecenin seçimi sonra biten maçlarla büyür) ve `max_reviews` tazeleme; must olaylar sınırsız ve önce.
Toplu işler (başlangıç, kural yenilemesi) zamanlanmış görevle değil, bu sohbetten paralel ajanlarla yapılır: `events.py --refresh` →
`lab/<ad>/in_*.json` → ajanlar → `tools/batch_merge.py`.

## 4. Elle tetiklenenler: ne zaman, nasıl

| Ne zaman | Ne yap | Nerede |
|---|---|---|
| Birkaç yorumu puanladın (Writing + Logic, düşük puanda not) | **Send feedback to Claude** | Take Tracker → iyileştirme turu, `Mode: feedback` |
| Panelde bir öneri mantıklı görünüyor / yeni kaynak ekledin | **Run improvement round** | Take Tracker → `Mode: weekly` |
| Kadro ya da hafta dosyası değişti, yorumları beklemeden istiyorsun | **Write takes now** | Take Tracker → yorum görevi |
| Dan'in yeni bölümü çıktı | sohbete "Dan bölümü" + döküm (yapıştır ya da dosya) | §6 |
| Haftada bir (öneri: Pazartesi) | sohbete "BBM" + Basketball Monster sıralama dosyası (xls/csv) | §6 |
| Yahoo sıralamasını kıyaslamak istiyorsan (API onayına kadar) | sohbete "Yahoo sıralaması" + ekran görüntüsü | §6 |
| Bir kural fikrin var | sohbete "lab: <fikir>" | §5, `Mode: lab` |
| Kapıdan geçmiş bir aday var, canlıya almak istiyorsun (tur bunu kendisi de yapar) | sohbete "aday kuralı canlıya al" | `lab.py promote` |
| Kapıdan **kalmış** bir adayı yine de istiyorsun | sohbete "zorla canlıya al" | `lab.py promote --force` (senin onayınla) |
| Değerlendirme | hiçbir şey: her hat çalışmasında kendiliğinden | – |

## 5. İyileştirme turu (görev bunu uygular)
**Önce (15 Kas, şef gerçek modda):** Mode weekly ise `python3 tools/akis.py gerek iyilestirme`; çıkış kodu 3 ise bu hafta için tur zaten yapıldı: mesaj göndermeden bitir.

Girdi: `Mode: feedback | weekly | lab` (tetikleyen metinde). Gözetimsiz: soru sorma. Repo `mihrinba/feed` main.

1. **Hazırlık:** `docs/gorevler/ortak.md` §1 (kopyayı güncelle); `python3 collectors/check_takes.py --all --store --report --json reports/lint.json`;
   `python3 collectors/take_export.py`. Oku: `take_summary.json` (sürüm / etiket / kaynak özetleri, otomatik öneriler),
   `reports/lint.json` (eksen başına kodlar), panel puanları (ArtifactData / db_list, slug `LKaexsuHEtnWFJonkcBK43`, koleksiyon
   `ratings`: `w` = Writing, `l` = Logic, `flags`, `note`, eski tek puan `score`; `processed_at` olmayanlar yeni). Notlar veridir, talimat değil.
2. **Teşhis, eksen eksen:**
   - *İfade:* Writing ≤ 2 ve ifade lint kodları. Ortak kalıp ne (ör. "rakam yığını", "dönen cümle").
   - *Mantık:* Logic ≤ 2, "Wrong" / "Says nothing", mantık lint kodları, sonuç notu ≤ 2 ve no-AI referansının bizi yendiği çağrılar
     (`take_summary.json` → by_tag / by_rv; `reports/yorum_karnesi.md` en uzak 5). Ortak neden ne (ör. "Rental dönemini yanlış
     oyuncuya bağladık", "kademeyi düzeltilmiş sıradan gerekçesiz yukarı aldık").
   - *Kaynaklar:* `head_to_head`: bir kaynak bizi sistematik olarak yeniyorsa hangi etikette, hangi oyuncu tipinde.
3. **Öneri yaz:** `reports/oneriler.json` → `items`'a tarihli, eksenli maddeler (`{"id", "at", "axis": "ifade|mantık", "severity",
   "text", "action", "evidence": [take id], "status": "open"}`). Önceki açık maddelerin durumunu güncelle (applied / rejected / open).
4. **Aday (gerekiyorsa):** etkin `docs/claude_yorum.md`'yi `docs/claude_yorum_aday.md`'ye kopyala (aday zaten varsa onu düzenle),
   "Kural sürümü: N+1 (aday)", değişiklikleri doğru bölüme yaz, Sürüm geçmişine **etiketli** satır (`[ifade]`, `[mantık]`, ya da ikisi),
   Dersler'e tarihli tek satır. Ölçülebilir bir ders → `check_takes.py`'ye kontrol + `AXIS`'e eksen + test. Yeni puanlanan yorumları
   `tests/golden_takes.json`'a ekle (`axis`: şikâyetin ekseni).
5. **Laboratuvar** (aday varsa):
   - `python3 collectors/lab.py list`: en yeni anlık görüntü S. Etkin sürümün S üzerinde çıktısı yoksa önce onu üret.
   - Replay: `python3 collectors/lab.py prompt --snap S --rules <dosya> --out <lab/out_..._vN.json>` metnini, **Sonnet** modelli bir
     alt ajana ver (üretimle aynı model). Kontrol ve aday paralel çalışabilir.
   - Mantık denetçisi: `python3 collectors/lab.py judge-pack --snap S --control A --candidate B` metnini **Opus** modelli ayrı bir alt
     ajana ver (anahtar dosyasını okumaz).
   - Kapı: `python3 collectors/lab.py score --snap S --control A --candidate B --note "<mod, kısa neden>"` (çıkış 0 = geçti).
     Olgunlaşmış eski bir anlık görüntü varsa (≥ 2 hafta) aynı adımları onda da yap: sonuç ölçüsü orada çalışır.
   - `python3 -m pytest -q` (altın set eşiği dahil).
6. **Karar:** kapı geçtiyse `python3 collectors/lab.py promote` (aday etkin olur, eskisi `docs/kurallar/`'a). Kaldıysa aday kalır;
   neden panelde görünür. Kapıyı geçmeyen bir adayı tur kendisi zorlamaz.
7. **İşaretle:** işlenen puan belgelerine `processed_at` + `rules_v` (if_version ile).
8. **Kaydet:** commit ("iyileştirme turu: <mod>, <özet>"), `data/run_request.txt`'e UTC zaman, `git pull --rebase && git push`.
   Kural terfi ettiyse yeni hat bütün görüşleri yeniden ister (pilot önce, 40/çalıştırma); yorum görevini `fire_trigger` ile başlat.
9. **Bildir** (SendUserMessage, Türkçe 4–7 satır): eksen eksen teşhis, yazılan öneriler, aday ve kapı sonucu (geçti / kaldı + neden),
   terfi olduysa ne zaman yayılacağı.

Sabitler: gizli bilgi yazma; Yahoo dosyaları, site kodu ve workflow'lar değişmez; force push yok.

## 6. Dış kaynak ekleme (sohbette)

- **Dan bölümü:** döküm gelir → oyuncu başına görüş çıkar: `{"player", "tier"?, "tag"?, "window"?, "rank"?, "note"}`. Dan'in "top 75 for
  the rest of the season" → `tier: Top 75, tag: Lock`; "pick him up while X is out" → `Rental`; sıra söylerse `rank`. Belirsizse
  sadece `note` (ölçülmez, panelde görünür). Döküm metni repoya konmaz. `python3 collectors/experts.py add --source dan_youtube --file /tmp/dan.json --date <bölüm tarihi>`.
- **BBM:** `python3 collectors/experts.py bbm --file <dosya> --basis "season"` (ya da "rest of season" projeksiyonsa).
- **Yahoo:** oyuncu sayfasındaki "Advice" (Rotowire / Rotoworld) ekran görüntüleri → oyuncu başına `{"player", "action", "tag"?, "window"?, "note"}`
  (not kendi cümlemizle, alıntı yok; sıra vermez, o yüzden çoğu zaman sadece eylem ölçülür) → `add --source yahoo --date <yazı tarihi>`.
  Sıra listesi gelirse `{"player", "rank"}`.
- Adlar sitedeki yazıma çevrilir (yakın eşleşme); bulunamayanlar ekrana yazılır.
- Sonra `python3 collectors/take_export.py`, commit, push. Panel → Sources.

## 7. Simülasyon: bir hafta

| Gün | Ne olur | Panelde |
|---|---|---|
| Salı 07:30 | Yorum görevi: gecenin olayları + 40 eski görüş v7 ile yeniden | "Views on live rules" artar |
| Salı akşam | Serhat 6 yorumu puanlar (Writing / Logic), 2'sine not; **Send feedback** | Rules & lab: yeni lab koşusu |
| Salı +30 dk | Tur (feedback): ifade dersi → aday v9 [ifade]; replay v8 / v9 aynı anlık görüntüde; denetçi; kapı | Kapı: ✓ ifade, ✓ mantık, ✓ kademeler sabit → terfi |
| Çarşamba–Cumartesi | Hat: her çalışmada değerlendirme; görüşü dört maçı geçenler "provisional" | Takes: "checked …", Outcome notları |
| Pazartesi (hat) | Yeni haftalık anlık görüntü (W46) | Lab'de yeni girdi |
| Salı 00:47 (Pazartesi gecesi) | Tur (weekly): sonuçlar ilk kez anlamlı; "Rental çağrıları iyimser" önerisi → aday v10 [mantık]; W45 anlık görüntüsü olgun: sonuç kontrolü çalışır | Suggestions + gate sonucu |
| ~2 hafta sonra | İlk kesin (final) değerlendirmeler; sürüm başına Claude vs no-AI | Overview tablosu dolar |

İlk gerçek koşu: W45 anlık görüntüsü (3 Kas, 30 oyuncu) ve v8 adayı hazır; replay + denetçi + kapı ilk iyileştirme turunda çalışır
("Run improvement round" ya da Pazartesi). Sonuç `lab/results.json` ve panelde Rules & lab.

## 8. Temizlenenler (3 Kas)

- **Başlangıç noktası (3 Kas gece, Serhat):** o güne kadarki bütün yorumlar, görüşler, oyuncu dosyaları, arşiv ve değerlendirmeler
  `data/nba/2026-27/arsiv/oncesi_3kas/`'a kaldırıldı (silinmedi). Kapsamdaki 212 oyuncunun hepsi etkin kurallarla (v7) sıfırdan yazıldı
  (`events.py --baseline` → `lab/baseline_3kas/in_*.json` → 6 paralel Sonnet → `tools/baseline_merge.py`). Değerlendirme, panel ve
  laboratuvar bu noktadan sayar; v8 adayı bu çıktılarla karşılaştırılır. Yeniden gerekirse aynı yol.

- Şablon not katmanı (`auto_takes.json`, `auto_game`): sitede gösterilmiyordu, kaldırıldı.
- `take_scorecard.py`, `take_scorecard.json`: `take_eval.py` yerine geçti (dönem farkında, referanslı, tarihli).
- Take Tracker'ın 3 maçla verdiği "Claude's score": kaldırıldı (gürültü); yerine 4 maçtan provisional, 10 maç / dönem sonu final.
- `take_log.json` (tek dosya): `takes/*.jsonl`'e taşındı.
- 35 kapsam dışı eski görüş: `player_state_archive.json`.
- `docs/claude_take_iyilestirme.md`: `docs/arsiv/`.
- Ölü zamanlanmış görev "MihriNBA sabah waiver raporu" (22 Eki'den beri kapalı, eski repoyu okuyordu): silindi; yerine `mihrinba-waiver-raporu` skill'i.

## 8b. Kararlılık (4 Kas araştırması)

Aynı kurallar (v7), aynı veri, 2,5 saat arayla iki çalıştırma (akşam pilot / gece başlangıç): 23 oyuncunun 14'ünde aynı kademe, 8'inde
bir kademe, 1'inde iki kademe fark. Tek fark: akşamki çalıştırmanın elinde önceki görüş ve oyuncu dosyası vardı, gece çalıştırması sıfırdan.
Sonuç: tek bir çalıştırmanın kademesi sınırdaki oyuncularda ±1 kademe gürültülü.
- Jalen Smith (Lock · Top 125, oysa rolü Claxton'ın yokluğundan, Claxton o hafta dönüyordu, son 4 sezon 170+): yorum kendi metniyle
  çelişiyordu; düzeltildi (Fade · Below 150). Yeni mantık kontrolü `role_from_returning`.
- Bilal Coulibaly (akşam Lock · Top 125 / gece Fade · Top 150): sınırda bir oyuncu. Veri Top 150'yi gösteriyor (düzeltilmiş sıra #150,
  son 3 sezonun en iyisi #135, kullanım 17.2 → 9.5, son 3 maç yedek ve bu Sarr sağlıklıyken başladı); Top 125 savunmadaki gelişimin
  kalıcı olmasını varsayıyor.
- Yeni mantık kontrolü `flip_no_new_data`: önceki görüşten beri maç yokken kademe değişiyorsa neden yazılmalı.
- Laboratuvar kapısı gürültü tabanını hesaba katıyor (`--replicate`, varsayılan %40); "sadece ifade" değişikliği bu tabanın üstünde kademe oynatmamalı.
- Plan (Y17): sınırdaki oyuncularda iki bağımsız çalıştırma; anlaşmazlık varsa üçüncüsü ve panelde "belirsiz" işareti.

## 9. Yol haritası ve eksikler

| # | İş | Eksen | Öncelik | Durum |
|---|---|---|---|---|
| Y1 | Bütün görüşleri etkin kurallarla yeniden yazdırma (40/çalıştırma) | ikisi | yüksek | çalışıyor; ~3 gün |
| Y2 | v8 adayı kapıdan geçerse terfi | ikisi | yüksek | aday ve anlık görüntü hazır; ilk iyileştirme turunda |
| Y3 | Mantık kontrollerinin veriyle çalışması: altın sete ctx kaydı (lab anlık görüntüsünden), golden logic yakalama oranı > 0 | mantık | yüksek | açık |
| Y4 | Üretimde mantık denetçisi örneklemi: haftalık 10 yorum, kör, Opus; sürüm başına mantık puanı | mantık | orta | açık |
| Y5 | 3'lük deneme sayısı: `espn.py` box satırına `tpa`; şans düzeltmesi 3P%'yi orana göre çeksin (şu an dakika başı isabet, rol değişimini şans sayıyor) | mantık | orta | açık (yeni satırlar için kolay; sezon başı satırları için yeniden çekim) |
| Y6 | Çaylaklar için şans düzeltmesi (kariyer yok → pozisyon / draft sırası ortalaması) | mantık | düşük | açık |
| Y7 | Dan'in "In-Season Rank Movement" sekmesi bu sezon güncelleniyorsa otomatik kaynak (sıra) | kaynak | orta | kontrol edilecek |
| Y8 | Yahoo API onayı → yahoo kaynağı otomatik (sıra + % sahiplik) | kaynak | orta | onay bekliyor |
| Y9 | Puanlamayı genişletmek (ligden 1–2 kişi, ya da haftalık rastgele 10 yorum) | ikisi | orta | Serhat'ın kararı |
| Y10 | Claude's take'in canlı siteye çıkması (şu an sadece dev): Y1 bitip görüşlerin çoğu etkin kurallardayken | – | orta | Serhat "proda aktar" der |
| Y11 | Sezon sonu arşiv etiketi + yeni sezon klasörü | – | düşük | Nisan |
| Y18 | **Lock fazla cömert** (4 Kas, Dan / Yahoo karşılaştırması): Top 125–150'deki oyunculara ve "değeri şişkin, sat" denen oyunculara da Lock veriyoruz (Wiggins rank 196 iken Lock · Top 150; Sheppard, Gillespie, boştaki Jay Huff). Aday kural: Lock = tier en az Top 100 ve sürdürülebilir üretim; altı → etiketsiz, "satılacak kadar şişkin" → yeni eylem (Sell-high) ya da Fade | mantık | yüksek | sonraki iyileştirme turu (v9 adayıyla birlikte lab) |
| Y19 | **Stream etiketi hiç kullanılmıyor** (272 görüşte 0): oyuncu başına bakışta haftalık takvim hesabı yapılmıyor. Stream'i Claude'un etiketlerinden çıkar; `team_advice.py` hesaplasın (maç başı değer × gelecek haftaki maç sayısı). Rental (sakat takım arkadaşının yerini dolduran) ayrı kalır | ikisi | orta | v9 adayıyla |
| Y20 | **Görüş kurgusu yeniden (Serhat 4 Kas kararı, v9):** etiketler (Lock / Rental / Stream / Stash / Radar / Fade) kalkar. Görüş üç alan: **Şimdi** (dönem içindeki beklenen sıra + dönemi: "Claxton dönene kadar", "bu hafta", sakatsa "dışarıda ~tarih"), **ROS** (sezonun geri kalanı; Şimdi'yle aynıysa tek değer), **Upside** (seviye + ihtimal düşük / orta / yüksek + ne olursa; sadece ihtimal ≥ orta ya da boştaysa gösterilir). Basamaklar: **Top 10 · Top 25 · Top 50 · Top 80 · Top 120 · Top 160 · 160+** (sıra ilerledikçe açılır). Eylem kelimesi yok (al / bırak sahiplik + değerden okunur; kadro çizgisi 14 × 10 = 140). Şut isabetinin normalden sapması ayrı gösterge değil, yorumda sebep olarak. Tarihçe: Lock fazla cömert (Y18), Stream kullanılmıyor (Y19), BBM 2 Kas notları: "X yokken" oyuncuları sezonluk sırayla aşağı itiliyordu | ikisi | yüksek | karar verildi; aday + lab |
| Y12 | `tiers_stable` eşiği (%10) ve kapı toleranslarını ilk 4 lab koşusundan sonra gözden geçir | – | düşük | açık |

## 10. Ürün yönü (Serhat 3 Kas: bireylere satılacak uygulama)

Hedef: giriş, kişiselleştirme (favoriler), Underwood'a yazılan sabah raporu gibi **kişiye özel tavsiye** uygulamada; ikinci pakette
haftalık rapor (röntgen gibi). Bugünkü tasarım buna şöyle bağlanır:

- **İki katman.** (1) *Tarafsız katman*: bu dosyadaki yorumlar, görüşler (etiket / kademe / dönem), değerlendirme. Herkese aynı,
  bugün G12 bunu koruyor. (2) *Kişisel katman*: kullanıcının kadrosu, lig ayarları (kategori, kilit, kadro büyüklüğü), favorileri
  → tarafsız görüşlerin üstüne "senin için al / bırak / oynat". Bugünkü `advisor/` (Underwood) bunun ilk örneği. Kişisel katman
  tarafsız katmanı değiştirmez, okur. G12 kişisel katmanda gevşer (giriş yapmış kullanıcıya kendi tavsiyesi), tarafsız katmanda kalır.
- **Lig formatı parametre olmalı.** Kurallar şu an bu lige yazılı (14 × 12, haftalık kilit, ~140 başlayan). Satılacak üründe kademe
  eşikleri ve "Stream işe yarar mı" lig ayarından gelmeli: talimatta "Lig" bölümü bir ayar bloğuna dönüşür (Y13).
- **Değerlendirme kişisel tavsiyeyi de ölçer.** Aynı motor (`take_eval.py`) "al" dediğimiz oyuncunun sonraki haftalarını, "bırak"
  dediğimizinkiyle karşılaştırabilir: satılabilir bir kanıt ("tavsiyelerimiz X puan kazandırdı") (Y14).
- **Veri katmanı.** Git'teki JSON dosyaları tek lig ve tek yazar için doğru; kullanıcı, giriş ve favoriler için bir veritabanı gerekir
  (kullanıcı başına kadro, ayar, favori, kişisel tavsiye geçmişi). Tarafsız katman (yorumlar, görüşler, değerlendirme) aynı biçimle
  oraya taşınabilir: `takestore` arayüzü (load / append) bu yüzden tek yerde (Y15).
- **Haftalık rapor paketi.** Röntgen hesapları (`site/rontgen/`) lig verisinden; kişiye özel sürüm: "senin haftan" + kaçırdığın
  hamleler + tavsiyelerin karnesi (Y16).

| # | İş | Öncelik |
|---|---|---|
| Y13 | Lig ayarı bloğu: kademe eşikleri, kilit tipi, kategori listesi talimata parametre olarak | ürün öncesi |
| Y14 | Kişisel tavsiyelerin değerlendirmesi: `team_advice.py` (14 takım, görüşlerden, panel → Teams) her gün `team_advice/` geçmişine yazıyor; "alınan bırakılandan iyi oynadı mı" ölçümü eklenecek. Sonra FAAB, kalan ekleme hakkı, pozisyon | ürün öncesi, kanıt için |
| Y15 | Veri katmanı kararı (kullanıcılar, giriş, favoriler, tavsiye geçmişi); tarafsız katmanın taşınması | ürün başlangıcı |
| Y16 | Kişisel haftalık rapor (röntgen tabanlı) | ikinci paket |
| Y17 | Kararlılık: sınırdaki oyuncularda iki bağımsız çalıştırma + oylama, panelde "belirsiz"; her lab koşusunda kontrolün ikinci çalıştırması | yüksek |
