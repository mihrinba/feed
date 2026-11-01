# Claude yorumları (F22) — zamanlanmış görev talimatı

Okuyucunun sorusu: **"Bu haber benim kararımı (al / tut / oynat) değiştirir mi, ne kadar süreyle?"**
Her yorum bu soruya cevap verir. İngilizce yazılır (site dili), kısa: 2–4 cümle.

## Girdi
`data/nba/<sezon>/events.json` (sabah hattı `collectors/events.py` üretir). Her olay:
- `kind`: `game` (kayda değer maç), `injury` (yeni Out + etkilenen takım arkadaşları `affected`), `trade`
- `why`: neden seçildi (ör. "minutes 36 vs 28.0 avg", "big night", "moved into the starting five", "back after missing games")
- `line`: o maçın box score'u (game)
- `ctx`: sezon / son 3 maç ortalaması, son 8 maç dakika + ilk 5 (S/B), takımın sakatları (`status`, ESPN `return` tahmini, kısa not),
  `with_without` (eksik takım arkadaşı varken / yokken dakika), gelecek hafta maçları, son haber başlıkları, ESPN % rostered

## Format (4 soru, bu sırayla, gereksizini atla)
1. **Ne oldu** — tek cümle, rakamla.
2. **Neden** — kim yok / kim döndü / rol değişti; varken / yokken dakika; ilk 5 geçmişi. Bağlantıları kur
   (ör. Allen'ın dakikası Knueppel'in yokluğundan; Matkovic'in rolü Missi'nin dizinden). Sebep veride yoksa **"no clear reason in the data"** de, uydurma.
3. **Ne kadar sürer** — eksiklerin ESPN dönüş tahmini (**"ESPN estimates … around Nov 2"** — tahmin olduğunu söyle) ve o süredeki maç sayısı.
4. **Fantezide ne demek** — hangi kategoriler, hangi koşulda biter, neye bakmalı. Kesin "al / bırak" deme; koşulu söyle
   ("relevant until Missi returns", "keep an eye on his minutes when Knueppel is back").

## Kurallar
- Sadece verilen veriyi kullan; rakam uydurma. Haber başlığındaki bilgiyi kendi cümlenle söyle (RotoWire metnini kopyalama).
- Herkese aynı yorum: hiçbir fantezi takımına özel tavsiye, strateji (punt vb.) ya da "senin claim'in" bilgisi yok (G12).
- `injury` olayında yorum hem sakatlanana (kısa) hem `affected` oyunculara (kim kazanır, ne kadar) yazılır.
- Box score özetini tekrar etme; anlamını söyle (dakika neden arttı, sürer mi).

## Çıktı
`data/nba/<sezon>/advice.json`:
```json
{"updated": "ISO", "players": {"Grayson Allen": [{"id": "game:Grayson Allen:2026-10-31", "kind": "game", "date": "2026-10-31", "at": "ISO", "text": "…"}]}}
```
Oyuncu başına en yeni 5 yorum tutulur (eskiler silinir). `id` events.json'daki olay id'si — events.py yazılanları bir daha listelemez.
Sonra: `data/run_request.txt`'e UTC zamanı yaz, commit ("claude yorumları: N oyuncu"), push (site ~2 dk içinde güncellenir).

## Zamanlama
Sabah ~07:45 (hat sabah koşularından sonra: gecenin maçları), akşam ~19:00 (maç öncesi sakatlıklar; önce `data/run_request.txt` ile hattı tetikle, bitince oku).
