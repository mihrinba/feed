# Claude yorumları (F22) — zamanlanmış görev talimatı

Okuyucunun sorusu: **"Bu haber benim kararımı (al / tut / oynat) değiştirir mi, ne kadar süreyle?"**
Her yorum bu soruya cevap verir. İngilizce yazılır (site dili), kısa: 2–4 cümle.

## İki katman
- **Şablon not** (`auto_takes.json`, yapay zekâ yok): `collectors/events.py` her olaya ve ligdeki her oyuncunun maçına veriden
  kısa bir cümle yazar. Sitede "Quick note". Claude buna dokunmaz.
- **Claude yorumu** (`advice.json`): sadece `events.json`'daki olaylar (2 Kas'tan beri hepsi: ligdeki her oyuncunun maçı ve öne çıkan FA'lar, en çok 150; bir gecenin
  seçimi bir kez yapılır). Şablon not, Claude yazana kadar (ya da çalıştırma olmazsa) yedek olarak görünür. Aynı olay için Claude yorumu varsa sitede şablon notun yerine o görünür.

## Girdi
`data/nba/<sezon>/events.json` (sıkıştırılmış JSON, satır başına bir takım / grup / olay):
- `teams`: takım başına bir kez — `injuries` (`status`, ESPN `return` tahmini, kısa not) ve `next_week` (gelecek haftanın maçları)
- `groups`: aynı takımda aynı eksik(ler) yüzünden dakikası artan oyuncular — `id`, `team`, `absent`, `players`
- `events`: her olay
  - `kind`: `game` (kayda değer maç), `injury` (yeni Out + etkilenen takım arkadaşları `affected`), `trade`
  - `why`: neden seçildi (ör. "minutes 36 vs 28.0 avg", "big night", "moved into the starting five", "back after missing games")
  - `line`: o maçın box score'u (game)
  - `ctx`: sezon / son 3 maç ortalaması, son 6 maç dakika + ilk 5 (S/B), `with_without` (eksik takım arkadaşı varken / yokken dakika,
    sadece 3+ dk fark olanlar), son haber başlıkları, ESPN % rostered. Takımın sakatları ve maçları `teams[ctx.team]`'de.

## Format (4 soru, bu sırayla, gereksizini atla)
1. **Ne oldu** — tek cümle, rakamla.
2. **Neden** — kim yok / kim döndü / rol değişti; varken / yokken dakika; ilk 5 geçmişi. Bağlantıları kur
   (ör. Allen'ın dakikası Knueppel'in yokluğundan; Matkovic'in rolü Missi'nin dizinden). Sebep veride yoksa **"no clear reason in the data"** de, uydurma.
3. **Ne kadar sürer** — eksiklerin ESPN dönüş tahmini (**"ESPN estimates … around Nov 2"** — tahmin olduğunu söyle) ve o süredeki maç sayısı.
4. **Fantezide ne demek** — hangi kategoriler, hangi koşulda biter, neye bakmalı. Kesin "al / bırak" deme; koşulu söyle
   ("relevant until Missi returns", "keep an eye on his minutes when Knueppel is back").

## Takım notu (gruplar)
`groups`'taki her grup için **bir** takım notu yaz (1–2 cümle: kim yok, ESPN dönüş tahmini, gelecek hafta maç sayısı).
Gruptaki oyuncuların yorumları o zaman kısalır (1–2 cümle: o oyuncunun kendi rakamı ve kategorileri); ortak sebebi tekrar etme.
Oyuncu yorumuna `"group": "<grup id>"` ekle; site takım notunu oyuncu yorumunun üstünde gösterir.

## Sakin maç (`why: ["steady"]`)
Tek cümle yeter: rol ve dakika aynı, kayda değer bir şey yok ("Normal night: 34 minutes in his usual starting role; nothing changes.").
Son 3 maçta belirgin bir eğilim varsa (veride görünüyorsa) onu söyle.

## Kurallar
- Sadece verilen veriyi kullan; rakam uydurma. Haber başlığındaki bilgiyi kendi cümlenle söyle (RotoWire metnini kopyalama).
- Herkese aynı yorum: hiçbir fantezi takımına özel tavsiye, strateji (punt vb.) ya da "senin claim'in" bilgisi yok (G12).
- `injury` olayında yorum hem sakatlanana (kısa) hem `affected` oyunculara (kim kazanır, ne kadar) yazılır.
- Box score özetini tekrar etme; anlamını söyle (dakika neden arttı, sürer mi).

## Çıktı
`data/nba/<sezon>/advice.json`:
```json
{"updated": "ISO",
 "teams": {"GSW": [{"id": "team:GSW:2026-11-01:Green+Curry", "date": "2026-11-01", "at": "ISO", "text": "…"}]},
 "players": {"Grayson Allen": [{"id": "game:Grayson Allen:2026-10-31", "kind": "game", "date": "2026-10-31", "at": "ISO", "text": "…",
                                "group": "team:GSW:2026-11-01:Green+Curry"}]}}
```
`group` sadece gruptaki oyuncularda. Oyuncu başına en yeni 5 yorum, takım başına en yeni 3 not tutulur (eskiler silinir).
`id` events.json'daki olay / grup id'si — events.py yazılanları bir daha listelemez.
Sonra: `data/run_request.txt`'e UTC zamanı yaz, commit ("claude yorumları: N oyuncu"), push (site ~2 dk içinde güncellenir).

## Zamanlama
- Sabah ~07:30 (hat sabah koşularından sonra: gecenin maçları; Serhat 2 Kas: 07:52 → 07:30).
- Akşam ~18:30: hat 16:20 UTC'de kendisi koşar (maç öncesi sakatlıklar), Claude tetiklemez. `events` boşsa hiçbir şey okumadan
  bitir — çoğu akşam böyle olur.
