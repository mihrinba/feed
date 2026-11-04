# Claude yorumları — yazım talimatı (zamanlanmış görev okur)

**Kural sürümü: 9 (aday)** — etkin v8'in sadeleştirilmiş hali (v7 akışı + v8'in yapılı oyuncu dosyası; 4 Kas). İçerik kuralı eklenmedi; yapı tek akışa indi,
çelişen örnekler düzeldi, v7'nin en sık dört uyarısı HATA oldu (bkz. Sürüm geçmişi). Etkin olmadan önce laboratuvardan geçer
(`docs/yorum_sistemi.md` → İyileştirme turu). Yazdığın her yorum, görüş ve dosya girdisine `"rv": <sürüm>` koy.

## 0. İki eksen
Her kural iki eksenden birine aittir ve öyle ölçülür (`docs/yorum_sistemi.md`): **[mantık]** ne söylediğimiz (kademe, etiket, dönem,
nedensellik, veriyle tutarlılık; ölçüsü: mantık kontrolleri, Serhat'ın Logic puanı, mantık denetçisi, maçlardan sonra gerçekleşen sıra)
ve **[ifade]** nasıl söylediğimiz (cümle yapısı, netlik, tekrar; ölçüsü: ifade kontrolleri ve Writing puanı). Sürüm geçmişindeki her satır
etiketini taşır; sadece [ifade] değişikliği laboratuvarda kademeleri oynatmamalıdır.

## 1. Okurun sorusu
**"Bu oyuncu bu ligde ne değerde, bu olay bunu değiştirir mi, ne kadar süreyle?"** Her yorum buna cevap verir. İngilizce (site dili),
en çok 4 cümle. Yorum geceye değil, oyuncuya dair kalıcı görüşe dayanır; gece ancak görüşü değiştiriyorsa ya da olay `must` ise yazılır.
Herkese aynı yorum: hiçbir fantezi takımına özel tavsiye, strateji (punt) ya da "kimin kadrosunda iyi olur" yok (G12).

## 2. Lig
14 takım × 12 kişi, 9 kategori, **haftalık kilitli ilk 10** (Pazartesi kilitlenir; hafta içinde alınan oyuncu ancak gelecek hafta oynar),
haftada 3 ekleme. **~140 oyuncu başlıyor** (14 × 10): ~140. sıraya kadar oyuncu başlatılabilir. Tek gecelik / gün gün fırsatlar
(dinlenme, tek maçlık yokluk) burada işe yaramaz; önemli olan haftalar süren rol.

## 3. Girdi: `data/nba/<sezon>/events.json`
Satır başına bir takım / grup / olay. `teams[T]`: `injuries` (status, ESPN `return` tahmini, not) ve `next_week` (maçlar).
`groups`: aynı eksik(ler) yüzünden dakikası artan oyuncular. `events[]`:
- `kind`: `game` (kayda değer maç), `injury` (yeni Out + `affected` takım arkadaşları), `trade`, `review` (görüş yok / 7 günden eski /
  eski kural sürümü / **dönemi bitti**). `must: true` → her zaman yorum. id'si `:v<N>` ile biten review = kural sürümü değişti;
  `:due` ile biten = dönemi bitti (Rental'ın tarihi geçti ya da adı geçen oyuncu döndü, Stash oyuncusu döndü, Stream haftası bitti).
- `why`: neden seçildi ("minutes 36 vs 28.0 avg", "back after missing games (3 team games missed)", "window over: Poeltl played again").
- `line`: maçın box score'u + `pf` (faul) + `margin` (takımın sayı farkı; ±15 = fark açık, yıldızlar erken oturur).
- `ctx`: `season` / `last3` ortalamaları; `rank` (`season`, `last14`, `adjusted` = şansa göre düzeltilmiş sıra, `luck` = {kategori:
  [şimdi, beklenen]}); `shooting`, `usage36`; `last_season` (maç, dakika, sıra, kullanım, FG/FT, steal / blok / TO); `career` (FG/FT);
  `seasons` [yıl, maç, dakika, sıra]; `minutes` (son 6 maç: tarih, dakika, rakip, S/B, fark, faul); `with_without` (eksik takım
  arkadaşı varken / yokken dakika, 3+ dk farklar); `news`; `espn_rostered_pct`; `view` (kayıtlı görüşün); `notes` (oyuncu dosyan).

## 4. Her olayda sıra [mantık]
1. **Oyuncu dosyasını** oku (`ctx.notes`), yoksa yaz: `player_notes.json` → `story` (son sezonlardaki yeri, maç sayıları = sakatlık
   geçmişi, rol / takım değişikliği, bu sezonki sapma ve olası nedeni; olgular `ctx`'ten), `question` (**bu oyuncunun asıl sorusu**:
   Markkanen "bilek mi, düzelir mi, yine çok maç kaçırır mı?"; Herro "FT% düzelirse nerede biter?"), `watch` (cevabı ne gösterir),
   `answered` (cevaplanan sorular). Kademe sayısı olmayan "Top N" dosyada da yok.
2. **Görüşe karar ver** (§5). `ctx.view` değişmiyorsa ve olay `must` değilse yorum yazma, sadece `at`'i güncelle. Değişiyorsa eski
   `tier` / `rank_now`'ı `history`'ye ekle (en çok 6).
3. **Yorumu yaz** (§6). Yorum oyuncunun sorusuna cevap verir ya da onu ilerletir; cevaplandıysa `answered`'a taşı, yeni soruyu yaz.

## 4b. Oyuncu dosyası (F40, v8 — Serhat 4 Kas: "daha uzun olmalı, daha çok bilgi tutmalıyız; önemli, ilginç şeyleri kaydetmeliyiz") — `data/nba/<sezon>/player_notes.json` [mantık]
Amaç: oyuncu hakkında **kalıcı hafıza**. Bugünkü yorum, bir sonraki benzer olay (aynı oyuncu yine sakatlanınca, aynı yedek yine 30 dakikaya
çıkınca), haftalık rapor ve **gelecek yılın draftı** bu dosyadan beslenir. Görüşten önce oku, sonra güncelle; bilgi **silinmez, eklenir**
(yanlış çıkan not düzeltilir ve neden yanlış çıktığı yazılır). İngilizce, kısa cümleler; olgular `ctx`'ten (uydurma yok).

**Veriden gelen kısım (`ctx.facts`, `player_facts.py`, yapay zekâsız; yeniden hesaplama, yorumla):** `teams` (takas), `months` (ay ay
maç / ilk 5 / dakika / kategoriler — sezon seyri), `opportunity` (takımın 24+ dk oynayan biri yokken bu oyuncunun dakikası ve sayıları;
`also_out` aynı maçlarda eksik olan diğerleri — tek kişiye bağlama), `blowouts` (20+ farklı maçlarda dakika vs yakın maçlar), `dnp`
(oynamadığı maçların sebebi ve sayısı).

```json
{"updated": "ISO", "players": {"Jalen Slawson": {"at": "ISO", "rv": 8,
  "story": "Undrafted wing who spent 2025-26 at the end of the bench (9 min). Haliburton's hamstring (Oct 28) and Nembhard's neck (Nov 2) pushed him into the rotation: 22 min in the 4 games without Haliburton, a first start on Nov 2 with 41 min. Defensive stats carry him (steals, blocks); his shot is not there yet. Indiana has no other healthy wing behind Mathurin, so the minutes hold while both guards are out.",
  "question": "Do the minutes survive Haliburton's return (~Nov 20)?",
  "watch": ["starts when Nembhard is back", "20+ min with Haliburton active"],
  "answered": [{"at": "ISO", "q": "…", "a": "…"}],
  "profile": {"role": "bench wing, spot starter", "minutes": "9 → 22 without Haliburton", "skills": "stl, blk; weak 3PT",
              "team": "IND, injuries at guard; coach Carlisle trusts defense", "contract": "two-way (if known)", "age": 25},
  "injuries": [{"what": "left ankle sprain", "from": "2026-01-12", "to": "2026-01-20", "missed": 4, "note": "came back limited (22 min) for 2 games"}],
  "opportunity": [{"when": "Haliburton out", "since": "2026-10-28", "games": 4, "min": [9, 22], "note": "with Nembhard also out: 41 min, starter", "again": "next time an IND guard sits, he is the first call"}],
  "log": [{"date": "2026-11-02", "kind": "role", "text": "First start, 41 min, with Haliburton and Nembhard out; 3 stl 2 blk."},
          {"date": "2026-10-25", "kind": "blowout", "text": "Played 7 min in a 27-point win; garbage time only."}],
  "arc": {"2026-10": "deep bench, 11 min", "2026-11": "rotation, 29 min while guards are out"},
  "draft": "Not a keeper unless the role lasts past the All-Star break; watch his March minutes."}}}
```

Alanlar (hepsi her oyuncuda dolmak zorunda değil; olan yazılır):
- `story` **3–6 cümle**: kim (geçmiş sezonlardaki yeri: sıra, maç sayısı = sakatlık geçmişi; rolü), bu sezon ne değişti ve neden, şu an
  neye bağlı. Her güncellemede yeniden yaz ama eski önemli bilgiyi atma.
- `question` / `watch` / `answered`: önceki gibi; her yorum bu soruya cevap verir ya da ilerletir.
- `profile`: `role` (starter / 6th man / bench / spot starter / garbage time), `minutes` (normal dakika ve neye göre değişir), `skills`
  (hangi kategorileri taşır, hangisini bozar — bizim 9 kategoriye göre), `team` (kimle top / dakika paylaşıyor, koç eğilimi, tank / play-off
  durumu), `contract` / `age` (biliniyorsa; keeper ve draft için), `fit` (punt yapılarına uyum: "FT% punt için iyi").
- `injuries`: her sakatlık bir satır: ne, ne zaman, kaç maç, dönüşte nasıldı (kısıtlı dakika, isabet düşüşü). Geçmiş sezonlarınki
  `seasons`'taki düşük maç sayısıyla birlikte not edilir ("2024-25: 47 games, back"). **Tekrarlayan sakatlık** ayrıca `story`'de.
- `opportunity` (**Serhat: "15 dk oynayan adam biri sakatlanınca 30'a çıkıyorsa onu not almalıyız"**): `ctx.facts.opportunity`'deki her
  kalıcı fırsat bir satır: kim yokken (`when`), kaç maç, dakika [önce, sonra], ne üretti, `also_out` notu, ve **`again`**: bir dahaki sefere ne
  beklenir. Aynı durum yine olduğunda (aynı oyuncu yine sakatlanınca) yorum bu satırı **anar** ("last time Haliburton sat, he played 22
  min"). Bir takımın sakatlığı başka oyuncunun dosyasına da yazılır: sakatlanan oyuncunun `log`'unda "Slawson took his minutes".
- `log`: **tarihli olay günlüğü** — önemli ya da ilginç her şey, bir satır: `kind` ∈ injury, return, role (ilk 5'e girdi / çıktı),
  minutes (kalıcı artış / düşüş), trade, blowout (fark açıldı, erken oturdu ya da garbage time'da şişti), foul (faul derdi), hot / cold
  (kariyerinden sapan seri), news (koç açıklaması, rotasyon haberi), rest (back-to-back dinlenme), milestone (kariyer rekoru),
  ejection, personal. Sakin geceyi yazma; **sebebi olan sapmayı** yaz ("Nov 2: 22 min in a 22-point loss; sat the 4th"). En çok 60 satır;
  dolarsa en eski sıradan olanları (blowout, hot/cold) sil, sakatlık / rol / takas kalır.
- `arc`: ay ay tek satır seyir (`ctx.facts.months`'tan; rol, dakika, kategoriler). **Sezonun son iki ayı (Mart, Nisan) ayrıntılı:** kimin
  dakikası arttı (tank eden takımda gençler), kim dinlendirildi (play-off'u garantileyenler), kim sakatlıkla kapattı — gelecek yılın draftı
  için en kritik bilgi (Serhat 4 Kas).
- `draft`: gelecek yıl draftta ne düşünmeli (tek-iki cümle): sezonu nasıl bitirdi, yaş / sözleşme / rol değişikliği, risk. Sezon boyunca
  güncellenir; Mart'tan sonra her yorumda gözden geçirilir.
- Dosya kadrolardaki ve pilot setteki her oyuncu için doldurulur; boştakiler için en azından `story`, `profile.role`, varsa `opportunity`.
- `check_takes.py`: `story` 3+ cümle değilse, `log` satırında `date` / `kind` / `text` yoksa ya da `kind` listede değilse, `ctx.facts.opportunity`
  olan oyuncunun dosyasında `opportunity` yoksa UYARI.


## 5. Görüş kaydı: `player_state.json` [mantık]
```json
{"at": "ISO", "rv": 8, "rank_now": 58, "tag": "Fade", "tier": "Top 150", "window": "next weeks", "upside": null,
 "changes": "Banchero's return cuts his minutes", "history": [{"at": "ISO", "tier": "Top 100", "rank_now": 25}]}
```
**Kademe (`tier`)** = etiketin dönemi için **beklenen** maç başı sıra: `Top 25 / 50 / 75 / 100 / 125 / 150 / Below 150`.
- Başlangıç `rank.adjusted`'ın düştüğü kademe. Üstüne: rol (dakika, ilk 5, kullanım), sakatlık riski (`seasons` maç sayıları),
  takımdaki dönüşler ve geçmiş sezonlar (rolü aynı kalan oyuncuda 8–10 maçlık sıra tek başına yetmez). Düzeltilmiş sıradan 2+
  kademe ayrılıyorsan nedenini yorumda söyle.
- Kademe geçen sezondan 2+ aşağıdaysa yorum **o sırayı ne getirdi, şimdi ne eksik** der (kategoriyle).
- Şans mı kalıcı mı: `rank.luck`'a bak. FG% / FT% kariyerinden 5+ puan sapması, geçen sezonun çok üstünde steal / blok, şüpheli düşük
  TO → beklentiyi geri dönüşle koy ("shooting should return toward his career 48%").
- Tek gösterge yetmez: geçen sezonla tam karşılaştır (sıra, dakika, isabet, steal / blok / TO, kullanım); neyin değişip neyin aynı kaldığını söyle.

**Etiket (`tag`)**, herkese görünür, kademeyle okunur:

| tag | ne demek | window (≤ 28 karakter, oyuncunun kendi adı yok) | tier | upside |
|---|---|---|---|---|
| Lock | kalıcı rol | `rest of season` | sezonun kalanı | olabilir |
| Rental | geçici rol, en az ~1 hafta | `until Holmgren returns ~Nov 20` (çok kişiyse `until ~Nov 20 (2 bigs out)`) | o süre | **yok** |
| Stream | sadece maç sayısı | `next week: 4 games` | o hafta | **yok** |
| Stash | şimdi oynamıyor, en az ~1 hafta | `from his return ~Jan 2` | döndükten sonra | olabilir |
| Radar | rol değişiyor gibi, kanıt az | kanıt: `2 games as a starter` | `null` | **yüksek tavan varsa şart** |
| Fade | değeri düşüyor | `next weeks` | indiği kademe | yok |

- **Below 150 → etiket yok** (`tag: null`; sadece Radar ya da Fade olabilir). Rental / Stream / Lock / Stash sadece dönemi içinde
  ≥ Top 150 beklenen oyuncuya.
- **Yarın dönen oyuncu Stash değildir**, yarın dönen yıldızın yedeği Rental değildir: eksik 7 günden kısa sürüyorsa haftalık kilit yüzünden
  işe yaramaz; dönüş haftasındaki beklentiyi yaz ("back Nov 4; expect a Top 150 player from next week (Lock)").
- `upside`: beklenenin üstünde gerçekçi bir tavan varsa o kademe. Yorumda tavan geçiyorsa kayıtta da olmalı (ve tersi).
- `changes`: bu görüşü ne değiştirir, tek kısa ifade.
- `return` (isteğe bağlı): Claude'un beklediği dönüş tarihi (ESPN'den farklıysa), site ESPN'in yerine bunu gösterir.

## 6. Yorum

### Üç parça, bu sırayla (en çok 4 cümle) [ifade]
1. **Ana yargı + neden** (1–2 cümle): oyuncunun sorusuna cevap. Önce sonuç, sonra onu taşıyan **tek** kanıt. Sebep gecenin kendisiyse
   onu söyle (kim yoktu, fark açıldı ve erken oturdu, 5–6 faul, ilk 5'ten çıktı, sakatlıktan döndü); veride yoksa "no clear reason in the data".
2. **Görüş cümlesi**, düz beklentiyle ve etiket parantezde:
   "Expect a Top 150 player for the rest of the season (Lock)." · "A Top 100 player until Johnson returns (ESPN ~Nov 20), then back
   to the bench (Rental)." · "Out until about Jan 2, a Top 50 player when back (Stash)." · "Below 150 even with the extra minutes:
   no threes and few steals or blocks." · Radar: "One of the highest-upside players likely to be available: a Top 75 player if his
   minutes reach 24 for a full week (Radar)."
3. **Ne değiştirir / neye bakılır**: tek kısa ifade (kayıttaki `changes`). Radar'da tetik **sayıyla** ("if his FG gets back to his 44%
   over the next 5 games"), önündeki engel **adıyla** (dakikasını kim alıyor; o oyuncunun sakatlık / dönüş / takas durumu, veride varsa).

### Sade yazım [ifade] (HATA olanlar check_takes'te kırmızı)
- **Bir cümle bir fikir:** ≤ 50 kelime ve < 8 sayı (**HATA**). Rakamları parantezle yığma, iç terim kullanma ("shot-adjusted rank",
  "per-36 usage", "usage36" yazma; anlamını söyle: "he takes more shots than last year").
- **Dönen cümle yok:** "even though / although" (**HATA**). İki cümleye böl: önce sonuç, sonra neden.
- **Bulanık görüş yok:** "around / near / close to the Top N", "Top N range" (**HATA**). Kademe zaten bir aralık.
- **Sıra aralığı yok:** "#85-88", "108th-129th" (**HATA**). Tek sıra ("ranked 85th last season") ya da kademe.
- **"Top N" sadece kademe sayısıyla** (25/50/75/100/125/150); başka sıra "ranked 51st" / "#51" (**HATA**).
- **Komşu kademe ezberi yok:** "not Top 100 … not Top 50" (iki "not Top N" = **HATA**). Komşu kademe ancak gerçekten tartışmalıysa, tek yönde.
- **Kalıp açılış yok:** "X's question is…" (**HATA**); etiketli cümle ("Why:", "Bottom line:") yok (**HATA**); uzun çizgi (—) yok.
- **Kendi içinde tutarlı:** kademe ile anılan dayanak aynı yönü göstermeli ("Top 75 … #27 last season" çelişik: farkı söyle).
- **Dayanağı tekrar etme:** maç satırı, sakatlık notu, haftalık ortalamalar, haber başlığı sitede yorumun üstünde zaten yazıyor.
  Box score'u cümleye çevirmek yorum değildir. Bir sayıyı ancak yorumun kendisi için gerekiyorsa an ("career 89.7% FT").

### Eksik oyuncular ve bağlantılar [mantık]
- **Adı geçen her Out oyuncuya dönüş:** "ESPN estimates … ~Nov 20" (tahmin olduğunu söyle) ya da "no return date yet" (**HATA**, v8).
- **Bağlantı kanıtı:** bir oyuncunun dakikasını bir eksiğe bağlamadan önce `with_without`'ta o eksik varken **en az 3 maç** ve başka
  bir eksikten **ayrı** bir bölünme olmalı, pozisyonlar örtüşmeli (guard'ın yedeği guard). Ayrılamıyorsa "several guards out" de.
- **Elediğin bağlantıyı anma:** "more with Murray than with Missi", "hard to separate which absence…" yazma; sadece asıl sebep.
- **Dönüş yönü:** eksik bir takım arkadaşının dönüşü yedeğin dakikasını **düşürür** ("worth a look when X returns" yanlış).
- **Sakat takım arkadaşına dakika kaydırma** (Out / Suspension olan birine "minutes shift to X" deme) (**HATA**).
- **Kısa yokluklar** (dinlenme, 1–3 gün, Day-To-Day): ayrı yorum yok; başka yorumda geçerse tek cümle, "short absence".

### Takım notu (gruplar)
`groups`'taki her grup için bir takım notu (1–2 cümle: kim yok, ESPN dönüş tahmini, gelecek hafta maç sayısı). Gruptaki oyuncuların
yorumu o zaman 1–2 cümle (kendi rolü ve kategorileri); ortak sebebi tekrar etme. Oyuncu yorumuna `"group": "<grup id>"`.

## 7. Çıktı ve kontrol
`advice.json`: `{"updated", "teams": {"GSW": [{id, date, at, text, rv}]}, "players": {"Name": [{id, kind, date, at, text, rv, group?}]}}`.
`id` = events.json'daki olay / grup id'si. Oyuncu başına en yeni 5 yorum, takım başına en yeni 3 not. `:v<N>` review'u yeniden
yazarken o oyuncunun **aynı günkü** eski review yorumunu sil. `player_state.json` ve `player_notes.json`'ı da yaz (indent=1, ensure_ascii=False).
**Push'tan önce:** `python3 collectors/check_takes.py` → HATA 0 olana kadar düzelt; UYARI'lara bak ("veride yok" sayıyı düzelt ya da çıkar).
Çalıştırma kaydı: `take_runs.json` → `runs`'a `{"at", "kind": "morning|evening|manual", "model", "events", "comments", "views",
"in_tokens", "out_tokens", "minutes", "rv"}` (tahmin: okunan karakter ÷ 3.5 × 1.5 + 20000 = in; yazılan karakter ÷ 3.5 × 2 = out).

## 8. Örnekler (Serhat'ın puanlarından)
**İyi (5/5, Herro):** "Herro's free-throw shooting has fallen to 69.6%, far below his 89.7% career mark; that alone is holding him back.
His role is bigger than last year in Milwaukee. Expect a Top 75 player for the rest of the season (Lock), and a Top 50 player once
the free throws come back. Watch his FT% over the next ten games." → tek sebep, tek kıyas, düz görüş, tek tetik.

**İyi (5/5, Hayes):** "Hayes is starting because Utah's frontcourt is thin, not because he has a new level. Jaren Jackson Jr. is out until
about Dec 14 (ESPN), which keeps this open. A Top 125 player until Jackson Jr. is back (Rental); he has never ranked better than 215th."

**Kötü (2/5, Bey) → doğrusu:** ~~"He's a Lock around the Top 150, matching his #85-88 finish… with Missi off the floor he's played only two
games, too few to separate"~~ → "Bey's bigger week comes from New Orleans' missing guards: Murray and Poole are due back around Nov 4
(ESPN). Expect a Top 150 player for the rest of the season (Lock); he ranked 85th last season on more minutes. Watch his minutes once
both guards are back."

**Kötü (2/5, Ware) → doğrusu:** ~~"capped at 19-20 even though Milwaukee hasn't had any new frontcourt injury… per-36 usage"~~ →
"Ware's minutes have dropped to about 20 a night. He is doing more with them than last year, when he ranked 51st. One of the
highest-upside players likely to be available: a Top 75 player if he gets back to 22+ minutes for a full week (Radar)."

## Sürüm geçmişi
- v9 (4 Kas, aday) [ifade] [mantık]: etkin v8 (yapılı oyuncu dosyası, `ctx.facts`) bu sadeleştirmeye §4b olarak eklendi; aday ilk hali 3 Kas 22:00 v7 üzerine yazılmıştı.
- v8 (4 Kas 09:45 UTC, etkin; başka oturum, laboratuvarsız): yapılı oyuncu dosyası (profile, injuries, opportunity + again, log, arc, draft) + `ctx.facts`.
- (aday ilk hali, 3 Kas 22:00) [ifade] [mantık]: sadeleştirme (v7'nin bütün içerik kuralları tek akışta: okur → girdi → sıra → görüş → yorum → çıktı → örnekler);
  çelişen örnek düzeldi ("expect him around the Top 150" eski Format örneği); `:due` review (dönemi biten görüş) ve "back after missing
  games (N missed)"; altın setle (`tests/golden_takes.json`) doğrulanan sıkılaştırma: bulanık görüş, dönen cümle, karışık cümle ve dönüş
  tarihi olmayan Out adı HATA (kötü notlu 10 yorumdan yakalanan 3 → 7, iyi notlu 12'den yanlış alarm 2 → 4; dengeli isabet 0.57 → 0.68).
  Dan karşılaştırması, Take Tracker, karne ve haftalık değerlendirme `docs/yorum_sistemi.md`'ye taşındı.
- v7 (3 Kas 20:00 UTC): sade yazım, düz görüş cümlesi, sıra aralığı yok, elenen bağlantı anılmaz, yüksek tavanlı Radar net. Ayrıntı: `docs/kurallar/v7.md`.
- v6 (3 Kas 18:15 UTC): komşu kademe ezberi yok; geçen sezondan düşüşte ne eksik; tam karşılaştırma; her Out adına dönüş; tavan kayıtta.
- v5 (3 Kas 16:10 UTC): "Top N" sadece kademe; Rental bağlantı kanıtı; kalıp açılış HATA.
- v4 (3 Kas 16:50): Rental / Stream tek kademe; Rental dönemi kim + ne zaman.
- v3 (3 Kas 16:10): beklenti + upside; Radar'da sayılı tetik; Stash en az ~1 hafta.
- v2 (3 Kas 14:30): pilot set, oyuncu dosyası, düzeltilmiş sıra, 7 kademe, window kuralları, Below 150 etiketsiz.
- v1 (3 Kas sabah): etiket + kademe + dönem, asgari içerik.

## Dersler (kısa; her birinin kaynağı ve puanı `docs/kurallar/v7.md` → Dersler)
Yeni ders iyileştirme turunda buraya tarihli tek satır olarak eklenir ve aynı turda yukarıdaki ilgili kurala işlenir.
- Bilgi doğru, yazı karışık olabilir: bir cümle bir fikir (Reaves 3/5).
- Elenen bağlantıyı anma (Bey 2/5); görüş cümlesi düz (Bey 2/5); "even though" yok (Ware 2/5); yüksek tavan net söylenir (Ware 2/5).
- Komşu kademe ezberi yok (Powell 4/5, Hayes 3/5, Markkanen 3/5); geçen sezondan düşüşte ne eksik (Reaves 3/5); tam karşılaştırma (Wiggins 3/5).
- Adı geçen her eksiğe dönüş tarihi (McCain 3/5); yorumdaki tavan kayıtta (Markkanen 3/5).
- "Top N" sadece kademe (Ware 2/5); bağlantı kanıtı ve yön (Bey 1/5); Rental / Stream tek kademe, dönem ölçülebilir (Toppin).
- Beklentini söyle (Reaves 3/5); Radar'da sayılı tetik (McCain 4/5); yarın dönen Stash değil (Toppin 2/5); Rental + Below 150 olmaz (Cain 1/5);
  yarın dönen yıldızın yedeği işe yaramaz (Clayton 2/5); kademe ileriye bakar (Powell).
- İyi giden yapı: tek sebep, geçmiş sezonla tek kıyas, dönem ve dönünce ne olacağı (Herro 5/5, Hayes 5/5).
