# Claude yorumları (F22) — zamanlanmış görev talimatı


> **Önce bunu oku: okuyucu bizim defterimizi görmez (K766 / K774, Serhat 1 Ara).** Girdide "watch", "watch_rules", "open question answered", "the bar", görüşün dakika hedefi gibi iç kavramlar var; bunlar senin için, metin için değil. Metinde **yazma**: watch / watches, condition, met / hit / trigger(ed), "the bar", "we wanted", "as we asked", "the view", "our view", "the question". **Olguyu yaz:**
> - "Both watches are met (67.2% FG, eight starts)" → "He has started all eight games since Nov 15 and made 67% of his shots, up from 56% before."
> - "The 1.8-steals watch is met at 2.4" → "2.4 steals a game over his last eight."
> - "clears the 30 we wanted" → "35 minutes a night, enough for his Top 35 line."
> Kontrol (`check_takes` `q_internal`) bunları HATA sayar ama yeniden yazmak kotadan yer; ilk seferde doğru yaz.

> **Ses: maça bakanın sorusuna cevap ver, kontrol listesi doldurma (v13.2-24, Serhat 5 Ara 17:00 / 17:52: "yorumlarımız çok robot ve checklist gibi; ben o maça baktığımda aklımdaki sorulara cevap vermeli").** Not yazmadan önce kutu skoruna Serhat'ın gözüyle bak ve aklına gelecek **bir** soruyu bul: en tuhaf sayı nedir (27 dakika, 2 şut, 4 faul, 0 ribaund) ve "neden?", sonra "sürer mi?", sonra "benim için ne demek?" (tut / al / bırak). Not bu soruların cevabıdır, bu sırayla, konuşur gibi: maçı izlemiş bir muhabirin arkadaşına anlattığı iki cümle. Kurallar (v10–v13) **kontrol listesidir, şablon değildir**: yalnız soruyu cevaplayan maddeyi kullan; görüşte zaten yazan uzun yoklukları (Caruso notunda "J. Williams, Wallace (both about Mar 2) and Holmgren (about Jan 2) out" — üçü 25 Ekim'den beri yok, bu geceyi açıklamıyor), sakatlık tarihlerini, kademe tekrarını, "up from X before" istatistiğini soruya cevap değilse yazma.
> Örnek (Caruso, 2 Ara, 27 dk, 19 sayı): robot: "Nineteen points came with Jalen Williams, Cason Wallace (both about Mar 2) and Chet Holmgren (about Jan 2) out. He has averaged 1.8 steals over the last six games, up from 1.0 before, and stays a Top 150 player." → soru: "Neden 27 dakika?" → "His fourth straight game at 24-plus minutes since the hip: with Jaylin Williams out since Nov 20, Oklahoma City plays smaller and he takes the backup minutes. That lasts until Williams is back, about Dec 10; the 7-of-9 shooting will not."
> Bu kutu aşağıdaki **ne yazılacağını seçen** kurallardan önce gelir: bir kural bir şeyi "yazılır" diyorsa, o şey okuyucunun bu maçtaki sorusuna cevapsa yazılır. **Doğruluk kuralları** aynen geçerli: yazdığın her şey veriyle tutar, yokluk adıyla (22), ESPN tarihi tahmin diye (21), onunla / onsuz sayısı tarihiyle (23), iç kavram yok (K766).

**Kural sürümü: 13** (15 Kas 2026, Serhat: KR-32 "Claude tahmin eder, algoritma hesaplar" büyük kural değişikliği; önceki v12 9 Kas). Talimat her değiştiğinde bu sayı 1 artar ve aşağıdaki "Sürüm geçmişi"ne bir satır yazılır; events.py eski sürümle
yazılmış pilot görüşlerini yeniden ister. Yazdığın her yorum ve görüş kaydına `"rv": <sürüm>` koy.

Okuyucunun sorusu: **"Bu oyuncu bu ligde ne değerde, bu haber bunu değiştirir mi, ne kadar süreyle?"**
Her yorum bu soruya cevap verir. İngilizce yazılır (site dili), kısa: **en çok 600 karakter** (OD13, Serhat 8 Kas: cümle sayısı yerine karakter; 2280 yorumda p99 489, sınır 500 + 100 pay; check_takes `sentences` HATA). Maç notunda "en çok 2 cümle" (kural 5) ayrıca geçerli.
F37 (3 Kas, `docs/claude_take_iyilestirme.md`): yorum geceye değil oyuncuya dair kalıcı bir görüşe dayanır (oyuncu durum kaydı, aşağıda);
geceler sadece görüşü değiştiriyorsa yazılır.

## v13.2 (2 Ara, Dan karşılaştırması "nasıl söylüyoruz"; KR-74 istisnası, Serhat 2 Ara 18:11 "hemen + örnek seti bugün") — kural sürümü 13 kaldı, yeni yazılan her not / görüşe uygulanır
Kaynak: `reports/karsilastirma/2026-12-02-dan.md`. Vaka seti 2 Ara: önce 10/15, sonra 15/15, kapı açık (`reports/vaka/2026-12-02/`, hedef V11–V15).
11. **Kaldıraç gözlenebilir yazılır.** Yukarı / aşağı yol bir olay ya da sayıyla: "28 to 30 minutes in the three games without Anthony Davis, a Top 100 pace";
    "back toward last season's 43% he is a Top 60 player". Yazma: "if his usage climbs", "more shots would lift him" (sayı ya da olay yok). `scenarios.if` da aynı:
    "if Davis sits" / "if usage returns to 16" olur, "if his usage climbs" olmaz. (check_takes `q_vague_lever` UYARI)
12. **Kuyruk tekrarı yok.** Maç notu değişmeyen kademeyi tekrar ederek bitmez ("Top 150 holds.", "Nothing changes at Top 100.", "The view stays 150+.").
    Kademe değiştiyse neyin değiştirdiğini adıyla söyle; değişmediyse hiç anma ya da son cümlede bu gecenin neden değiştirmediğini ve neyin değiştireceğini
    söyle (kaldıraç, kural 11). (check_takes `q_tail_repeat` UYARI)
13. **Fiyat:** etiket BUY LOW / SELL HIGH ise Outlook bir karşılık bandı verir ("worth about a #80 player in a trade").
14. **Tarih kayması söylenir.** Dönüş tahmini görüşte yazılandan (`view.window_end` / `view.return`) kaydıysa ilk cümle "moved from about Dec 2 to about Dec 13"
    der; okur dünkü notta başka tarih okudu. (Olay girdisinde `why` satırı: "estimate moved from … to …".)
15. **Jargon yerine sonuç.** "usage 8.6 per 36", "9.7 against 16.0" yazma: "his smallest shot share of the season", "five shots in 21 minutes".
    Sayı gerekiyorsa tek kez, sezonuyla. (`q_jargon` UYARI)
16. **Kademe zikzak yapmaz.** İki gün içinde aynı dakika ve rolle ters yönde kademe değiştirme; değiştiriyorsan hangi yeni bilginin (adıyla) değiştirdiğini yaz.
17. **Outlook'un kategori iddiası veriyle tutar (K786).** "blocks hold", "efficient finishing", "free throws above his past seasons" yazmadan önce sezon ve son 14 gün
    sayısına bak (`ctx.season`, `ctx.last5`, `ctx.shooting`, `ctx.last_season`); tutmuyorsa yazma. Hat çelişen Outlook'u "outdated" işaretler ve incelemeye gönderir.
18. **Oyundan çıkışın nedeni çıkış haberinden gelir (K799, Serhat 3 Ara 21:56; Thybulle 2 Ara).** Maç içinde çıkan oyuncuda neden ("ankle", "back") yalnız o çıkışı anlatan haber satırında (`ctx.news`, sakatlık raporunun notu: "won't return", "left the game") yazıyorsa yazılır. Maç öncesi durum ("(back) questionable") çıkışın nedeni değildir. Haber neden vermiyorsa: "He left after 11 minutes and did not return; the cause was not reported." (check_takes `k799_exit_cause` UYARI)
19. **Dönem rolünün kademesi yazılır (K802, Serhat 3 Ara 23:01, Hield "hem stream hem 150+").** `proj.fill` ya da `proj.mate.min_out` dakikası `proj.min`'den 5+ fazla ve dönem 7+ gün sürüyorsa `now_range` + `tier` o dakikadaki çizgiden (tools/senaryo.py) yazılır; yoksa site "150+ next weeks" der, etiket formdan STREAM. Bir maçın dakikası oyuncuyu Top 150'ye sokuyor ya da çıkarıyorsa (olayda `K805:` satırı, KR-82: kimin kadrosunda olduğu fark etmez) not nedenini ve sürüp sürmeyeceğini söyler; görüş tek maçla değil, nedeni süren bir değişiklikle değişir. (`k802_window_tier`: 4 Ara'dan sonra HATA)
20. **Yol söylüyorsan senaryo yaz (K804, Serhat 3 Ara 23:02, Maluach).** Outlook ya da not neyin değiştireceğini söylüyorsa ("a repeat with 25-plus minutes", "if he keeps starting", "would lift him") aynı yol `scenarios`'ta (dir, tier, if) durur; etiket (WATCH) metni değil senaryoyu okur. İlk 5'e giren oyuncunun görüşünde yukarı senaryo yoksa "if he keeps starting" senaryosu o maçın dakikasındaki çizginin kademesiyle eklenir (olay girdisinde `K804:` satırı). (`k804_lever_scenario`: 4 Ara'dan sonra HATA)
21. **ESPN tarihi tahmindir (K809, Serhat 4 Ara 19:12, Powell).** Dönüş tarihinin tek kaynağı ESPN'in sakatlık tablosuysa metin bunu tahmin olarak yazar: "ESPN estimates a return around Dec 10"; "another week", "keeps him out until", "returns on" gibi kesin dil kullanılmaz. Haberde takım / muhabir kaynaklı bir tarih varsa görüşte `return_src` o kaynağı adıyla tutar ("RotoWire: re-evaluated in two weeks"; FanDuel Research de güvenilir kaynak, KR-90: "FanDuel: ruled out vs SAS"); ESPN'den geliyorsa `return_src: "espn"`. Site, kaynağı yalnız ESPN olan tarihin yanına "ESPN est." yazar (S448). (`k809_espn_date`: 5 Ara'dan sonra UYARI)
22. **Yokluk ve dönüş adıyla yazılır (K796, Serhat 3 Ara 14:53, S. Henderson).** "The veteran guard's absence", "the starter's return" yazılmaz; kişi adıyla: "Damian Lillard's absence lifted him to 31 minutes". Bir oyuncunun adından hemen sonra gelen zamir okuru yanıltır (Henderson'da "Ja Morant … the veteran guard's absence" Lillard'ı kastediyordu). (`k796_absence_name` UYARI)
23. **Onunla / onsuz sayısı tarihiyle okunur (K819, Serhat 5 Ara 16:58, Caruso; KR-74 istisnası: canlı yanlış olgu).** `ctx.with_without` sezon boyu sayar: "Mitchell: 19.8 with, 28.0 without (2 games)" bu gecenin ya da son maçların bilgisi değildir. Onsuz maçların tarihi `without_dates`'te, son 4 maçında kaç kez yoktu `missed_of_last4`'te. `missed_of_last4` 0 ise "in the games without X" son maçlar için yazılmaz; tarih verilerek yazılır ("28 minutes in the two games Mitchell missed, Nov 11 and 13"). Son maçlardaki artışın nedenini o maçlarda gerçekten kimin olmadığından ara (`without_dates` son tarihleri, takımın sakatlık listesi). Kontrol: `k819_without_played` (UYARI).
24. **Ses (en üstteki kutu, 5 Ara).** Not okuyucunun maça bakınca sorduğu soruya cevaptır (neden → sürer mi → ne demek); kurallar şablon değil kontrol listesidir.
25. **Kararı neyin değiştireceği yazılır: `trigger` (K823, Serhat 6 Ara 02:51 "bunu yapalım biz de", Dan 5 Ara; KR-74 istisnası).** Her görüş tek bir gözlenebilir koşul ve onun değiştireceği etiketi taşır: `"trigger": {"if": "<koşul>", "then": "<etiket>"}`. Koşul sayı (dakika, yüzde, sıra) ya da adlı olaydır (X'in dönüşü, ilk beşe çıkma / yedeğe inme, takas); ≤ 70 karakter, İngilizce, "if" ile başlamaz (site ekler). `then` şimdiki etiketten farklıdır: BUBBLE için ne olursa DROP (ya da yukarı), STREAM için dönem sonunda ne olursa ROSTER ya da DROP, etiketsiz oyuncu için ne olursa WATCH / ROSTER. **K847 (Serhat 11 Ara 17:51–18:11, LaVine "DROP if misses the Dec 16 return date"; "onu yazmamıza gerek yok, olunca yazmalıyız"):** (a) oyuncunun kendi sakatlığına / dönüş tarihine bağlı tetik yazılmaz ("misses …", "still out after …", "not cleared at …"): ciddi bir aksilik kendi haberiyle gelir, o an yazılan yorum karar verir; takım arkadaşının yokluğu ("Schroder misses a game") adlı olaydır, yazılır. (b) ROS Top 100 ve üstü oyuncuya DROP tetiği yazılmaz: rol koşulu (dakika / ilk beş kaybı, en az 5 maç) → BUBBLE. (c) ROS Top 60 ve üstünde tetik zorunlu değil (yakın bir olay kararı değiştirmiyorsa yazma). Kontrol: `k847_inj_trigger`, `k847_drop_good` (HATA). Seçim: en olası ve en yakın değişiklik (Dan: Jenkins "FG %42'nin altında kalırsa", Bassey "Curry dönünce yedeğe inerse", Maluach "25+ dakikayla başlamaya devam ederse"). Site Outlook'ta çizginin altında "DROP if …" diye gösterir. Kontrol: `k823_trigger`.
    **İlk start / ilk büyük dakika gecesi (K822, Dan 5 Ara, Maluach):** görüş "tek maç rol yapmaz" diyebilir ama koşulu hem yukarı senaryo (`scenarios`, kademe senin yargın; `tools/senaryo.py` o dakikada yalnız referans, KR-91) hem `trigger` olarak yazar ("keeps starting at 25+ min" → WATCH). Senaryo olmayınca ne etiket (KR-86) ne izleme (K733) çalışır. **Ama (K865, 21 Ara, Bassey):** yerine başladığı oyuncular birkaç gün içinde dönüyorsa (B2B, günlük sakatlık) başlangıç geçicidir, senaryo yazılmaz; ROS'tan 4+ kademe yukarı senaryo yalnız "long shot" (`k865_jump` HATA).
26. **Uzun yokluğu ESPN'in tarihinden değil, kaçırılan maçlardan oku (K834, Serhat 6 Ara 04:35, Hield / Powell; KR-74 istisnası: canlı yanlış görüş).** ESPN uzun bir yokluğun dönüşünü maç maç ileri kaydırır (Powell: 1 Ara → 3 Ara → 10 Ara; Ball: 27 Kas → … → 10 Ara); o günün tarihi hep "bir iki gün" gibi görünür. Takım bağlamındaki her sakatta `missed_in_row` (takımın üst üste kaçırdığı maç) ve `last_game` var; `long_absence: true` (4+ maç) olan takım arkadaşı **kısa yokluk değildir**: `proj.fill` ("onun da oturduğu maçlarda") yazılmaz, `proj.mate` (min_out / min_back) + `now_range` + `window_end` yazılır; dönüş tarihi ESPN'in tarihi ama "~" ve kaymaya açık diye. İki uzun yokluk varsa yakın biten mate, diğeri metinde. Kontrol: `k834_fill_long` (HATA); eski görüşler `k834` incelemesiyle yeniden yazılır.

## v13.1 (28 Kas, KR-72) — kural sürümü 13 kaldı (görüşler toplu yeniden yazılmaz), yeni yazılan her görüşe uygulanır
Kaynak: 28 Kas Dan karşılaştırması (`reports/karsilastirma/2026-11-28-dan.md`); farkların çoğu kendi verimizle çelişen gerekçelerdendi.
1. **Değer iddiasını kendi verisiyle sına.** "X dakikada Top N" yazmadan önce oyuncunun o rolde (aynı dakika bandı, aynı ilk beş / yedek durumu) oynadığı maçlardaki sırasına bak (sezon ve son 14 gün). İddia bundan iki kademe iyimserse tek gerekçe "şut / isabet düzelir" olamaz: kullanım (şut payı), rol değişikliği ya da yapısal bir neden yaz; yoksa veriye uy. Uzun süre çizginin altında kalan oyuncuyu düzelme beklentisi tek başına çizginin üstüne taşımaz.
2. **Dakika varsayımını son maçlarla eşle.** `proj.min` ve `deps min` son 8 maç ortalamasından sapıyorsa nedeni yaz. Kısa kadro (sakatlık, takas isteği) süren bir durumsa istisna değil, varsayımdır.
3. **Yer dolduran rol pencereyle yazılır.** Rol bir takım arkadaşının yokluğundan geliyorsa `mate_out` dep + `window` / `window_end` zorunlu; `ros` rolün bitişinden sonraki değerdir, `now_range` dönemin değeri. Yer dolduran oyuncu sakatlanırsa rol çoğu zaman biter: görüş bunu söyler.
4. **Senaryo gerçekleştiyse görüşü güncelle.** `scenarios` içindeki koşul son maçlarda oluştuysa (ör. kullanım, ilk beş, dakika) ya da son 14 gün sırası senaryonun kademesine ulaştıysa senaryo görüşe dönüşür ya da neden dönüşmediği yazılır.
5. **İç kavram yok (K766, Serhat 1 Ara 10:54: "watch hit — it does not mean anything for the user").** Okuyucu bizim defterimizi görmez: "watch", "the free-throw watch hit", "trigger", "the condition", "the view", "we wanted", "as we asked" yazma. Olgunun kendisini yaz: "the free-throw watch hit at 92%" değil "he has made 92% of his free throws over eight games, back to his usual level"; "the 30 we wanted" değil "35 minutes a night, enough for his Top 35 line". `check_takes` `q_internal` (1 Ara'dan sonra yazılanlarda HATA).
6. **İki haftalık eşleşmede maç sayısı yarı yarı (K665, F210).** Eşleşme iki NBA haftası sürüyorsa (W7: 30 Kas – 13 Ara, ikinci yarının dizilişi Pazartesi 7 Ara kilitlenir) "plays five games next week" yazma; yarıları ayrı say: "two games this week, three in the second half (Dec 7–13)". Kadro kararı yarı başına verilir.
7. **Etiketi bilerek yaz (KR-77, K768, Serhat 1 Ara: Caruso / Allen).** Etiketi kod verir (`ctx` / görüşteki son etiket ve neden satırı); Outlook o etiketin dayandığı şeyi söyler. Tavanı sınırlayan dakika / rol açıkça yazılır ("a 20-minute bench role keeps his ceiling at Top 150"); şut ya da form tek neden olarak yazılmaz. Dakikası bir takım arkadaşının yokluğundan geliyorsa (metin "once X is back" diyorsa) görüşe tarihli dönem (`window`, `window_end`, `now_range`) ve `deps` `mate_out` yaz; yazmazsan etiket süreli rolü göremez ve "until X back" yerine yanlış ek çıkar (`check_takes` `q_mate_no_dep`).
8. **Olağandışı gecenin nedeni yazılır (K770, aday 29 Kas'tan terfi; Serhat 1 Ara 12:15, Collins: "tek önemli bilgi yok: 30 dakikanın sebebi Paul Reed'in sakatlığı").** Dakikası normalinden belirgin saptıysa (±4 dk, ilk beş / yedek değiştiyse) ya da sayı / şut hacmi sıçradıysa not **nedeni** söyler: o gece kim oynamadı (`game.absent_tonight`: rotasyondan oynamayanlar, normal dakikaları, sakatlık durumu), kim erken çıktı, faul, fark (`game.team_box`). Sonra kalıcı mı gecelik mi (yok olanın dönüşüne bağla). Konum serbest (KR-18), içerik şart; neden bilinmiyorsa "neden belli değil" yazılır. Yalnız istatistik sayan not ("most minutes of the last six", "the eight-game mark reached 58%") yazılmaz; dolgu cümle yok. `check_takes` `q_min_cause`: olağandışı gecede o gece yok olanlardan hiçbirinin adı geçmiyorsa HATA (1 Ara'dan sonra).
9. **Uzun yoklukta sahada görünen rol dönemle yazılır (K772, Serhat 1 Ara 12:25, Dieng: "iki maçtır çok iyi, en azından watch koymalıydık").** Bir takım arkadaşı 3+ hafta yoksa (`team_ctx.out_long`) ve oyuncu son iki maçta sezon dakikasının 8+ üstünde oynadıysa, "two games are not a trend" deyip geçme: görüşe tarihli dönem (`now_range`, `window`, `window_end`, `deps` `mate_out`) yaz — dönemde rol kanıtı varsa dönemin kademesi, yoksa en az bir yukarı senaryo (dönem sürerse kademesi, "if minutes stay 28+"). Etiket (KR-65 / KR-58) bundan çıkar. `check_takes` `q_long_absence_role` (1 Ara'dan sonra HATA).
10. **Birden çok yokluk birlikte yazılır (KR-79, K779, Serhat 1 Ara 15:49, Hield: Powell ~3 Ara, Wilson 13 Ara).** Rol birden çok takım arkadaşının yokluğuna bağlıysa hepsini `deps` `mate_out` olarak yaz (rolü asıl veren `proj.fill`), Outlook'ta ikisini birlikte ve tarihi tahmini aralıkla söyle ("while Powell and Wilson are out, roughly Dec 3–13"); ESPN'in dönüş tarihi kaynaksızdır, kesin tarih gibi yazma ("back about Dec 1" değil "no set return"). İyi oynanan ödünç rol kısa yayın etiketini (STREAM · until <ad> back) kod verir.

## v12 (9 Kas, haftalık iyileştirme turu) — v11 / v11.1'in üstünde, çakışırsa v12 kazanır
İki [mantık] değişikliği; ifade kuralı yok. Kanıt: v11 görüşlerinin 339'unda 38 `v10_returning_mate` uyarısı (16'sı ROS 150+, 13'ü
Top 150: rolü en hassas oyuncular), sabah raporu hata kaydı K236 (Ware).

**A. [mantık] Dönen takım arkadaşı: rolü hassas oyuncuda zorunlu (kural 10'un sıkılaşması).** ROS'u `Top 100`, `Top 150` ya da `150+`
olan oyuncuda `ctx.team_ctx.returns_14d`'deki aynı mevkiden 18+ dakikalık takım arkadaşı yorumda **adıyla ve tarihiyle** geçer
("Trent returns ~Nov 10"). Ardından iki yoldan biri: (1) dönüş rolü değiştiriyorsa Şimdi'nin dönemi o tarihe kurulur (`now_range`,
`window_end`) ve ROS dönüşten sonraki rolü tartar; (2) değiştirmiyorsa tek cümlecik neden ("Trent returns ~Nov 10 but plays off the ball;
the starting job stays"). Top 60 ve üstünde kural 10 eskisi gibi (UYARI). check_takes: v12'de bu kademelerde `v10_returning_mate` HATA.

**B. [mantık] Maç notu: tek seferlik sebep yazmadan önce son maçlar.** Düşük dakikalı bir geceyi "blowout cut", "garbage time",
"not a benching", "back near his usual N" diye tek seferlik sebebe bağlamadan önce `ctx.minutes`'a (son 6 maç) bak. Son 4 maç (bu gece
dahil) sürekli düşüyorsa sebep gecenin kendisi değil trenddir: trendi adıyla ve dizisiyle söyle ("his minutes have fallen four games
running: 17, 16, 13, 9"), kimin aldığını söyle (aynı kutuda kim arttı), "usual N"e döneceğini söyleme; görüşü trende göre tart.
Kötü (Ware 8 Kas, dakika 24 / 17 / 16 / 13 / 9): ~~"Nine minutes in a 20-point loss is a blowout cut, not a benching. Expect him back near
his usual 18 minutes behind Turner."~~ İyi: "A Top 150 player for now, at risk: his minutes have fallen four games running (17, 16, 13, 9)
while Turner starts and Sims takes the backup minutes; the blowout only cut the last few. Under 15 minutes he is a 150+ player."
check_takes: `q_oneoff_trend` (v12 HATA, v11 UYARI).

### v12.1 (9 Kas akşam) — v12'nin eki; kural sürümü 12 kaldı (görüşler yeniden yazılmaz), yeni yazılan her görüşe uygulanır
Kaynak: OD35 (Serhat 9 Kas, John Collins; Serhat'ın reddettiği kısımlar hariç: **KR-1** iki çip kalır, **KR-2** STASH tanımı kalır), ortak
sözleşme (görüş verisi, site F84 bunu okur), K232, K233, K238, K240. Denetim `check_takes.py` (v12.1 kodları; görüşte `V121_AT` sonrası).
**C. Senaryonun olasılık kelimesi (OD35 #1).** Her senaryoya `"p"`: `"likely"` · `"possible"` · `"long shot"` (yalnız bu üçü; yüzde
   yok). v11-2'deki "Yüzde / ihtimal yazılmaz" bununla değişir: ihtimal **kelimeyle** ve `p` alanında. Yorum aynı kelimeyi **gerekçesiyle**
   söyler: "Top 100 if his usage returns to 16: possible, he was at 15.8 last season." `long shot` ancak hedef Top 60 ve üstüyse (Q11 /
   OD28 değişmedi). Okuyanın sorusu "bekleyelim mi?": cevap kelimede. Şema: `{"dir": "up", "tier": "Top 100", "if": "if usage returns to 16",
   "p": "possible"}`. (`v12_scen_p`: yok UYARI, başka değer HATA; `q_scen_p_text` UYARI.)
**D. Kullanım sebepse kim alıyor (OD35 #2).** Senaryo ya da neden kullanımsa yorum topu kimin aldığını **adıyla** söyler: `ctx.team_ctx.usage`
   = [[oyuncu, usage36, dk]] (takımın kullanım sırası, ilk 5) ve tarihli değişimi bağlar (kim dönünce / gidince sıra değişir, `returns_14d`).
   Kötü (Collins): "Top 100 if usage returns to 16." İyi: "Cade (25.3) and Robinson (17.3) take the ball first, and Reed (16.0) starts at
   center until Duren returns (~Nov 24); 16 again is possible once Reed goes back to the bench." (`q_usage_who` UYARI.)
**E. Tetik tek maçla değil pencereyle (OD35 #3).** Senaryo eşiği (dakika, kullanım) **son 5 maçın ortalamasıyla** ölçülür: `ctx.last5` =
   {games, min, usage36}. Tek iyi maçta görüş ve etiket değişmez; maç notu ilerlemeyi söyler: "usage 17 tonight, a 5-game average of 14.1
   of the 16 needed". Önceki görüşün yukarı senaryosu tek maçla "gerçekleşti" sayılıp ROS o kademeye çıkarılmaz (en az 3 maç, ortalama
   eşiğin üstünde). (`q_trigger_window`: maç notu eşiği geçen geceyi ortalamasız anıyor; `q_one_game_flip`: senaryo bir maçla ROS oldu. UYARI.)
**F. "Düzelme bekliyoruz" görüşe yazılır, etikete değil (OD35 #4).** İsabet / dakika / kullanımın düzelmesini bekliyorsan bu görüşündür:
   ROS bugünkü sıranın üstünde yazılır; etiket koddan **BUY LOW** çıkar (`lib/tiers.label`). Beklemiyorsan ROS bugünkü seviyededir
   (Collins: düzelme yoksa Top 150 / BUBBLE doğru). Yorumda "should bounce back" deyip ROS'u bugünkü sırada bırakma. (`q_recover_view` UYARI.)
   Etiketin kendisi (kod, bilgi için): **SELL HIGH** tarihli dönemi olan görüşte bandla değil **sezon toplamı değeriyle** karşılaştırılır
   (OD35 düzeltmesi, McDaniels): dönem kademesi dönemin günleriyle, sonrası ROS kalan günlerle ağırlıklı (`tiers.season_value`; ~6 hafta
   Top 60 + ~16 hafta Top 100 ≈ Top 100); bugünkü sıra (ve son 14 gün) bundan en az bir kademe iyiyse SELL HIGH, dönem bandının içinde
   olsa bile. Dönemsiz görüşte eski kural. KR-1 değişmedi: "ROSTER · SELL HIGH" iki çip. Yorum satış zamanını ("before Edwards's return
   news") ve riski ("the return date can slip") söyler.
**G. Değişimin sebebi: `change_why` (ortak sözleşme).** Görüş bir öncekinden farklıysa (`tier`, `ros`, `ros_range` ya da `now_range`
   değişti; önceki eski ölçekteyse her zaman) görüş kaydına `"change_why"`: **İngilizce, en çok 40 karakter, sıfatsız**, olgu: "Duren hurt",
   "starting since Nov 2", "usage up to 18 over 5 games". Değişmediyse yazma. Birleştirme (`tools/event_chunks.py merge`) eski görüşü
   history'ye indirirken `change_why`'ı (ve `now_why`'ı) taşır: site katlanmış eski girdide ve dönem cümlesinde bunu gösterir (F84).
   (`v12_change_why` UYARI.)
**H. Seri sayısı ctx'ten (K232).** "N straight starts", "Nth start in a row", "started the last N games", "Nth start of the season" sayısı
   `ctx.start_streak` (["S" | "B", n, ilk tarih]; box.jsonl starter) ve `ctx.starts`'tan alınır, oyuncu dosyasından ya da önceki yorumdan
   değil (dosya düzeltilmiş olabilir, gece maçı eklenmiş olabilir). (`q_start_count`: v12+ HATA; Q3 / `q_streak` ayrıca geçerli.)
**I. Aynı gün tek review (K233).** Aynı oyuncuya aynı gün ikinci review yazılırsa ilki silinir (`event_chunks merge` kendisi yapar);
   hedefli yeniden yazımda (`:v12od`) eski günün review'unu ayrıca silmen gerekmez.
**J. Çaylak en az 3 kademe (K238, v11-9'un denetimi).** NBA'deki ilk sezonundaki oyuncu (`ctx.history.exp` = 0) `ros_range`'de en az 3
   kademe alır; belirsizlik bandla anlatılır, küçük tavanlı bir okla değil. Burries (ilk 4 maç yedek, sonra 4 maçtır ilk 5):
   ~~`["Top 150", "150+"]` + "↑ Top 100 if usage climbs"~~ → `["Top 100", "150+"]`, senaryo yok. (`v11_rookie_range` UYARI.)
**K. Bir cümle bir iş (K240; Q8 / Q12 / Q13'ün dengesi).** Q12 (eşik + beklenen), Q13 (açık kıyas) ve Q8 (geçen sezon) aynı cümlede üst üste
   binince cümle okunmaz. Beklenen + eşik **aynı ya da art arda iki cümlede** olabilir (Q12 gevşedi); kıyas ayrı cümleye gider ya da hükmü
   değiştirmiyorsa atılır (Q14). Kötü (Holmgren): "Expect 26 to 28 minutes once he is fully back, against 29 last season; if they stay near 24
   he falls to the Top 100." → İyi: "Expect 26 to 28 minutes once he is fully back. Near 24 he falls to the Top 100." (29 gerekmiyor; gerekiyorsa
   ayrı cümle: "He played 29 last season.") Eşik: kademe dışı 4+ sayı ve aynı cümlede hem kıyas hem eşik. (`q_dense` UYARI.)

**L. Uzun yokluk görüşe girer (K272, 10 Kas, Dan karşılaştırması: Allen / Knueppel).** Takım arkadaşı 18+ dakikalık bir oyuncu 2+ hafta
   out (`ctx.team_ctx.out_long`, dönüş tarihiyle; `espn_injuries`) ve oyuncunun son 3 maç dakikası sezon ortalamasından 6+ fazlaysa görüşte
   tarihli dönem kurulur: `now_range` + `tier` + `window` ("until Knueppel returns") + `window_end` (dönüş tarihi); ROS dönüşten sonraki rolü
   tartar. Rol büyümüyorsa (dakika aynı) dönem yazılmaz. OD10'un (dönen arkadaş) tersi. (`v12_mate_out_long` UYARI.)
   **K490 (Serhat 21 Kas, Hayes: etiket "until Dec 4", çip "back ~Nov 29").** "until X returns" döneminin `window_end`'i X'in `espn_injuries` dönüş tarihidir (ya da X'in kendi görüşündeki `return`); kendi tahminin farklıysa metinde nedenini yaz, tarihi yine tablodan al. Site tabloyu kullanır; 3+ gün fark `window_mate_return` UYARI.
   **L2 (K280, Serhat 12 Kas: Kalkbrenner / Diabate, Collins / Duren).** Rol bir takım arkadaşının yokluğundan geliyorsa belirleyici olan
   **onun dönüş tarihidir**, oyuncunun son 5 maç ortalaması değil: "5-game average is still 22, short of the 30 needed" gibi bir eşik
   yazılmaz. Yorum yok olan oyuncuyu adıyla anar, dönüşünü (ESPN tahmini / rapor) ve dönünce ne olacağını söyler; yokluk 7 günden kısaysa
   görüş değişmez, tek cümle yeter ("starts while Diabate is out, back Thursday"). Yokluk uzadığında (yeni rapor, dönüş ileri atıldı) hat
   kazanan takım arkadaşlarına `news:<oyuncu>:mate:<yok olan>:<gün>` olayı üretir (must): onunla / onsuz dakika `why` içinde; görüş o gün
   yeniden kurulur (dönem + etiket), beklemeden.
**O. Açılış kalıbı yok (KR-18, Serhat 13 Kas; F85'in kararı).** "A Top 60 player …" / "Outside the Top 150 …" / "Still Top 100." ile
   başlamak zorunlu değil, alışkanlık olarak da yapılmaz: yorum **o oyuncu için bugün en önemli şeyle** başlar (kırık el ve dönüş tarihi,
   ilk beşe giriş ve nedeni, dakikayı açan sakatlık, biten sıcak şut dönemi…) ya da hikâyesini anlatmak için en doğal girişle. Kademe
   kartın başlığında zaten yazıyor ("Analysis · Top 60, unchanged"); metinde yalnız **değiştiğinde** ("that moves him to Top 100") ya da
   cümlenin akışında gerektiğinde, yerinde söylenir. Sabit sıra (hüküm → 2–3 neden → senaryo) kalktı; şart olan yalnız **içerik**:
   (1) ne oldu / ne değişti ve neden, (2) görüş değiştiyse yönü ve yeni kademe, (3) sakatsa dönüş ve dönünce ne olacağı, (4) rol bir takım
   arkadaşına bağlıysa onun adı (L2). Bunlar önem sırasına ve cümlenin akışına göre yazılır. Değişen bir şey yoksa uzun yazma: bir-iki
   cümle. Bu madde 3. maddenin "önce hüküm, kademe adıyla", 5. maddenin "önce hüküm" ve Q14'ün "(1) hüküm … ilk cümlede" kısımlarının
   yerine geçer; uzunluk sınırları (600 karakter, 5 cümle; maç notu 2 cümle) ve Q kuralları aynen. (`q_template_open` UYARI;
   `q_verdict_first` kalktı.)
**M. Gelecek hakkında yalnız veride olanı söyle (K273, Jenkins).** İlk beş / "listed" / "projected to start" listesi verimizde yok: "not listed
   starting the next game" gibi iddia yazılmaz; sıradaki maçın rakibi ve günü ESPN programından (`ctx.team_ctx.next14`, takvim) alınır,
   hafızadan değil. (`q_future_claim` UYARI: "listed / projected to start" kalıbı ve programla tutmayan "next game against X".)
**P. Durum metni: `outlook` + `deps` (F100, KR-19, Serhat 13 Kas: "gelen habere, oynanan maça yorum lazım; bir de oyuncuyla ilgili daha
   kapsamlı bir durum metni lazım ama o outdated kalınca problem çıkmıştı").** İki ayrı şey yazılır:
   - **Olay notu** (maç / haber / sakatlık yorumu, bugüne kadarki gibi): o olayı anlatır, kısadır. Değişen bir şey yoksa bir cümle.
   - **Durum metni** (`outlook`, görüş kaydında; kartın üstünde tek başına durur, birikmez, her yazışta yenisi eskisinin yerine geçer):
     oyuncunun bugünkü hâlinin tamamı, olayı bilmeyen birine: rolü (ilk beş / yedek, kaç dakika, ne üretiyor), **neye bağlı** (kim yokken,
     hangi rol sürdükçe), sakatsa ne olduğu ve dönünce ne olacağı, görüşü neyin değiştireceği. İngilizce, **en çok 420 karakter ve 4 cümle**,
     kademe kalıbıyla başlamaz (O). **Takvim tarihi ve maç sayısı yazılmaz** ("on Nov 28", "four more games" yok): bunları site alanlardan
     yazar (`return`, `window_end`, `deps`); metinde "when Duren returns", "until he is back" denir. Kritik bilgi (uzun sakatlık, bağımlı
     olunan takım arkadaşı, rolün geçici olduğu) eski bir olay notunda kalmaz: her zaman burada durur.
   - **`deps`** (en çok 4): durum metninin dayandığı, veriden sınanabilen olgular. Hat her çalışmada sınar; biri bozulunca metin sitede
     hemen gizlenir ("Outlook · updating: Jalen Duren returned on Nov 14") ve zorunlu `:due` olayı doğar (`why`: "outlook: …"); o olayda
     durum metnini ve görüşü yeni duruma göre baştan yaz. Türler:
     `{"k": "mate_out", "p": "Jalen Duren"}` rol o takım arkadaşı yokken geçerli (o yeniden oynayınca bozulur; tam adı, events'teki yazımla) ·
     `{"k": "out"}` oyuncunun kendisi yok (`role: "out"` ise zorunlu; oynayınca bozulur) ·
     `{"k": "starter", "v": true}` ilk beşte (ya da `false`: yedek; üst üste iki maç tersi olunca bozulur) ·
     `{"k": "min", "lo": 28, "hi": 34}` beklenen dakika bandı (en çok 8 dk geniş; son üç maç ortalaması 3 dakikadan fazla dışına çıkınca bozulur) ·
     `{"k": "team", "v": "DET"}` NBA takımı (takasla bozulur).
     Metin neye yaslanıyorsa onu yaz; yaslanmadığını yazma (yıldızın dakika bandı gerekmez; rolü tartışmalı oyuncununki gerekir). Metin bir
     takım arkadaşının yokluğuna bağlanıyorsa `mate_out` zorunlu. Ayrı yazmasan da: `out` dep'i olmayan oyuncuya metinden sonra tarihli yeni
     bir Out raporu gelirse metin bozulmuş sayılır. 14 günden eski durum metni olgular tutsa da yeniden yazdırılır (gizlenmez).
   - **Ne zaman yazılır:** görüş kaydını her yazdığında (review, görüşü değiştiren maç notu, sakatlık / haber olayı) `outlook` ve `deps`'i
     de yaz. Görüşe dokunmayan maç notunda durum metnine dokunma (eskisi geçerli). Kural sürümü değişmedi (12): eski görüşler toplu
     yeniden yazılmaz; kadrodaki oyuncular "no outlook text yet (F100)" review'uyla günlük sınır içinde sırayla alır.
   - **Takımın uzun süreli eksikleri (K293, Serhat 14 Kas: "Caleb Wilson bir ay yok, Powell'ı etkiledi mi, etkileyecek mi, niye yorumda yok"):**
     `ctx.team_ctx.out_long`'ta 26+ dakika oynayan ya da Top 100 görüşlü bir takım arkadaşı iki haftadan uzun yoksa, durum metni **onu adıyla
     anar ve etkisini söyler**: şutlar / kullanım / dakika kime gidiyor, bu oyuncuya ne düşüyor (sayıyla: yokken / varken dakika ya da şut,
     ctx'te varsa), o dönünce ne olur. Etki yoksa o da yazılır ("Wilson's absence has not changed his role: same 29 minutes and shots").
     Rol ona bağlıysa `mate_out` dep'i + `proj.mate`. Yazmazsan hat zorunlu `:due` olayı açar (`why`: "outlook: teammate … is out …").
     check_takes: `f100_mate_missing` UYARI.
     **Kapsam (K860, Serhat 18 Ara 23:32, "genel düzelt"):** Top 10 / Top 20 bir oyuncuda ya da oyuncunun kendisi sakat / out iken bu zorunlu değil ve hat istemez; yıldızın notu kendi hikâyesiyle başlar, takım arkadaşının yokluğu ancak rolünü gerçekten değiştiriyorsa (deps / `proj.mate`) yazılır. "X'in yokluğu dakikasını değiştirmedi" gibi etki-yok cümleleri yıldızda yazılmaz. Takım arkadaşının tek maçlık Day-To-Day / Questionable etiketi (K742 zorunlu notu) not açmaz: yalnız Doubtful / Out / ceza ya da üst üste 2+ maç; bağ Outlook'taki bir anış değil rol (deps / proj.mate / window). Rol out iken `now_why` "döndü / raporda değil" diyemez (check_takes `k860_nowwhy` HATA).
   - **Yeniden değerlendirme ≠ dönüş (K299, Serhat 15 Kas: "Hayes'i yanlış yazmışız"):** haber "re-evaluated in N weeks" diyorsa o tarih
     dönüş değildir; `return` en erken değerlendirme + 7 gün, ilk maçlar kısıtlı dakikayla (`proj.ramp`). ESPN'in dönüş tarihi değerlendirme
     tarihine denk geliyorsa aynı kural. Ona bağlı oyuncuların `window_end`'i de buna göre. check_takes: `reeval_as_return` UYARI.
   - **Uzun eksikte dönem kademesi (K300, Dan karşılaştırması 15 Kas, Powell):** rolü 2+ hafta yok olan bir takım arkadaşına bağlı büyüyorsa
     (dakika ya da şut payı) o dönem için `tier` + `window` + `window_end` yazılır; ROS ayrı kalır. check_takes: `v12_mate_window` UYARI.
   - **Durum metni boş kadrolu oyuncu (K294):** maç notu görüşe dokunmasa bile ("unchanged") `outlook` + `deps` yoksa yazılır; "no outlook
     text yet (F100)" review'u artık maç notu olan oyuncuya da açılır.
   İyi (Collins, Duren yokken): "Starts at center only because Jalen Duren is out: 31 minutes as a starter against 19 off the bench with
   Duren, and the rebounds and blocks come from those minutes. When Duren returns he goes back to the bench and outside the Top 150."
   `deps`: mate_out Jalen Duren, starter true, min 28–34. Kötü: ~~"A Top 100 player until Nov 28."~~ (kalıp, tarih, neye bağlı olduğu yok).
   check_takes: `f100_len`, `f100_date`, `f100_deps`, `f100_out` HATA; `f100_mate`, `f100_mate_missing`, `f100_open`, `f100_missing` UYARI.

**N. Aynı rol için yarışanlar birlikte (K274, Detroit: Duren dönünce Jenkins mi Collins mi ilk beşten çıkar).** Tarihli bir dönüş ya da
   rotasyon değişikliği iki-üç oyuncunun rolünü birden etkiliyorsa takım dosyasına (`team_notes.json`) `rotation_questions` yazılır:
   `[{"q": "Who leaves the starting five when Duren returns?", "players": ["Daniss Jenkins", "John Collins"], "until": "2026-11-20",
   "lean": "Jenkins more likely"}]` (olasılık kelimeyle: likely / even / unlikely; sayı yok). Bu oyuncuların görüşleri aynı soruya bağlanır:
   yorum diğer adayı adıyla anar ve senaryo / dönem birbiriyle tutarlıdır (biri ilk beşte kalıyorsa diğerininki aşağı). Soru çözülünce
   (dönüş oldu, rol belli) satır silinir. (`q_rotation_link` UYARI.)
## v11 — görüş kartı (8 Kas, Serhat; P8 tasarımı: Project `claude/08_GORUS_KARTI_TASARIM.md`) — v10'un üstünde, çakışırsa v11 kazanır
Sitede görüş artık bir grafik: x = zaman (son 3 hafta | bugün | Nisan), y = kademe; gri çizgi oyuncunun oynadığı sıra, **mor kutu
senin görüşün (ROS kademesi, `ros`)**, tarihli değişim kutuda basamak, koşullu senaryo kutudan çıkan ok (ucunda koşul ve hedef kademe).
Aralık (`ros_range`) çizilmez (OD25, 8 Kas: yeni kart grafiği tek kutu); okuyan kademeyi ve okları görür. Yorum metni bu grafiğin
söylemediğini söyler: **neden**.


**Takvim / B2B bağlamı (K338, Serhat 15 Kas):** bir oyuncunun değeri bir takım arkadaşının arka arkaya maçlarda dinlenmesine bağlıysa (ör. Memphis'in B2B gecelerinde Jerome / Edey dinleniyor → Spencer / Stewart), not sıradaki B2B tarihini ESPN programından söyler (`ctx.team_ctx` 14 günlük takvim) ve `deps`'e `{"k": "b2b_rest", "p": "<dinlenen>"}` yazılır. Bizim lig haftalık kilitli: tek gecelik dolgu ancak haftalık değerine yansıdığı kadar anılır.

**Outlook ile not ayrı iş görür (S147, Serhat 16 Kas 09:01: "outlook ve analiz %80 aynı şeyleri anlatıyor; analiz daha iyi ama geçen sene Robinson sakatlandığında şöyle oldu diyor").** Outlook oyuncunun **duran görüşüdür**: rol, dakika, kategoriler, senaryolar ve onları taşıyan kanıt ("Robinson'ın kaçırdığı 3 maçta 35 dakika" gibi geçmiş örnekler buraya). Not (maç, haber, inceleme) **yalnız yeniyi** söyler: ne oldu ve görüşü nasıl etkiledi (değiştirmediyse neden), en çok 2 cümle; Outlook'taki cümleleri tekrar etmez (`check_takes` `repeats_outlook`: notun üçlü kelime gruplarının %30'u Outlook'ta varsa HATA). **Outlook'u yeniden yazan review not yazmaz (K533, Serhat 22 Kas 11:06, N. Traore: 08:01 maç notu, 08:59 Outlook + analysis aynı şeyi söyledi):** review'da görüş ve Outlook yenilendiyse ayrı "analysis" notu yok; ne değiştiği `change_why`'da (≤ 40 karakter) kalır (`check_takes` `k533_review_note`: aynı turda Outlook + review notu HATA). Outlook değişmeden yapılan review'da kısa not yazılabilir. **Maç notu olan oyuncunun review'u not yazmaz (K536 / KR-47, Serhat 22 Kas 12:35, Queta / Herro):** haftalık review'a düşen oyuncunun aynı turda maç olayı varsa review gelmez, maç olayı `must` olur ve görüş + Outlook onunla yenilenir; son 24 saatte maç notu yazılmışsa review olayı `no_note: true` taşır: görüş ve Outlook yenilenir, not (text) boş kalır (`check_takes` `k536_review_after_game`: maç notundan sonraki 24 saat içinde review notu HATA). **Sakatlık notu dönüş tarihini tekrar etmez (K537, Serhat 22 Kas 12:39, Leonard / Haliburton: "aynı şeyi 4 kere yazıyoruz"):** Injuries kartında haber başlığı ve "Out · ESPN return ~Dec 3" satırı zaten var; not oyuncunun kendi dönüş tarihini yazmaz, yalnız etkisini söyler (kimin dakikası artar, sahibine ne kaybettirir); ROSTER / ADD satırı tarih değil karar söyler (`k537_return_repeat` HATA, `k537_bottom_date` UYARI). **Uzak dönüşte kısa yokluklar anılmaz (K539, J. Williams / Wallace: "Shai ve Caruso alakasız"):** oyuncudan 14+ gün önce dönen takım arkadaşı nota girmez (`k539_far_mate` HATA). **Watch tetiği en az bir hafta (K545, Serhat 22 Kas 13:35, Tre Jones: "Powell bir B2B kaçırırsa diye mi watch oldu?"):** lineup haftalık kilitli, bugün alınan boştaki oyuncu gelecek hafta oynar; 1-2 maçlık yokluk (questionable / DTD / B2B / "Nov 22-23") Watch tetiği olamaz. Tetik, Outlook'taki yukarı senaryonun koşuluyla aynıdır (ör. "Giddey ya da Powell haftalarca yoksa"); senaryo yalnız kısa yoklukla gerçekleşiyorsa etiket Watch değil Nobody (`k545_short_trigger` HATA). **Gelecek haftanın takvimi (K555, BBM yorumları 22 Kas):** lineup haftalık kilitli; sınırdaki oyuncunun (ROS Top 150 / 150+ ve bir takımda, ya da boştakine Add / Watch) notu gelecek hafta 2 ya da 4+ maç varsa bunu tek cümleyle söyler (`ctx.projection.next_week.scheduled`; `k555_schedule` UYARI). **Maçın sonucu veriden (K554):** "loss / win" `ctx.line.margin` ile aynı olmalı (`k554_result` HATA; 22 Kas: dört Sacramento notu kazanılan maçı "one-point loss" yazdı). **Gecenin sebebi (K553):** 20+ sayı farklı maçta dakikası ortalamasından 5+ sapan oyuncunun notu farkı, 4+ faulle 4+ dakika eksik oynayanın notu faulü anar (`k553_blowout` / `k553_fouls` UYARI). **"Değişen bir şey yok" notu yazılmaz (K549, Serhat 22 Kas 14:46, K. Towns: "lüzumsuz şeyleri söylemeyelim; açıklama gereği yoksa demeyelim; 2 maç 20 dk oynar o zaman belki gerekir"):** kaçırılmış tek maç (hastalık, dinlenme), sıradan bir gece ya da dönemi biten ama hiçbir şeyi değişmeyen görüş için not yok; Outlook da kısa, iz bırakmayan yoklukları anlatmaz. Not yalnız veri bir değişiklik gibi göründüğünde neden değişmediğini söyler (ör. iki maç üst üste 20 dakika, beklenmedik bir yedek rolü). `check_takes` `k549_no_news`: "nothing changed / does not change his role" diyen ve değişiklik gibi görünen bir veriye dayanmayan not HATA. **Uzun sakata haftalık review yok (K538):** 4+ hafta dışarıda, görüşünden beri ESPN haberi ve dönüş tarihi değişmemiş oyuncu review olayı almaz; görüş haber, tarih değişikliği ya da dönüşle yenilenir. **Kural sürümü yeniden yazımı** (`review:…:v13`) not yazmaz: görüş ve Outlook yenilenir; görüş değiştiyse tek cümle "ne değişti" (`rule_note`). Görüş ve Outlook aynı yazımda aynı tarihi taşır (`window_end`).
**Maç notu maçı anlatır, sakatlık takvimi Outlook'ta (Serhat 21 Kas 04:55, J. Collins: "analiz maçı konuşmak yerine hâlâ sakatlık cart curt diyor; outlook sakatlıkların dönüş tarihini söylemiyor, analize bırakmış").** Maç notu (`kind: game`) o maçta olanı söyler: dakika, şut hacmi, kategoriler, rol (ilk beş / bench, kim oynamadığı için ne değişti) ve görüşe etkisi; takım arkadaşlarının dönüş tarihlerini ("Cunningham back ~Nov 20, Robinson ~Dec 1") **yazmaz**. Dönüş tarihleri Outlook'un işidir: oyuncunun rolü bir takım arkadaşının yokluğuna bağlıysa Outlook bunu `deps` (`mate_out`) olarak taşır; site tarihi ve fantezi haftasını çipte ve Short term kutusunda gösterir (S249, S260). Not, bir dönüşün görüşü değiştirdiğini ancak dönüş gerçekleştiğinde (haber / maç) söyler. `check_takes`: oyun notunda "back ~<tarih>" / "(~<ay gün>)" kalıbı UYARI.
**Add yalnız ROS Top 150 (K412, Serhat 17 Kas, Wiggins: Outlook 150+, kart ADD):** `verdict: "Add"` görüşün `ros`'u Top 150 ya da daha iyiyse; tarihli pencerede Top 150 ama ROS 150+ ise `Stream`; ikisi de değilse `Watch` / `Nobody` (`k412_add` HATA; KR-35).
**Etiket kimin için (S147):** sonuç etiketi (verdict) boştaki oyuncu içindir; ligde bir kadroda olan oyuncuya yalnız `Hold` ya da hiç (`f113_owned` HATA).

**KR-37 (18 Kas): sitede etiket tek dil.** `verdict` aynen yazılır (Add / Stream / Spec add / Hold / Watch / Nobody) ama site Add / Stream / Hold kelimelerini göstermez: News kartının sonuç satırı oyuncunun projeksiyondan gelen etiketini (ADD / ADD · until / KEEP / KEEP · until) gösterir; WATCH ve NOBODY nottan gelir. Oyuncu kartında notlarda etiket yok. Bu yüzden `bottom` cümlesi etiketi tekrar etmez, nedeni söyler.

**Q. Sonuç etiketi ve cümlesi: `verdict` + `bottom` (F113, KR-25, Serhat 15 Kas: "bir sonuç cümlesi iyi giderdi").** Sitenin News sekmesi
**K713 (Serhat 27 Kas 13:39: Outlook'un altındaki ayrı "Watch the January return …" kutusu gereksiz, "metnin içinde söyleyelim"):** WATCH (ve koşullu Hold / Stream) hükmünde `bottom`'daki koşul cümlesi **Outlook'un son cümlesi olarak aynı sözcüklerle** yazılır (ör. Outlook: "… If he starts, he is a Top 100 guard; off the bench, outside the Top 150.", `bottom`: "Watch the January return: if he starts he is a Top 100 guard, off the bench outside the Top 150."). Site `bottom`'u Outlook'un altında yalnız Outlook onu tekrar etmiyorsa çizer (sözcüklerin %60'ı Outlook'ta varsa çizmez, `rep()`); koşul Outlook'ta aynı sözcüklerle varsa ayrı kutu kendiliğinden kalkar, News sekmesindeki sonuç satırı aynı kalır. Yeni yazılan her WATCH görüşü bu kurala uyar; eskileri bir sonraki yazışta düzelir (toplu yeniden yazım yok).
(Injuries / Opportunities) her kartın sonunda tek satır gösterir. Yazılacak notlar: (1) `kind: injury` notu (sakatlanan oyuncuya yazılan),
(2) ligde **sahipsiz** bir oyuncuya yazılan her not (fırsat). Bu notlara iki alan eklenir:
- `verdict` ∈ `Add` (kalıcı rol, uzun vadeli değer), `Stream` (kısa süreli: bir sakatlık / takvim bitene kadar), `Watch` (henüz değil; neyi
  görürsek değişeceği `bottom`'da), `Hold` (sakat ama kısa ya da değeri yokluğa değer: kadrosunda tutmak normal), `Nobody` (sakatlıktan
  ligde kimse alınacak kadar yararlanmıyor). Injury notu için Hold / Nobody / Stream / Add (Stream ve Add: takımda kimin alınacağı
  `bottom`'da adıyla); fırsat notu için Add / Stream / Watch / Spec add.
- **`Spec add` KALKTI (KR-56, 23 Kas): bu hüküm yazılmaz (`check_takes` HATA); senaryoyu Outlook'un yukarı senaryosu ve notun cümlesi söyler, hüküm Watch / Nobody. Eski kural (tarihçe):** önündeki oyuncu süresi belirsiz bir sakatlıkla (maç içinde çıktı, teşhis yok / görüntüleme bekleniyor / "re-evaluated")
  eksik kalabilecek ve **o eksik kalırsa** bu oyuncunun senaryo sırası (senaryo dakikası × oranlar, **kendin tahmin etme, hesapla:**
  `python3 tools/senaryo.py "<ad>" --min <senaryo dakikası>`; yapısal oran değişikliği varsa `--rate pts=15`) Top 100 içinde ve boşalan dakikayı büyük ölçüde o alacak. `bottom` senaryoyu değeriyle ve zamanlamayla söyler: "If Robinson
  misses games, Huerter plays at a Top 75 pace; a cheap add before Monday's lock." Outlook da aynı senaryoyu bir cümleyle anar.
  **Yazılmaz:** B2B dinlenmesi, yük yönetimi, tek maçlık hastalık / ceza / izin, ufak görünen ve bir sonraki maçta dönmesi beklenen
  sakatlık ("day-to-day", "precautionary", maça geri döndü), senaryo sırası Top 100 dışı, dakika iki üç kişiye dağılacaksa. Şüphede Watch.
- **Etiket hesaptan başlar (K350, Serhat 16 Kas 13:20; 16 Kas sabahı 133 etiketin 126'sı Watch, Add 0):** boştaki oyuncunun bugünkü satırının sırası
  (`python3 tools/senaryo.py "<ad>" --min <proj.min>`) **Top 150 içindeyse Add** (14 takım × 12 ≈ 170 kadro yeri: Top 150 ritmindeki boştaki oyuncu
  alınabilir oyuncudur); dışındaysa ama olası bir senaryo onu Top 100'e taşıyorsa **Spec add** (yukarıda) ya da kısa süreliyse **Stream**;
  somut ve yakın bir tetik varsa ("Jerome'un kalçası 18 Kas'tan sonra sürerse", tarihli) **Watch**; yoksa **Nobody**. Watch varsayılan değildir:
  tetiği `bottom`'da tarih ya da ölçülebilir eşikle yazılır. `check_takes` `k350_watch`: boştaki + sıra ≤ 150 + Watch = HATA.
  **K368 (Serhat 16 Kas 15:38: "değmezse Opportunities'e bile girmemeli"):** `bottom` "not worth / no add" diyorsa etiket **Nobody**, Watch değil (Nobody notu
  Opportunities'te görünmez). 150+ oyuncuya Watch ancak tetik gerçekten iş yapıyorsa: tetiklenince senaryo sırası Top 150 ya da üstü (hesapla), ne zaman
  beklendiği (tarih / maç) ve emaresi (sakatlık raporu, koç, son maçlarda dakika) `bottom`'da. Emaresiz "bir sakatlık olursa" Watch değil Nobody. `check_takes` `k368_watch`.
- `bottom`: **tek cümle**, 20 kelimeyi geçmez, sonucu söyler (ne kadar sürer, kim / hangi kategori). Ör. Curry: "No GSW free agent
  becomes a top-100 player; LJ Cryer is a threes-only stream until mid-December."
Oyuncu kartı da sahipsiz oyuncuda son 7 günün `verdict` / `bottom`'unu Outlook'un sonunda gösterir (KR-25 eki): fırsat notunda ikisi her zaman yazılır. Herkese aynıdır, takıma özel değildir (G12 istisnası): "senin kadronda X'i bırak" yazılmaz. `check_takes.py`: `verdict` listede değilse
HATA; `bottom` 20 kelimeyi aşarsa UYARI; injury notunda `verdict` yoksa UYARI (eski notlar sitede satırsız görünür).
**1. Kademeler (sadece bunlar):** `Top 10` · `Top 20` · `Top 35` · `Top 60` · `Top 100` · `Top 150` · `150+`.
   Eşit aralıklı (kademe başına ~0.15 maç başı değer; üç sezonda ölçüldü). Eski adlar (Top 25 / 50 / 80 / 120 / 160 / 160+) yok
   (check_takes `v11_old_tier` HATA). "Outside the Top 150" = `150+`.
**2. Görüş kaydı (v11 alanları):**
   - `ros_range`: `["Top 60", "Top 100"]` — sezonun kalanı için **olası aralık** [en iyi, en kötü], oynadığı maçlarda maç başı. En çok 3
     kademe; genişlik oyuncuya göre (aşağıda 9, OD23). Senaryolarının en kötüsü ile en iyisi arası; uç senaryo aralığa girmez, ok olur.
     **Sitede çizilmez** (OD25, 8 Kas): kartta tek kutu `ros`'tur. `ros_range` etiket (SELL HIGH / BUY LOW / BUBBLE sınırları, senaryonun
     "bandın dışında" şartı) ve ölçüm (Take Tracker: sıra aralığın içinde mi, `off_tiers`) içindir; belirsizliği oradan okuruz. Aralığı
     geniş yazmak etiketleri susturur (SELL HIGH / BUY LOW çıkmaz), dar yazmak her hafta "aralık dışı" ölçer: genişliği 9'a göre seç.
   - `ros`: aralığın içindeki **en olası** kademe (sitede çizilen kutu; sıralama ve etiket için).
   - `now_range` + `tier` + `window` + `window_end`: **yalnız en az bir hafta (`window_end` ≥ bugün + 7 gün) süren tarihli bir dönem**
     varsa (takım arkadaşının uzun yokluğu / dönüşü, kendi dönüş rampası, sonu belli ilk 5). Bir iki maçlık yokluk, "yarına kadar
     böyle oynar" dönem **değildir** (Serhat 8 Kas): `now_range` yazma, `tier` = `ros`, kısa yokluk yorumda / maç notunda kalır
     (check_takes `v11_window_short` HATA). Dönem yoksa `tier` = `ros`, `now_range` yok.
   - `scenarios`: en çok 2 koşullu senaryo `[{"dir": "up"|"down", "tier": "Top 35", "if": "Turner misses time or 24+ min"}]`.
     Hedef kademe bandın **dışında** ve yönünde (up → bandın üstü, down → altı). `if` **en çok 24 karakter / 3–4 kelime** (baştaki "if" sayılmaz; F74, 8 Kas gece: grafikte okunur, ayrıntı yorumda; Q14), İngilizce, somut.
     **Koşul maç başı değeri değiştirebilecek bir şey olmalı:** dakika, rol (ilk 5, takım arkadaşının yokluğu / dönüşü), isabet,
     kullanım. "If he misses games" / "if he sits" koşul değildir: maç kaçırmak maç başı değeri düşürmez (Zion örneği, 8 Kas;
     `v11_scen_own_miss` HATA). Somut senaryo yoksa yazma. Yüzde yazılmaz; ihtimal kelimesi `p` alanında (v12.1 C). Eski `upside` / `upside_p` / `upside_if` /
     `changes` yazılmaz (`changes`'in yerini senaryolar alır; `v11_old_field` HATA). Koşul **mekanizmayı** söyler, hangi senaryonun
     yazılacağı ihtimale bağlıdır: aşağıda 10.
   - `label`: **yazma**, kod hesaplar (`lib/tiers.py` → `label`; kurallar aşağıda 8). Etiketin istediğin gibi çıkmıyorsa aralığı
     düşün: SELL HIGH ancak oyuncu bugün Top 60 içinde ve bandın belirgin üstünde oynuyorsa çıkar.
   - `role`, `return`, `now_why`, `rank_now`, `proj`, `history`: v10'daki gibi. `history`'ye eski `ros_range` / `scenarios` da girer.
**3. Yorum metni (en çok 600 karakter; maç notu en çok 2 cümle; açılış için v12-O: kalıp yok):** ~~önce hüküm, kademe adıyla~~ ("A Top 60 player." / "Outside the Top 150;
   Top 35 if Turner misses time." / "Top 100 until Nurkic returns (~Nov 20), then Top 150."), sonra **neden**. Grafiği kelimeyle tekrar etme
   (aralığın iki ucunu saymak gerekmez); senaryonun koşulunu ve ne kadar olası olduğunu sözle söyleyebilirsin ("likely once Turner's
   minutes settle"). Düşük ihtimalli ("unlikely") senaryo ise ancak tavanı Top 60 ve üstüyse yazılır (10, OD28).
**4. Geçmiş önce bütün olarak (OD16, Serhat 6 Kas, Ware):** oyuncunun geçen sezonu ve kariyeri **bütün olarak** önce gelir ("ranked 58th last
   season in 77 games"); dar kesit (9 maç, bir yıldızın yokluğu) ancak destek olarak ve maç sayısıyla anılır, tam sezonun önüne geçmez.
**5. Olağandışı dakika (OD17, Serhat 7 Kas, Burries 38 dk):** maç notunda dakika sezon ortalamasından ±8 sapıyorsa **neden** (fark açıldı,
   uzatma, faul, takım arkadaşı yok, dinlenme) ve **bundan sonra kaç dakika beklendiği** söylenir.
**6. Açık yazım (K185, 7 Kas, Ware notu):** zamir kimi gösterdiği belli olmayacaksa adı yaz ("he" iki oyuncuya gidebiliyorsa); "normal
   dakikası" ancak veriyle (son 5 maç ortalaması) söylenir; "--" ve uzun çizgi yok, cümleyi böl.
**7. SELL HIGH / BUY LOW tutarlılığı:** yorum "satılmalı / bu seviye sürmez" diyorsa bant bugünkü sıranın belirgin altında olmalı (ve
   tersi); bant bugünkü sırayı içine alıyorsa yorum "bu seviye sürmez" diyemez.
**8. Etiketler (OD21, 8 Kas review; OD27 / OD32 / OD33, 8 Kas gece; `lib/tiers.label(v, rank_now, gp, rank_l14, age)`):** site
   etiketi her derlemede güncel sırayla hesaplar (sezon sırası, sezon maç sayısı, son 14 günün sırası; OD22), görüşe kaydedilen
   `rank_now` ile değil; yaş `player_history` "age" (ESPN kadro). **Hedef** = en iyi geçerli yukarı senaryonun kademesi
   (`label_target`, aşağıda). Etiket iki parçalı olabilir (OD33): asıl etiket + piyasa etiketi, " · " ile: **"CORE · SELL HIGH"**,
   "ROSTER · BUY LOW", "STREAM · SELL HIGH"; asıl etiket yoksa tek başına "SELL HIGH". Asıl etiket (ilk tutan kazanır):
   - **STASH (sakat)**: Out ve aralığın iyi ucu Top 150 içinde ya da hedef Top 60 ve üstü. Out + 150+ ve küçük hedef → hedef
     Top 100 ve üstüyse WATCH, yoksa etiket yok. STASH "sakat" demek değildir: "şimdi değeri yok ama elde tutmaya değer" (aşağıda).
   - **STREAM**: tarihli dönem (`now_range` + `window_end`) ROS'tan en az bir kademe iyi ve dönemde en az Top 150; ROS Top 150 ya da
     aşağı (ROS Top 100 ve üstü zaten tutulur). Hayes: ROS Top 150, dönem Top 100 → STREAM.
   - **STASH (tavan; OD27 seçenek 2, Serhat 8 Kas gece; Kel'el Ware)**: ROS Top 150 ya da 150+ ve hedef **Top 35 ve üstü**, ya da
     oyuncu **genç (≤ 24)** ve hedef **Top 60 ve üstü**. Hedefi Top 60 olan 25+ yaş (ya da yaşı bilinmeyen) oyuncu STASH değil:
     ROS Top 150 → BUBBLE, ROS 150+ → WATCH (Saddiq Bey, Paul Reed). WATCH ve BUBBLE'ın yerine geçer; STREAM ondan önce gelir. Yazan
     için: STASH ancak gerçekten büyük tavanda (ya da gençte Top 60) ve koşul gerçekse (10); küçük tavanlı izleme WATCH'tır.
   - **CORE**: ROS Top 60 ve üstü. **ROSTER**: ROS Top 100.
   - **BUBBLE**: yalnız gerçekten sınırda: ROS Top 150 (#101–150; 14 takımın kadro sınırı ~168) ya da ROS Top 100 ama aralık 150+'ya iniyor.
     Eski kural ("aralık 150'yi kesiyor") 317 görüşün 98'ini BUBBLE yapıyordu, 69'u ROS 150+ idi.
   - **WATCH**: ROS 150+ ve hedef **Top 100 ve üstü** (OD32, 8 Kas gece). 150+ oyuncuya tek kademe yukarı ("↑ Top 150") senaryo
     WATCH vermez (Hezonja): o senaryo izlemeye değmez, yazma (OD28). ROS 150+ ve hedef yok ya da Top 150 → etiket yok (kadroluk değil;
     sitede nasıl görüneceği OD24).
   - **Hedef (OD29, 8 Kas review: "WATCH çok fazla, hangisi kıymetli belli değil")**: `lib/tiers.label_target(v)` = en iyi yukarı
     senaryonun kademesi (bandın dışında olanlar; yoksa None). Site etiketin yanında gösterir ("WATCH → Top 100"): WATCH'lar arasında
     öncelik hedeften okunur. Yazana kural: WATCH / STASH'ta senaryonun hedefi ve koşulu net olsun ("if his minutes rise to 28+" →
     Top 100); belirsiz koşul ("if things break right") hedefi anlamsız kılar.
   Piyasa etiketi (sakat olmayana, 8+ maç; asıl etiketin yanına eklenir, OD33):
   - **SELL HIGH**: bugünkü sıra **Top 60 içinde** ve bandın en az bir kademe üstünde, **son 14 gün de** bandın üstünde.
     Neden: SELL HIGH ancak alıcısı olan oyuncuda anlamlı; #99 Caruso, #63 Reed "yüksek" satılmaz. Son 14 gün şartı tek sıcak haftayı eler.
     Asıl etiketle birlikte okunur: "CORE · SELL HIGH" = tutulacak oyuncu ama şu an değerinin üstünde, iyi teklif gelirse sat.
   - **BUY LOW**: simetrik. ROS (en olası) en az Top 100, bugünkü sıra bandın en az bir kademe altında, son 14 gün de altında.
     Son 14 günde toparlandıysa (Brunson #95 sezon, #49 son 14 gün) fırsat kapanmıştır.
   Kod için: etiketi parçalarıyla karşılaştır (`"SELL HIGH" in tiers.label_parts(lb)`), `lb == "SELL HIGH"` değil.
**9. Aralık genişliği oyuncuya göre (OD23, 8 Kas review):** `ros_range` belirsizliği gösterir, hep aynı genişlik bandı anlamsız kılar.
   - **1 kademe**: değişmeyen yıldız ya da rolü sabit oyuncu (son sezonlar aynı kademede, dakika / rol oturmuş): `["Top 20", "Top 20"]`.
   - **2 kademe**: normal oyuncu.
   - **3 kademe**: sakatlıktan dönen, rolü oynayan (ilk 5 / dakika belirsiz, takas, yeni takım) ya da çaylak.
   check_takes toplu kontrol (`v11_range_same`, UYARI): aynı çalışmada yazılan v11 görüşlerin (en az 10) %90+'ı aynı genişlikteyse;
   `tools/check_chunk.py` aynı kontrolü parçanın görüşlerinde yapar. Tek görüşe uyarı yok: genişlik oyuncuya göre değişir, toplamda dağılmalı.
   Sitede aralık çizilmez (OD25): genişlik okuyana kutu olarak değil, etiketin ve ölçümün davranışı olarak yansır (yukarıda 2).
**10. Senaryo: gerçek mekanizma, gerçek ihtimal (OD26 / OD28, 8 Kas review).**
   - **Mekanizma, kişi değil (OD26).** Koşul oyuncunun maç başı değerini neyin değiştireceğini söyler: dakika ("if his minutes rise to
     32+"), kullanım ("if his usage climbs"), rol ("if he starts"), isabet. Belirli bir takım arkadaşı ancak **gerçekten tek neden**
     oysa yazılır ve veride kanıtı olmalı: `ctx.with_without` (bu sezon) ya da `ctx.history.seasons.<bu / geçen sezon>.with_without`'ta o
     yokken en az +4 dk ya da +3 kullanım (36 dk'da). Wiggins "if Giannis or Adebayo out": asıl mesele dakika ve başka yokluklar da
     dakika getirir → "if his minutes rise to 30+". Markkanen "if George misses time → Top 20": George yokken Markkanen'in dakikası
     düşmüş, kullanımı +2 → bağlantı yok. (check_takes `v11_scen_mate` UYARI.)
   - **now_why ve maç notunda sahte neden yok (OD26).** "Starting forward at 33 min with Jackson out" ancak o dakika Jackson'ın yokluğundan
     geliyorsa (veride o yokken kazanç). Değilse yokluğu neden gibi bağlama: "Starting forward at 33 minutes; Jackson is also out" ya da
     hiç anma. (`v11_why_mate` UYARI: ad veride ölçülmüş ve yokken kazancı küçükse.)
   - **Geçen sezon çok yüksekse neyin aşağıda tuttuğu (OD26, Q8'in devamı).** Geçen sezon (40+ maç) aralığın en iyi ucundan 2+ kademe
     iyiyse (ör. geçen sezon #9, bugün Top 35–60) yorum geçen sezonu anmakla kalmaz, bu sezon onu **neyin** aşağıda tuttuğunu söyler:
     dakika, kullanım, rol, şut, sakatlık, yaş. Senaryo da o nedeni geri çeviren şey olur ("if his usage returns to 28"), alakasız bir
     takım arkadaşının yokluğu değil. (`q_last_reason` UYARI.)
   - **Sadece gerçek ihtimal (OD28).** "If X sits" ancak oturma ihtimali gerçekse: pozisyon savaşı, süresi belirsiz sakatlık, yük
     yönetimi bilinen yıldız. Düşük ihtimalli senaryo (yazarken "unlikely" diyorsan) görüşe yazılmaz; yorumda da anılmaz. **İstisna:**
     tavanı çok büyükse (hedef Top 60 ve üstü) yazılır ve etiket STASH olur (8). 150+ oyuncuda tek kademelik hedef (150+ → Top 150,
     Top 150–150+ → Top 100) ancak ihtimali gerçekse yazılır; Moritz Wagner "if Sharpe sits → Top 150" izlemeye değmez. Gerçekleşirse
     görüş yeniden yazılır ("if it repeats" diye sürdürülür). (`v11_scen_unlikely`, `v11_scen_small` UYARI.)

## v10 — önce bunlar (5 Kas, Serhat: BBM 2 / 4 Kas ve Dan 3 / 4 Kas karşılaştırmasından çıkan sistematik hatalar)
Yorum yazmadan önce iki dosya: **`docs/fantezi_bilgi.md`** (genel fantezi bilgisi: hangi kategori döner, hangisi döner gibi görünüp
dönmez ve neden, kullanım ve rol etkisi, kategori kıtlığı; geçen sezonun verisinden hesaplanmış sayılarla) ve oyuncunun **`ctx.history`**'si
(aşağıda). Kural çakışırsa v10 kazanır. (9. kural 6 Kas'ta, 10–13. kurallar 6 Kas akşamı eklendi; sürüm 10 kaldı. 13, 1'in önüne geçer: kısa vade / ROS ayrımı sadece tarihle.)
1. **Gerçek rolde üreteni bastırma.** 7+ maçtır gerçek bir rolde (dakika, ilk 5, kullanım; ödünç değil ya da ödüncün sonu görünmüyor)
   üreten oyuncunun **Şimdi**'si şimdiki sırasının kademesinden aşağı olamaz; ROS da ancak **adıyla söylenmiş sürdürülemez bir sayı**
   varsa aşağı ("FT 92% vs career 78%", "2.1 steals vs 1.1 last season"). "Ortalamaya döner" tek başına gerekçe değil (Holiday, Caruso,
   Gafford, Matković'te fazla kötümserdik).
2. **Düşük tavanlıya ROS şişirme.** Son üç sezonunun en iyisi 120'nin dışındaysa ROS Top 120 ya da üstü verilmez; ancak rolü büyüdüyse
   (dakika +5, ilk 5'e girdi, kullanım +2) ve bunu söylüyorsan (Toppin, Vassell, Champagnie, Poeltl, Thybulle, Collins'te fazla iyimserdik).
   `ctx.history.career` ve `seasons.<geçen>.rank`'e bak.
3. **Ödünç rolün sonu kesin değil.** Dönen oyuncunun sakatlık geçmişi (`ctx.history` → onun `absences`, `missed`, `career` maç sayıları)
   ROS'a ve upside ihtimaline girer: sık sakatlanan birinin yerine oynayanın ROS'u "o dönünce biter" diye 160+'ya inmez; upside
   (`upside_if`: "X misses time again") en az `mid` olur (Gafford / Lively).
4. **Sell-high = ROS düşer ve sebep sayıyla söylenir.** Şimdi iyi, ROS kötüyse yorumda **hangi sayının** döneceği yazılır (isabet, steal,
   blok, 3'lük; kariyerle). Söyleyemiyorsan ROS'u Şimdi'den aşağı koyma (Jabari Smith, Kyshawn George'da tutarsızdık).
5. **Maç notu en çok 2 cümle** (~~önce hüküm~~: v12-O, en önemli şeyle başla). "Nothing changes: Top 50." / "Now Top 80: the starting job is real." İkinci cümle tek kanıt.
   O gecenin haberini oku (`ctx.news`, `news_log`): maç içinde sakatlanan (Davis'in ayak bileği) ya da erken çıkan varsa not onunla başlar.
6. **Aynı gün tekrar yok.** Oyuncuya bugün zaten bir yorum yazıldıysa (`ctx.view.at` bugünse ya da advice'ta bugünün yorumu varsa) ve
   görüş değişmiyorsa yeni yorum yazma; değişiyorsa eski bugünkü yorumu sil, yenisini yaz.
7. **Görüş geçmişi oyuncu dosyasında** (`ctx.history.views`: [tarih, Şimdi, ROS, rol, upside_p, o günkü sıra] ve `views_now` bugünkü sıra).
   Görüşü değiştirirken eskisine bak: tutmadıysa neden tutmadığını dosyanın `log`'una bir satır yaz (kind `lesson`) ve aynı hatayı yapma.
8. **Dış kaynaklar girdi değil** (Serhat 5 Kas: "BBM ve Dan hep kontrol için; input olamaz"). BBM, Dan, Yahoo görüşleri ctx'te yok,
   yorumda anılmaz, görüşü değiştirmez; sadece sonradan karşılaştırma ve karne için saklanır.
9. **Kötü başlangıç, güçlü geçmiş** (6 Kas, Dan karşılaştırması: Buzelis / Giddey'de fazla kötümserdik; kural 1'in aynası). Geçen sezon
   (40+ maç) Top 80 ya da üstü olan, bu sezon hâlâ ilk 5'te başlayan oyuncuda **rol aynı** sayılır: yakın maçlardaki dakikası
   (`history.seasons.<bu sezon>.blowouts.min_close`) geçen sezondan en çok 4, kullanımı (`usage36`) en çok 3 düşükse. Rol aynıysa
   ROS geçen sezonun kademesinin **en çok bir altı**; düşüşü taşıyan dönen sayılar (FG%, steal, blok, FT%) adıyla yazılır. Dakika ya da
   kullanım bundan çok düştüyse rol değişmiştir (yeni takım arkadaşı, şut payı): ROS'u yeni role göre kur ve yorumda bunu söyle.
   Geçen sezonun değeri büyük ölçüde bir yıldız yokken geldiyse (`with_without`) karşılaştırma o yıldızla oynadığı maçlarla yapılır.
13. **Kısa vade ile ROS'u sadece tarihli bir olay ayırır** (Serhat 6 Kas 20:26, Coulibaly "2 hafta Top 120, sonra Top 160" ve Powell
   "2 hafta Top 120, sonra Top 80": "2 hafta sonra ne olacak?"). Ayıran olay tarihli olmalı: takım arkadaşının dönüşü / yokluğu,
   kendi sakatlığı / dönüşü, takas, sonu belli ilk 5 değişikliği; `window` / `window_end` onu söyler. Fark sadece sürmeyecek bir sayıdan
   geliyorsa (FG%, 3P%, FT%, steal, blok, pota isabeti) düzelme / düşüş bugünden başlar ve yavaş yavaş olur: iki ufuk da ROS kademesi,
   tek ifade ("A Top 160 player."), yorum hangi sayının düşeceğini / döneceğini söyler. İki yönde de geçerli (sıcak isabet düşer, soğuk
   isabet döner). Kural 1'in tabanı (şimdiki sıranın kademesi) sadece böyle bir sayı adıyla söylenemiyorsa geçerli. check_takes:
   dönem yokken kısa vade ≠ ROS → UYARI `v10_split_no_date`.
10. **Yakında dönen takım arkadaşı yorumda adıyla** (6 Kas, podcast karşılaştırması: Lopez'in yorumu Niederhauser'in 8 Kas dönüşünü
   anmadı, veri ctx'teydi). `ctx.team_ctx.returns_14d` = [ad, durum, dönüş, mevki, dakikası]: aynı mevkide (ya da aynı rotasyon
   dakikalarında) 18+ dakikalık bir oyuncu 14 gün içinde dönüyorsa yorum onu tarihiyle anar ve Şimdi'nin dönemi (`window`, `window_end`)
   o tarihe göre kurulur ("until Niederhauser returns (~Nov 8)"). Dönüşü rolü değiştirmiyorsa bunu da tek cümleyle söyle (check_takes UYARI).
11. **Dönüş hedefi: son seviye, kariyer değil** (6 Kas: Gillespie'de "kariyer %42'sine döner" dedik; geçen sezon Şubat'tan beri FG %38,
   3P% %36). "İsabet / sayı döner" demeden önce `history.seasons.<geçen>.late` (son 3 ay) ve `months`'a bak: son 3 ay kariyerden
   3+ puan (3P%'de 4+) aşağıdaysa hedef o seviye ya da ikisinin arası; sakatlık / rol değişikliği açıklıyorsa onu yaz. Bu sezonun
   `facts.months`'ı da aynı yönü gösteriyorsa düşüş kalıcı sayılır (check_takes UYARI).
12. **Takım bağlamıyla oku** (6 Kas, OD4: Franz Wagner'in asistlerini sakatlıklara bağladık; sezon öncesinden beri top onda).
   Bir rolün kalıcı mı ödünç mü olduğunu söylemeden önce `ctx.team_ctx` (kullanım ve yaratıcı sırası, ilk 5 sayısı, rotasyon) ve
   `ctx.team_notes`'a (takımın kimliği, sezon öncesi rol tasarımı, koç alışkanlıkları) bak: yaratıcı sırası dönenlerle birlikte de
   aynı kalacaksa rol kalıcıdır. Takımla ilgili yeni bir şey öğrendiysen `team_notes.json`'a yaz (aşağıda).

**`ctx.history` (v10, `collectors/player_history.py`, yapay zekâsız; yeniden hesaplama, yorumla):**
- `career`: [sezon, maç, dakika, o sezonki sıra], 4 sezon. Maç sayısı = sakatlık geçmişi.
- `seasons.<sezon>` (geçen sezon maç maç ve bu sezon): `gp` / `gs` / `team_games` / `missed`, `rank` (9 kategori maç başı), `line`
  (maç başı + `usage36`), `halves` (sezonun ilk / ikinci yarısı: neyin kaldığı), `roles` (ilk 5 / yedek ve dakika bandına göre değer:
  "yedekken 160+, 30+ dakikada Top 80"), `role_changes` (tarihli: ilk 5'e girdi / çıktı, 5 maçlık dakikada 6+ kayma), `absences`
  (her yokluk: tarih, maç, sebep, dönüşte ilk 3 maçın dakikası, kaçıncı maçta eski dakikasına döndü), `rest` (arka arkaya ikinci günde
  kaç kez oturdu), `blowouts`, `cats` (kategori başına [ort, sd, cv]: maçtan maça oynaklık) + `zero` (steal / blok / 3'lük olmayan maç
  oranı), `with_without` (24+ dk oynayan takım arkadaşı varken / yokken dakika, kullanım, sayılar, değer; en etkili 5).
- `months` (geçen sezon ve bu sezon; 2024-25'te yok): ay ay {gp, min, pts, fg, fga, ft, tp, tpa, tpm, ast, reb, stl, blk, tov, value};
  `late` (son 3 ay: `fg` / `ft` / `tp` / `min` = [önceki aylar, son 3 ay], `value` / `value_before`) → kural 11.
- `line`'da `tpa` (maç başı üçlük denemesi), `tp` (3P%), `tpa_share` (şutların üçlük payı: FG% bununla okunur; pay arttıysa FG% düşüşü
  şans değil), `pf`. Bu sezonun eski satırlarında 3PA yoktu; hat parça parça tamamlıyor (`facts.shots` 3PA olan maçlardan).
- `fouls` {pf, pf36, fouled_out, limited}: faul sorunu dakikayı kesiyor mu (limited = 5+ faul ve dakika ortalamanın 6+ altında).
- `zones` (bu sezon, ESPN play-by-play; ilk maçlar yok): `rim` / `mid` / `three` = [isabet, deneme, maç başı], `rim_share`, `rim_pct`,
  `mid_pct`. Pota dibi %70+ ya da orta mesafe %50+ küçük örnekte sürmez (`fantezi_bilgi.md`).
- Üst düzey: `age`, `born`, `exp` (NBA'deki sezon; ESPN kadro), `punt` (bu sezon 9 kategori z ve bir kategori punt edilince sıra:
  `rank9`, `punt.{pts, fg, ft, tov, ast, reb, tpm}`, `best`; **görüşü değiştirmez**, Herkese aynı yorum, G12), `market` (sezon öncesi sıra
  `preseason_rank`: BBM sezon öncesi projeksiyonunun bizim 9 kategori değerimizle sırası; ESPN sahiplik `own`, `own_7d`, `own_14d`;
  **görüşe girmez**, sadece zamanlama bağlamı: "herkes alıyor" görüşü değiştirmez).
- **Sıra kaynağı tek** (6 Kas): `history.career`, `ctx.seasons` ve `last_season.rank`'teki sıra, box'ı olan sezonlarda (2024-25, 2025-26)
  bu sezonun `rank.season`'ıyla aynı yöntemdir (9 kategori maç başı, 20+ maç). BBM'in sırası `last_season.rank_bbm`'de, sadece bilgi.
  Yorumda "ranked Nth last season" bu sıradır.
- `views` / `views_now`: yukarıda (kural 7).

**`ctx.team_ctx` (OD4 / OD5, `collectors/team_context.py`, yapay zekâsız):** `record`, `margin`, `poss` (maç başı tahmini top: tempo),
`blowout_share`, `usage_order` / `creator_order` (oyuncunun takımdaki kullanım ve asist payı sırası: 1. opsiyon mu 4. mü), `top_usage`,
`top_creators`, `rotation` (son 5 maçta 15+ dk oynayan), `lineups` (farklı ilk 5 sayısı), `next14` (önümüzdeki 14 günün maçları ve
arka arkaya günleri), `rest_boost` ([yıldız, bu oyuncu, dk var, dk yok, maç, sezon]: yıldız yokken dakikası artıyor; geçen sezonunki
karışık olabilir), `rests_on_b2b` (kendisi B2B'de dinlenir mi), `returns_14d` (kural 10). Takımın tamamı `team_context.json`'da.
Haftalık kilit var: tek gecelik dinlenme fırsatı başlatılamaz, ama bir haftada 2 B2B + yıldızın dinlendiği geçmiş, haftanın maç sayısını
ve dakikasını değiştirir; kademe değil, yorumdaki dönem cümlesi için.

**`ctx.team_notes` — takım dosyası (`data/nba/<sezon>/team_notes.json`, sen yazarsın):**
```json
{"updated": "ISO", "teams": {"ORL": {"at": "ISO", "rv": 10, "identity": "…", "creators": "…", "rotation": "…", "outlook": "…",
  "rotation_questions": [{"q": "…", "players": ["…", "…"], "until": "YYYY-MM-DD", "lean": "…"}],
  "mode": "contend|playoff|play-in|tank|reset",
  "absences": [{"p": "…", "reason": "injury|trade|personal|suspension|retired|rest|coach", "until": "YYYY-MM-DD"|null, "sure": false, "note": "…"}],
  "log": [{"date": "YYYY-MM-DD", "text": "…"}]}}}
```
**F129 (17 Kas, Serhat: "takımın durumu, niyeti, geleceği görüşü ve projeksiyonu etkiler"; K396: Murray'in takas isteği ayak bileği
sakatlığı gibi modellendi, Bey'in ROS'u 123 kaldı):** `mode` ve `absences` yapılandırılmıştır ve **motor okur** (`projections.py`):
- `absences`: oyuncunun yokluğu ve **nedeni**. ESPN'in sakatlık tarihinden önce gelir. `until` yoksa en az 14 gün yok sayılır (daha geç
  yazılı / ESPN tarihi varsa o) ve hiçbir zaman `sure` değildir. Nedeni `trade` / `personal` / `retired` ve tarihi yoksa takım arkadaşları
  için **dönmez**: Bey / Fears projeksiyonu bugünkü rolüyle kurulur. `sure: true` yalnız takım / resmi rapor kesin tarih verdiyse.
  Bir takım arkadaşının dönüşünü birden çok oyuncunun görüşü kullanıyorsa (Nurkic → Hayes, Bamba) tarihi **burada tek kez** yaz;
  motor herkes için bunu kullanır, `proj.mate.back_sure` yerine `sure` geçer.
- Sakatlık dışı her uzun yokluk (takas isteği, takımdan uzak tutma, kişisel izin, ceza, bırakma) **mutlaka** buraya yazılır; oyuncunun
  görüşü onunla çelişemez: 1–2 maçlık `proj.dtd` yazılmaz, "aynı role döner" denmez. Oyuncu döndüyse ya da takas olduysa satır silinir.
- `mode`: takımın niyeti. `tank` / `reset` → gençlere dakika, veteranlara takas / dinlenme; görüşte dönem cümlesine girer.
- check_takes `team_file_issues`: geçersiz neden HATA; takas / kişisel yoklukta 1–2 maçlık dtd HATA; görüşte farklı dönüş tarihi,
  "aynı role döner", geçmiş `until`, takım dosyasıyla çelişen `back_sure` UYARI.
İngilizce, kısa. `identity`: oyun kimliği (tempo, şut dağılımı, kim yaratıyor, spacing sorunu); `creators`: top kimde, dönenlerle değişir mi;
`rotation`: koçun alışkanlıkları (kaç kişi, faulda kenara alma, B2B dinlenmesi, genç oyuncuya dakika); `outlook`: sezonun gidişi (tank,
play-in, takas sinyali); `rotation_questions` (v12-N, K274): rolü birlikte değişecek oyuncular, açık soru ve eğilim. Kaynak: `team_ctx` + haberler (`news`, `news_log`) + kendi maç notların; **dış yorumcular girdi değil** (kural 8).
Bir takımın oyuncusunu yorumlarken o takımın notu yoksa ya da 14 günden eskiyse güncelle; `log`'a tarihli tek satır (en çok 12).
Bunları dosyaya yeniden yazma; dosyada (player_notes) sadece **yorumunu** tut: ne anlama geldiği, ne zaman yine olur.

## v11.1 — yorum kalitesi (8 Kas; v11'in eki, birlikte uygulanır; OD14–OD19, K183, K185, K187; 8 Kas gece Q10–Q14: OD26, OD28, OD30, OD31, OD34, F74)
Kural sürümü değişmedi (11): bunlar yazım kuralı, görüşleri yeniden yazdırmaz. Her kuralın denetimi `check_takes.py`'de (`q_…`).
**Q1. İlk cümle hüküm, kalıp değil** (OD19 / K192, 7 Kas: 134 maç notunun 96'sı "Nothing changes" / "Still" ile açıldı). Neden: okuyan ilk
   cümlede kademeyi ve gecenin anlamını görmek ister; "Nothing changes" ikisini de söylemez. Notu kademe + o gecenin tek nedeniyle aç.
   Örnek: ~~"Nothing changes, a Top 150 player. Thirteen minutes…"~~ → "A Top 150 player: 13 minutes in a 39-point win is a blowout cut."
   (`q_opener` UYARI.) Eylem etiketi (CORE / ROSTER / STREAM …) koddan gelir, kartta ve notta görünür; metne "add / drop / hold" yazma.
**Q2. Metindeki kademe = görüşün kademesi** (K187, Edey: görüş Top 160, not "Still outside the Top 160"). Neden: aynı kartta iki ayrı
   hüküm okuyanı şaşırtır. İlk cümlede adı geçen kademe `tier`, `ros`, `ros_range` ya da `now_range`'den biri olmalı; "outside the Top N"
   ancak görüş N'nin altındaysa. Senaryo kademesi (if / possible / risk) serbest. Örnek: görüş Top 150 → "A Top 150 player." (`q_tier_text` HATA.)
**Q3. Seri iddiası kutuyla sayılır** (K183, Burries "fourth straight start" = 3; Rollins "lost minutes every game" = 17, 24, 14). Neden: tek
   yanlış sayı bütün notu şüpheli yapar. "Nth straight start / game off the bench", "minutes fell every game" yazmadan önce `ctx.minutes`'ı
   (son 6 maç: tarih, dk, rakip, S / B, fark, faul) say; emin değilsen sayıyı yaz, seriyi değil ("24, then 14"). (`q_streak` HATA.)
**Q4. Başka oyuncunun dakikası adıyla ve doğru "normal"le** (K185, Ware: "not Turner missing time -- he played his normal 24"; Turner'ın
   ortalaması 27,9, o gece 5 faul). Neden: "he" Ware'i de gösterebilir ve 24 normal değildi. Başka oyuncunun dakikasını söyleyen cümlede
   adı yaz, zamir kullanma; "normal / usual N" ancak N ortalamanın ±3'ü içindeyse (kendi için `ctx.season.min` / son 5 maç, takım arkadaşı
   için `game.team_box`). "--" ve "—" yok. Örnek: "Turner played 24 minutes with five fouls, below his 28." (`q_normal_min`, `dash` UYARI.)
**Q5. Olağandışı dakika: o gecenin nedeni + bundan sonrası** (OD17, Burries 38 dk). Neden: okuyan "bu dakika sürer mi?" diye sorar.
   Dakika önceki ortalamadan ±8 saptıysa nedeni `game.team_box`'tan bul ([ad, dk, önceki ort., faul, top kaybı, S / B]: takım arkadaşının
   faulu / yokluğu, uzatma, fark `game.margin`) ve beklenen dakikayı yaz. Ertesi gün arka arkaya maç varsa (`team_ctx.next14.b2b`) dinlenme
   riskini an. Aynı maçın notları aynı `team_box`'ı okur, birbiriyle çelişmez. Erken çıkışta (sakatlık, ihraç) neden yeter.
   Örnek: "38 minutes in overtime with Rollins in foul trouble; expect 28 to 32 as the starter." (`q_min_range` UYARI.)
**Q6. Birleşirken varsayılan ROS** (OD14, 6 Kas: ayrık 60 görüşün 23'ü gerekçesiz aşağı birleşti; Collins 160 / 120 → 160). Neden: tarihli
   olay yoksa kısa vade ile ROS arasındaki fark şanstır (v10-13) ve şans düzelir, ROS'u düşürmez. Önceki görüş ayrıksa (`ctx.view`: tier ≠ ros)
   ve yeni görüşte dönem yoksa `ros` önceki ROS'un aralığından aşağı inmez; inecekse ROS'u düşüren rol / dakika / kullanım yorumda adıyla
   yazılır. Örnek: önceki Top 80 / ROS Top 50 → "A Top 60 player." ya da "A Top 100 player: he lost the start and plays 24 minutes." (`q_merge_down` UYARI.)
**Q7. Beklenen seviyeden sapma tek cümleyle açıklanır** (OD15, Powell 74 → 83, Collins 75 → 53 → 116). Neden: kademe geçmişten ve yaştan
   farklıysa okuyan "neden?" diye sorar. `ctx.expected` = son üç sezon (ağırlıklı) + yaş eğrisi (`fantezi_bilgi.md` §2b: ≤22 yükselir, 26–30
   zirve, 33+ düşer). ROS bundan 2+ kademe ya da bugünkü sıra (`rank.season`, 7+ maç) aralıktan 2+ kademe uzaksa yorum nedeni söyler: rol,
   dakika, kullanım, yaş, sakatlık ya da hangi isabet / sayı döner. Örnek: "A Top 100 player. He ranked 19th last season, but at 37 the
   usage fell from 23.6 to 18.8 next to Mitchell." (`q_expected`, `q_rank_gap` UYARI; bütün görüşlerde ROS kümülatif sayısı kademe sınırını
   10'dan fazla aşarsa `q_capacity`.)
**Q8. Geçen sezon tavanımızdan iyiyse anılır** (OD16, v11-4'ün denetimi). Neden: 9 maçlık kesit 77 maçlık sezonun önüne geçmez; okuyan
   kartta #58'i görür. Geçen sezon (40+ maç) aralığın en iyi ucundan iyiyse, görüşle yazılan yorum geçen sezonu sırasıyla anar
   ("ranked 58th last season in 77 games") ve neden daha aşağı olduğunu söyler. (`q_last_season` UYARI.)
**Q9. Dönem bir şey değiştirmiyorsa yazılmaz** (OD18, McCain / Henderson 150+ / 150+ "while Jalen is out"). Neden: bant ve kademe aynıysa
   dönem kutusu boş bilgi. `now_range` = `ros_range` ve `tier` = `ros` ise `now_range` / `window` yazma. Senaryolar zaten iki yönlü (v11-2):
   en üst kademede yukarı, en alt kademede (150+) aşağı senaryo olmaz; koşul kademeyi gerçekten oynatmalı. (`q_window_same` UYARI.)
**Q10. Senaryo koşulu mekanizmayı söyler; kişi ancak mekanizmasıyla** (OD26, 8 Kas review; v11-10'un yazım tarafı). Neden: "if X is out"
   okuyana neyin değiştiğini söylemez, başka yokluklar da aynı dakikayı getirir. Koşul önce dakika / kullanım / şut / rol der
   ("if minutes reach 32+", "if he starts", "if his usage climbs"). Bir takım arkadaşının yokluğu / dönüşü ancak gerçek tek nedense koşula
   girer ve o zaman yorumda **o adın geçtiği cümlede** mekanizma sayıyla yazılır: o yokken ne değişiyor (dakika, kullanım, şut, top).
   Kötü (Wiggins): `"if Giannis or Adebayo is out"` + "a Giannis or Adebayo absence is what lifts him." → İyi: `"if minutes reach 30+"`
   + "He played 34 minutes and took 12 shots a game last season as the second option; only a bigger role brings that back."
   Kötü (Markkanen): "Starting forward at 33 min with Jackson out" (dakika Jackson'dan gelmiyor) → İyi: "Starting forward at 33 minutes."
   Kötü (Markkanen): `"if George misses time"` → Top 20 (George yokken kullanımı +2, dakikası düşmüş) → İyi: `"if usage returns to 25"`.
   (`v11_scen_mech` UYARI: koşulda kişi var, mekanizma ne koşulda ne yorumda o adla aynı cümlede; veri kanıtı `v11_scen_mate`.)
**Q11. Senaryo yalnız gerçek ihtimalle; "unlikely" dediğin senaryo yazılmaz** (OD28; v11-10'un yazım tarafı). Neden: grafikteki her ok
   "bunu izle" der; düşük ihtimalli ok okuyanı yanlış yere baktırır. "If X sits" yalnız oturma ihtimali gerçekse (pozisyon savaşı, süresi
   belirsiz sakatlık, yük yönetimi bilinen yıldız). Yorumda bir senaryoya "unlikely / no sign / long shot" diyorsan o senaryo kayda girmez;
   **istisna:** hedef Top 60 ya da daha iyiyse yazılır (etiket STASH). Kötü (McCain): `"if he starts at 30+ minutes"` → Top 100 + "which looks
   unlikely" → senaryoyu sil, yorumda da anma. Kötü (Moritz Wagner): 150+ → `"if Sharpe sits"` → Top 150 (tek kademe, izlemeye değmez).
   Gerçekleşirse görüş yeniden yazılır. (`v11_scen_unlikely` koşulda ya da yorumda, `v11_scen_small` UYARI.)
**Q12. Eşik varsa beklenen de yazılır** (OD30, Powell). Neden: "under 26 minutes → 150+" tek başına riskin büyüklüğünü söylemez; okuyan
   "şimdi kaç oynuyor, eşiğe ne kadar uzak?" diye sorar. Senaryo koşulunda bir sayı eşiği (dakika, kullanım) varsa yorumda **aynı cümlede**
   eşik ve ROS için beklenen değer: Kötü (Powell): `"if blowouts keep him under 26 minutes"` + yorumda yalnız "29 minutes" başka cümlede →
   İyi: `"if minutes fall below 26"` + "Expect 29 to 30 minutes as the starter; under 26, as in the blowouts, he falls outside the Top 150."
   (`q_scen_expect` UYARI: koşulda dakika eşiği var, yorumda eşik ile farklı bir dakika ya da "expect" aynı cümlede yok.)
   **Beklenen değer uydurulmaz** (8 Kas gece düzeltme yazımında görüldü: "Expect about 28 minutes" ctx'te karşılığı olmadan yazıldı): beklenen sayı ctx'ten gelir (bu sezonun ortalaması, son 14 gün, `proj`, geçen sezon, ilk beşken / yedekken ortalaması) ve kaynağıyla söylenir ("29 minutes this season", "31 as a starter last season"). ctx'te yoksa sayı yazılmaz; eşiği sayısız bir koşula çevir ("if he loses the start") ya da senaryoyu yazma.
**Q13. Kıyas her zaman açık** (OD31, Markkanen). Neden: "against 25" neyin 25'i, ne zamanki? Okuyan tahmin etmek zorunda kalmamalı.
   Her karşılaştırma ölçütü ve zamanı söyler: "against 25 last season", "up from 22 before the trade", "against 36% for his career",
   "17.4 when Bane plays". Kötü: "His usage is 20 per 36 minutes against 25." → İyi: "His usage is 20 per 36 minutes, against 25 last season."
   Parantez içi kıyas da: ~~"(1.6 against 1.1)"~~ → "(1.6 against 1.1 last season)". (`q_compare` UYARI: "against / versus / vs / compared
   with / up from / down from N" sonrasında ya da öncesinde zaman / bağlam ifadesi yok.)
**Q14. ~~Önce hüküm, sonra~~ 2–3 neden; gereksiz sayı yok (açılış: v12-O)** (OD34, LaVine; F74 senaryo metni). Neden: dolambaçlı yorumda okuyan hükmü arar.
   Yapı: (1) hüküm, kademe adıyla, ilk cümlede; (2) 2–3 neden, her biri bir cümle, en güçlüsü önce; (3) gerekiyorsa senaryo / dönüş tek
   cümle. Yorum 5 cümleyi geçmez. Hükmü değiştirmeyen sayı yazılmaz; aynı şeyi iki sayıyla söyleme (oynadığı **ve** kaçırdığı maç).
   Kötü (LaVine): "A Top 100 player. He is healthy and carries more of the offense than in years, but turnovers at 2.9 sit close to the 2.8
   of 2024-25, when he ranked 63rd, and last season's 120th came in only 39 games. His 36% from three should rise toward last season's 39%,
   which keeps him from slipping. Availability is part of the price: he missed 41 games last year. Top 150 if his minutes fall back to last
   spring's 29." → İyi: "A Top 100 player. He carries more of the offense than in years, and at a similar turnover rate he ranked 63rd in
   2024-25. His 36% from three should rise toward last season's 39%. Health is the risk: he played 39 games last season. Expect 34 minutes; under 29 he falls
   to the Top 150." Senaryonun `if` metni grafikte okunur: **en çok 24 karakter / 3–4 kelime** ("if minutes fall below 29", "if he starts",
   "if usage returns to 25"); ayrıntı yorumda. ~~"if Doncic sits and his usage jumps"~~ → "if his usage jumps".
   (`q_verdict_first`: maç notu / yorumun ilk cümlesinde kademe yok ama sonra var; `q_games_twice`: oynanan ve kaçırılan maç ayrı ayrı;
   `q_reasons`: yorumda 6+ cümle; `v11_scen_len`: `if` 24 karakter / 4 kelimeyi aşıyor. Hepsi UYARI; `tools/check_chunk.py` de aynısını uygular.)

## Pilot set (F41, Serhat 3 Kas)
Günlük çalıştırma **geniş** kalır: ligdeki kadroların maçları, sakatlıklar, takaslar, haftalık taramada kadrolar + en iyi 40 boştaki;
hepsi o anki kurallarla yazılır. **Pilot set** (Underwood kadrosu + IL + sezon sırasına göre en iyi 10 boştaki + `pilot.json` → `extra`;
`events.json` → `pilot`) sadece kural geliştirme içindir: kural sürümü artınca **yalnız pilot oyuncular** `review` olayıyla hemen
yeniden gelir (id'si `…:v<N>` ile biter; listenin başında). Hepsini yeni kurallarla yeniden yaz (görüş + dosya + yorum), böylece Serhat yeni
kuralların sonucunu aynı oyuncularda karşılaştırır. Yeniden yazarken o oyuncunun eski sürümle yazılmış **bugünkü review yorumunu sil**
(aynı gün iki tarama görünmesin); maç / sakatlık yorumları kalır. Sitede yeni sürümle yazılan yorumda "NEW" işareti çıkar.

## Lig (her yorumda akılda)
14 takım × 12 kişi, 9 kategori, **haftalık kilitli ilk 10** (Pazartesi kilitlenir; hafta içinde alınan oyuncu ancak gelecek hafta oynar),
haftada 3 ekleme. Ligde **~140 oyuncu başlıyor** (14 × 10): "ilk 100" eşiği burada geçerli değil, ~140. sıraya kadar oyuncu başlatılabilir.
Sonuç: tek gecelik / gün gün fırsatlar (dinlenme, tek maçlık yokluk) burada işe yaramaz; önemli olan haftalar süren rol.

## İki katman
- **Şablon not** (`auto_takes.json`, yapay zekâ yok): `collectors/events.py` veriden kısa cümle yazar. 3 Kas'tan beri sitede gösterilmez
  (Serhat: boş laf); sadece kayıt. Claude buna dokunmaz.
- **Claude yorumu** (`advice.json`): sadece `events.json`'daki olaylar (2 Kas'tan beri hepsi: ligdeki her oyuncunun maçı ve öne çıkan FA'lar, en çok 150; bir gecenin
  seçimi bir kez yapılır).

## Girdi
`data/nba/<sezon>/events.json` (sıkıştırılmış JSON, satır başına bir takım / grup / olay):
- `teams`: takım başına bir kez — `injuries` (`status`, ESPN `return` tahmini, kısa not) ve `next_week` (gelecek haftanın maçları)
- `groups`: aynı takımda aynı eksik(ler) yüzünden dakikası artan oyuncular — `id`, `team`, `absent`, `players`
- `events`: her olay
  - `kind`: `watch` (oyuncu dosyasındaki ölçülebilir izleme maddesinin sonucu: hit / miss / expired; yorum zorunlu), `game` (kayda değer maç; sakin maçlar artık gelmez, şablon not yeter), `injury` (yeni Out + etkilenen takım arkadaşları `affected`;
    ESPN dönüşü 3 gün içinde olan kısa yokluklar gelmez), `trade`, `review` (görüşü olmayan ya da 7 günden eski kadro oyuncusu / en iyi boştakiler:
    sadece durum kaydı güncellenir, yorum isteğe bağlı)
  - `why`: neden seçildi (ör. "minutes 36 vs 28.0 avg", "big night", "moved into the starting five", "back after missing games")
  - `line`: o maçın box score'u + `pf` (faul) + `margin` (takımının sayı farkı; ±15 ve üstü = fark açık maç, yıldızlar erken oturur)
  - `ctx`: sezon / son 3 maç ortalaması; `rank` (9-cat maç başı sıra: `season`, `last14`, `v`, sitedeki kartla aynı yöntem);
    `shooting` (bu sezon FG% / FT%), `usage36` (36 dakikada şut + serbest atış girişimi + top kaybı: kullanım vekili);
    `last_season` (geçen sezon maç, dakika, sıra, kullanım, FG% / FT%, steal / blok / TO), `career` (kariyer FG% / FT%);
    `minutes`: son 6 maç [tarih, dakika, rakip, S/B ilk 5, sayı farkı, faul];
    `with_without` (eksik takım arkadaşı varken / yokken dakika, sadece 3+ dk fark olanlar), son haber başlıkları, ESPN % rostered;
    `view`: senin bu oyuncu için kayıtlı görüşün (`player_state.json`, yoksa null). Takımın sakatları ve maçları `teams[ctx.team]`'de.
    `rank.adjusted` + `rank.luck` (K51): şansa göre düzeltilmiş sıra: FG% / FT% ve dakika başı 3'lük / steal / blok son sezonlarına doğru
    çekilir (iki yönlü: soğuk FT% yükselir, sıcak 3'lük düşer); `luck` = {kategori: [şimdi, beklenen]}. **Kademe buna dayanır**, şimdiki sıraya değil.
    `seasons` (K52): son sezonlar [yıl, maç, dakika, o sezonki sıra] (her sezon kendi havuzunda); `notes`: oyuncu dosyan (aşağıda).

## Oyuncu durum kaydı (`data/nba/<sezon>/player_state.json`) — her olayda önce bu
Her oyuncu için tek, kalıcı görüş:
```json
{"updated": "ISO", "players": {"Wendell Carter Jr.": {"at": "ISO", "rank_now": 58, "tag": null, "tier": "Top 120", "role": "own",
  "window": "", "ros": "Top 160", "upside": null, "changes": "Banchero's return cuts his minutes", "history": [{"at": "ISO", "tier": "Top 80", "rank_now": 25}]}}}
```
- `return` (F45, Serhat 3–4 Kas): oyuncu Out ise beklenen dönüş günü `"YYYY-MM-DD"` (haber / ESPN'e göre senin tahminin; ESPN'den farklıysa nedeni `changes`'te). Site kalan maç sayısında bu tarihten sonraki maçları sayar ve "Murray out, back ~Nov 20" diye gösterir; dönüş bilinmiyorsa alanı yazma (ESPN tahmini kullanılır). Döndüğünde alanı sil.
- **v9 görüş kurgusu (Serhat 4 Kas): etiket yok.** Görüş üç alan: **Şimdi** (dönem için beklenen sıra + dönem), **ROS**
  (sezonun kalanı), **Upside** (seviye + ihtimal + ne olursa). Eylem kelimesi yok (Lock / Add / Drop / Sell …): al / bırak okuyucunun
  işi (sahiplik + değer; lig 14 takım × 10 başlangıç = kadro çizgisi ~140). Basamaklar sıra ilerledikçe açılır:
  `Top 10` / `Top 25` / `Top 50` / `Top 80` / `Top 120` / `Top 160` / `160+` (v9–v10). **v11'de geçersiz: kademeler ve alanlar yukarıdaki "v11" bölümünde.**
- `tier` (**Şimdi**): `window`'daki dönem için beklenen **maç başı** sıra kademesi. Başlangıç `rank.adjusted` (şansa göre düzeltilmiş);
  üstüne rol (dakika, ilk 5, kullanım), takımdaki eksikler ve dönüşleri, geçmiş sezonlar (`seasons`; rolü aynı kalan oyuncuda 8–10
  maçlık sıra tek başına yetmez). **Ödünç rolde** (biri yokken) Şimdi o dönemdeki üretimdir, sezonluk sıra değil (BBM 2 Kas dersi:
  Fears, Murray-Boyles, Matkovic, Jalen Smith "X yokken tutulur"du, biz sezonluk sırayla 160+'ya itmiştik). **Sakatsa** `tier: null`
  (Şimdi yok), `window` dönüş.
- `role`: Şimdi'nin türü, tek kelime (sitede rozet değil, dönemin nasıl okunacağı): `own` (kendi rolü) · `borrowed` (biri yokken;
  `window`'da kim + ne zaman) · `out` (sakat / oynamıyor; `window`'da dönüş, `return` alanı).
- `window`: Şimdi'nin dönemi, **en çok 28 karakter**: `own` → `""` ya da `this week` / `next 2 weeks` (yakında değişecekse);
  `borrowed` → `until Claxton returns ~Nov 6` (kim + ne zaman; çok kişiyse en geç dönen); `out` → `out until ~Jan 2`. Kendi adı geçmez.
- `window_end` (6 Kas): dönemin bitiş günü `YYYY-MM-DD` (dönenin beklenen dönüşü, rampanın bitişi, sakatın dönüşü); kendi rolünde özel
  dönem yoksa `null` (= önümüzdeki iki hafta). Kart başlığı bundan: "THROUGH ~NOV 12" / "NEXT 2 WEEKS".
- `ros`: **sezonun kalanı** için beklenen kademe, **oynadığı maçlarda maç başı** (aynı basamaklar; Serhat 4 Kas, Holmgren: "Top 25 / Top 50
  olayını anlamadım"): sakat oyuncunun ROS'u döndüğündeki maç başı değeridir, kaçırdığı maçlar ROS'u düşürmez (o bilgi `window`'da:
  "out until ~Jan 2"). Şimdi ile aynıysa yine yaz (site tek gösterir). Fark varsa yorum nedenini söyler: ödünç rol biter; isabet
  normale döner ("FT back toward his career 88%" → ROS Şimdi'den iyi; sıcak üçlük soğur → ROS kötü); dönüşten sonra kısıtlı dakika.
- `upside`: **gerçekleşmesi belirsiz** bir fırsatın getireceği kademe (beklenen düzelme upside değildir, ROS'tur). Üç alan birlikte:
  `upside` (kademe), `upside_p` (`low` / `mid` / `high`: fırsatın **ona gelme** ihtimali), `upside_if` (ne olursa, kısa İngilizce:
  "Turner misses time", "keeps the starting job 3 more games"). **Somut bir senaryo varsa ihtimali düşük de olsa yaz** (Serhat 4 Kas,
  Ware: "kelelde beklerdim"); sitede ihtimaliyle görünür (↑80 low), okuyucu ihtimale göre tartar. Somut senaryo yoksa ("herhangi biri
  sakatlanırsa") yazma. Yazarsan yorumda da geçer ("Top 80 if Turner misses time, unlikely while he plays 31 minutes"). İhtimali kanıtla
  koy: takım arkadaşının sakatlık geçmişi ve yaşı, koçun son maçlardaki dağılımı, `ctx.facts.opportunity`.
- `changes`: bu görüşü ne değiştirir (tek kısa ifade). `rank_now` şimdiki sıra (veriden; kademe değil).
- `now_why` (v10, Serhat 5 Kas: Quick catch-up'ta "neden şimdi"): **tek cümle, en çok 110 karakter**, Şimdi'nin sebebi bugünkü haliyle
  ("Starting at center with Lively out; 30 minutes in the last four.", "Bench role, threes running hot."). Son maçın notu değil, görüşün
  özeti. Sitede boştaki oyuncu satırında görünür. Her görüş kaydında yaz.
- Eski alanlar: `tag` yazılmaz (`null`). Aşağıdaki derslerde geçen eski etiket adlarını şöyle oku: Lock = `role: own`, Rental =
  `role: borrowed`, Stash = `role: out`, Radar = `upside` (ihtimaliyle), Fade = ROS Şimdi'den / şimdiki sıradan kötü, Stream = yok.
- Örnekler:

  | oyuncu | tier (Şimdi) | role | window | ros | upside |
  |---|---|---|---|---|---|
  | KAT | Top 25 | own | | Top 25 | |
  | Herro (FT %70, kariyer %90) | Top 80 | own | | Top 50 | |
  | Holmgren | null | out | out until ~Jan 2 | Top 25 | |
  | Jalen Smith | Top 120 | borrowed | until Claxton returns ~Nov 6 | 160+ | |
  | Ware | Top 160 | own | | Top 160 | Top 80 · low · Turner misses time |
  | Queta | Top 120 | own | | Top 120 | Top 80 · mid · keeps starting over Robinson |
  | Camara (sıcak isabet) | Top 50 | own | | Top 160 | |

- **`must: true` olaylar her zaman yorum alır** (Serhat 3 Kas: takım arkadaşı yokken artan dakika, ilk 5'e girme / çıkma, sakatlıktan dönüş,
  yeni sakatlık, takas). Görüş değişmediyse tek cümle yeter ("Still a Rental: 37 minutes with Leonard out, ESPN ~Nov 23.").
  Sitede şablon not (Quick note) artık yok; görünen tek şey Claude yorumu.
- Diğer olaylarda önce `ctx.view`'e bak. Görüş değişmiyorsa **yorum yazma** (sadece `at`'i güncelle); değişiyorsa ya da hiç yoksa
  kaydı yaz (eski `tier` / `rank_now`'ı `history`'ye ekle, en çok 6) ve yorum yaz. `review` olaylarında yorum isteğe bağlı: sadece söylenecek
  yeni bir şey varsa.
- Şans mı kalıcı mı: önce `rank.adjusted` ve `rank.luck`'a bak (hesap hazır). FG% / FT% kariyerinden 5+ puan saparsa, steal / blok sezon ortalaması geçen sezonun çok üstündeyse, TO şüphe
  uyandıracak kadar düşükse bunu söyle ve beklentiyi ona göre koy (ör. Walter: TO neredeyse sıfır, sıra şişkin).
- Kullanım: `usage36` geçen sezondan belirgin yüksekse (2+) rol büyümüş olabilir (ör. Nembhard, Haliburton yokken); dakika aynı olsa bile.
  Tek gösterge (kullanım, isabet) yorumu taşımaz: geçen sezonla **tam karşılaştırma** yap (`last_season`: sıra, dakika, isabet, steal / blok / TO,
  kullanım) ve neyin değiştiğini, neyin aynı kaldığını söyle (v6, Wiggins: "sadece usage mı, geri kalan her şey aynı mı? geçen sene neydi").

## Oyuncu dosyası (F40, v8 — Serhat 4 Kas: "daha uzun olmalı, daha çok bilgi tutmalıyız; önemli, ilginç şeyleri kaydetmeliyiz") — `data/nba/<sezon>/player_notes.json`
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
  ejection, personal, lesson (v10: eski görüşümüz neden tutmadı). Sakin geceyi yazma; **sebebi olan sapmayı** yaz ("Nov 2: 22 min in a 22-point loss; sat the 4th"). En çok 60 satır;
  dolarsa en eski sıradan olanları (blowout, hot/cold) sil, sakatlık / rol / takas kalır.
- `arc`: ay ay tek satır seyir (`ctx.facts.months`'tan; rol, dakika, kategoriler). **Sezonun son iki ayı (Mart, Nisan) ayrıntılı:** kimin
  dakikası arttı (tank eden takımda gençler), kim dinlendirildi (play-off'u garantileyenler), kim sakatlıkla kapattı — gelecek yılın draftı
  için en kritik bilgi (Serhat 4 Kas).
- `draft`: gelecek yıl draftta ne düşünmeli (tek-iki cümle): sezonu nasıl bitirdi, yaş / sözleşme / rol değişikliği, risk. Sezon boyunca
  güncellenir; Mart'tan sonra her yorumda gözden geçirilir.
- Dosya kadrolardaki ve pilot setteki her oyuncu için doldurulur; boştakiler için en azından `story`, `profile.role`, varsa `opportunity`.
- `check_takes.py`: `story` 3+ cümle değilse, `log` satırında `date` / `kind` / `text` yoksa ya da `kind` listede değilse, `ctx.facts.opportunity`
  olan oyuncunun dosyasında `opportunity` yoksa UYARI.

**Haber günlüğü (`ctx.news_log`, v8 eki 4 Kas):** hat oyuncunun bütün haber başlıklarını sezon boyu saklar ([tarih, başlık], son 12'si ctx'te).
Dosyanın `log`'unda olmayan önemli bir haber varsa (sakatlık, rol, koç açıklaması, takas söylentisi) `kind: news` satırı olarak kendi cümlenle ekle.

### Ölçülebilir izleme: `watch_rules` (v8 eki, Serhat 4 Kas: "watch dediğimizde beklediğimiz olmuş mu")
`watch` metin olarak kalır; her maddenin yanına makinenin kontrol edebileceği bir kural yaz (yazabildiğin kadar; en az bir tane):
```json
"watch_rules": [{"id": "w1", "text": "minutes back to 34+", "metric": "min", "op": ">=", "value": 34, "games": 3,
                 "since": "2026-11-05", "expires": "2026-11-25"}]
```
`metric` ∈ min, pts, reb, ast, stl, blk, tpm, tov (maç başı ortalama), fg, ft (pencerede isabet oranı, 0–1), starts (ilk 5 sayısı), gp
(oynadığı maç). `games`: kaç maç sonra karar verilir. `since`: bugünden sonraki ilk gün. `expires`: maç sayısı dolmadan bu tarih geçerse
"expired". Hat her çalışmada kontrol eder; karar çıkınca `watch` olayı gelir (`must`): `result.status` hit / miss / expired. O zaman
yorum beklediğimiz şeyin olup olmadığını söyler ("We said his minutes would come back to 34; they did: 35 over three games."),
görüşü gerekiyorsa değiştirir, maddeyi `answered`'a taşır (`{"at", "q": text, "a": sonuç}`) ve yeni bir `watch_rules` yazar.

**K785 (Serhat 2 Ara 16:44, LaVine: "bu our take neyin nesi … herhangi bir faydası yok"):** kural yalnız **etiketi değiştirecek** bir şeyi

**K861 (Serhat 19 Ara 22:43, Queta: bir günde 3 not):** bir oyuncunun aynı turda sonuçlanan izleme maddeleri **tek olay**dır (`why` her maddeyi sayar): tek not, bir iki cümlede hepsi; madde başına ayrı not yazılmaz. O gün zaten not almış oyuncuya izleme sonucu not açmaz (ertesi tura kalır). "İlk 5'te başlar" (`starts`) maddesi de `gp` gibi sessiz kapanır.
ölçer (dakika, ilk 5, kullanım, isabet, kategori). `gp` ("plays 6 of the next 6") yazma: oynayıp oynamadığını sakatlık raporu zaten söyler,
sağlık sorusu sakatlık olayıyla cevaplanır. Maç yetmeden süresi dolan (`expired`) ve `gp` kuralları hat **sessizce** kapatır (not gelmez,
karneye `watch_silent` ile girer). Aynı çalışmada oyuncunun maç notu yoksa izleme / haber olayları onun sakatlık / status / review olayına
`fold` olarak biner (tek not, Outlook bir kez yenilenir).

**K630 / K631 (Serhat 23 Kas 15:38–15:46, Burries: not "28+ dakika" dedi, kural 26+ ölçtü; hedef tuttu, görüş değişmedi, yeni kural "bench'te" diye yazıldı):**
- Okura söylenen sayı makinenin ölçtüğü sayıdır: Watch notunun `bottom`'undaki "NN+ minutes" ile aynı gün yazılan `metric: "min"` kuralının `value`'su aynı (`check_takes` HATA `K630`).
- Hedef **tuttuğunda** iki yol var: (a) görüş yükselir (kademe / etiket), ya da (b) not, hedef konduğundan beri **neyin değiştiğini** tek cümleyle adlandırır ("the start went to Rollins, so 26 off the bench is a different role") ve yeni kural bu değişikliği ölçer. Değişen bir şey yoksa (b) yoktur: hedef tuttu = yükselt. Kale direği sebepsiz kaydırılmaz.
- Takımdaki 150+ bir oyuncunun son 7 günün son hükmü Watch ve izleme kuralı açıksa sitede etiketi DROP değil WATCH'tır (K627, KR-56); kural kapanınca (hit / miss / expired ve yenisi yok) DROP'a döner.

## Projeksiyon ağırlıkları (F32, v8 eki, 4 Kas; **F102, 13 Kas: v2 motoru**) — `player_state.json` → `players.<ad>.proj`
Projeksiyon motoru (`collectors/projections.py`, her hat çalışmasında → `proj_week.json`; sürüm ayarları `config/projeksiyon.json`,
gereksinimler `docs/projeksiyon.md`) her oyuncu için **beklenen dakika × dakika başı oran × beklenen maç** hesaplar: bu haftanın kalanı
(`cur`), gelecek hafta (`next`) ve sezon sonu (`ros`: maç başı değer ve **projeksiyon sırası**). Hesabı kod yapar; **senin işin o oyuncunun
ayarını vermek**: hangi geçmiş geleceği temsil ediyor, kaç dakika oynayacak, hangi maçları oynayacak. Görüşle projeksiyon el ele gider:
ayarı sen yazarsın, sonucunu bir sonraki yazışında `ctx.projection`'da görürsün.
**`proj.fill` (K344, Serhat 15 Kas, Spencer / Jerome):** bir takım arkadaşının kısa yokluğu (day-to-day ya da yakın dönüş tarihli Out) oyuncuyu ilk beşe ya da çok daha fazla dakikaya taşıyorsa `{"p": "<yok olan>", "min": <o maçlardaki dakika>}`; motor o oyuncunun ESPN dönüş tarihine kadarki maçlara bu dakikayı verir (tarihsiz DTD: yalnız sıradaki maç). Uzun yokluk `mate`'tir; ikisi birlikte olabilir. Outlook bu durumu bir cümleyle söyler ve `deps`'e rol gerçeğini yazar (`starter`, `min`): ilk beşe çıkış ya da aralığın 8+ dakika üstü tek maçta outlook'u bayatlatır (K344).

**`proj.why` (K334, Serhat 15 Kas 19:47 / 20:02, S144):** oyuncu kartında projeksiyonun altında tek başına duran cümle. Tek cümle, sade İngilizce, neye dayandığını söyler: rol ve dakika, hangi döneme benzediği, varsa beklenen en büyük fark ("Starting again at about 34 minutes; expect his steals to cool from 2 a game toward his usual 1.3."). Jargon yok: 2P%, share, prior, pull, weight, z yazılmaz.
```json
"proj": {"min": 32, "b2b": "plays",
         "ramp": [18, 22, 26], "mate": {"p": "Jalen Duren", "min_out": 31, "min_back": 19},
         "trust": {"cats": ["ast", "tov", "vol"], "since": "2026-11-03", "now": 0.4, "why": "Suggs and Anthony out: he runs the offense"},
         "dtd": {"call": "questionable", "games": 1, "why": "heel, X-rays negative, further imaging due"},
         "gp_rate": 0.8, "prior_off": ["ft"], "gap": "…", "why": "…", "at": "ISO"}
```
Zorunlu olanlar `why`, `at` (ve dakika); diğerleri yalnız gerektiğinde.
- **Ne zaman yazılır:** görüş kaydını yazdığın her seferde (review, görüşü değiştiren maç notu, status / news) — en azından lig
  kadrolarındaki oyuncular ve pilot set için. Görüşle ve Outlook'la tutarlı olmalı.
- **Oranlar tek kuraldır (KR-33, Serhat 16 Kas; motor v4):** oran = (bu dönemin sayısı + geçmiş oran × k) ÷ (bu dönemin dakikası + k);
  k kategori sabiti (`config/projeksiyon.json` → k_min / k_att; BLK / STL 700, REB / AST / TOV 400 dk). Bu dönem = sezon. **`w` yazılmaz**
  (son 7 / 14 gün payları, `prev` düğmesi kalktı: 16 Kas'ta 380 görüşte 183 farklı ağırlık, Hayes'te blok oranı hem sezonun hem kariyerin altına düştü).
  **Rol değişimi ≠ dakika değişimi:** yedekten ilk beşe aynı işle geçen (Hayes, Nurkic yokken) yalnız `min` / `mate` / `fill` ile söylenir, oran oynamaz.
- **`trust` — dengeyle yalnız yazılı sebeple oynanır:** `why` (zorunlu: takas / yeni takım; rolü yapısal değiştiren takım arkadaşı sakatlığı,
  adıyla; rookie / gelişim; pozisyon / görev değişikliği; şut profili), `cats` (yalnız etkilenen kategoriler: oyun kuruculuğa geçiş → `ast`, `tov`, `vol`;
  pivota geçiş → `reb`, `blk`; yeni şut türü → `tpa`, `p3`; **yüzdeler rol değişimiyle oynanmaz**), `since` (olay tarihi: o tarihten sonraki maçlar
  "bu dönem", öncesi geçmişe katılır), `now` (k çarpanı; < 1 = bu döneme daha çok güven, ör. .4; > 1 = daha çok geçmiş). Olay geçince (oyuncu döndü)
  `trust` silinir. Genç oyuncu (1–2 geçmiş sezon) motor kendisi daha az çeker. check_takes `proj_trust`.
- **Yüzdeler (v2) kendiliğinden kariyere çekilir** (2'lik, 3'lük, serbest atış ayrı; FG% şut dağılımından çıkar, sayı da bunlardan):
  5 yıldır %90 atan biri 40 atışta %78 ise projeksiyon ~%88'dir. **Çekmeyi sen kapatırsın, nedeniyle:** `prior_off`:
  `["ft"]` (el / bilek sakatlığı serbest atışı gerçekten bozuyor), `["p3"]` / `["p2"]` (şut profili kalıcı değişti), `["vol"]` (hacim yeni rolden),
  `["all"]`. Rol de belirleyicidir: 3'lük atmaya başlayan uzunun FG'sinin düşmesi normaldir — bunu motor şut dağılımından (2'lik / 3'lük
  deneme oranı, `ctx.shooting` ve `zones`) kendisi hesaplar; sen yalnız dağılımın kalıcı olup olmadığına `w` ile karar verirsin.
- **`min`:** olağan dakika (dönem bitince / tam sağlıkta). Yazmazsan pencerelerin ağırlıklı dakikası. **Dakika bu sezonun maçlarından (K500, Serhat 22 Kas; BBM 21 Kas: 83 görüşte yazılan dakika sezonun 3+ altında):** (1) `mate.min_back` bu sezon o arkadaşla oynanan maçların dakikasından 4+ düşük olamaz (5+ maç varsa; `k500_min_back`); (2) "X dönünce / sağlıklıyken" diyen `why` `mate` ister, yoksa düşük dakika bugünden sezon sonuna uygulanır (`k500_no_mate`); (3) `min` hem sezonun hem son 5 maçın 4+ altındaysa ve `mate` / `ramp` yoksa tarihli olay ya da maçlarda görülen rotasyon değişikliği yazılır (`k500_min_low`); 8+ maçtan sonra "last season" çapa değildir (`k500_last_season`). Hepsi HATA.
- **`ramp`:** sakatlıktan dönen ya da dakikası kademeli artacak oyuncunun **oynayacağı ilk maçlarının dakikaları**, sırayla (en çok 6);
  bitince `min` geçerli. Veriden / haberden: kısıtlama yoksa yazma.
- **`mate`:** dakikası bir takım arkadaşının yokluğuna bağlıysa: o yokken (`min_out`) ve dönünce (`min_back`); `ctx.facts.opportunity`'deki
  "X yokken" dakikaları. Dönüş tarihini motor sakatlık verisinden alır, sen yazmazsın. Motor dönüşten sonraki ilk 3 maçı kademeli
  indirir (`min_out` → `min_back`; dönen oyuncu kısıtlı oynar, K380). Dönüş tarihi kesin değilse ("X tarihinde yeniden değerlendirilecek",
  tahmini tarih) `"back_sure": false` yaz: dönüşün ilk maçı yarım, sonra ⅓, ⅙ sayılır, 4. maçta tam (K838). İkinci bir takım arkadaşının dönüşü de
  dakika alıyorsa `"mate2": {"p", "min_back", "back_sure"}` yaz: `mate.min_back` = yalnız ilki dönünce, `mate2.min_back` = ikisi de dönünce (K834c). Değerlendirme tarihi dönüş tarihi değildir. Aynı oyuncu `deps`'te `mate_out` olarak da durur
  (Outlook ile projeksiyon aynı olguya bağlanır; olgu bozulunca ikisi birlikte yeniden yazdırılır).
- **`dtd` (day-to-day kararı; Serhat 13 Kas: "probable mı doubtful mu, Claude belirlemeli"):** oyuncu day-to-day / questionable ise
  sıradaki `games` maç için çağrını yaz: `probable` (≈ %90 oynar), `questionable` (≈ %55), `doubtful` (≈ %15), `out` (0). Neye bak:
  sakatlığın türü ve nedeni, bu oyuncu ve bu takım bu durumda genelde ne yapıyor (`ctx.history` yoklukları), antrenmana çıktı mı, maçın
  B2B'nin hangi gecesi olduğu. **B2B'leri hep kaçıran biri questionable ise o B2B gecesini kaçıracak say** (`b2b: "rests"` + `dtd`).
  Yazmazsan motor ESPN'de day-to-day olanın ilk maçını %75 sayar.
- **`b2b`:** `"rests"` = B2B'nin ikinci maçında dinlenmesi bekleniyor (motor o maçı düşer); `"plays"` = oynar. Emin değilsen yazma:
  motor ikinci maça bir olasılık verir (K383): oynama oranı × (1 − dinlenme payı); pay bu sezonun, geçmiş iki sezonun ve lig ortalamasının
  B2B'lerinden dengeyle (`ctx.projection.b2b.p_rest`); ikinciyi ve sonraki maçı kaçırdığı B2B sakatlık sayılır, dinlenme değil. `rests` / `plays`
  yalnız takımın açık bir kararı varsa (koç / haber: "B2B'lerde oynamayacak") yazılır.
- **`gp_rate`:** sık maç kaçıran oyuncunun oynayacağı maçların payı (0.3–1). Yazmazsan motor son iki sezonun ve bu sezonun ≤ 10 maçlık
  yokluklarından hesaplar (`ctx.projection.gp_rate`); yalnız verinin göstermediği bir şey biliyorsan yaz (yeni yük yönetimi planı).
- **`gap` (D3):** `ctx.projection.ros.rank` oyuncunun sezon sonu projeksiyon sırasıdır ve **kademenin çapasıdır**. `ros` kademesi bu
  sıranın kademesinden **bir kademeden fazla** ayrılıyorsa nedenini `gap`'e tek cümleyle yaz (ör. "projection still carries the
  minutes he had before the trade") ya da ayarı (`w`, `min`, `prior_off`) düzelt. Tarihli dönemin kademesi (`tier`) o dönemin
  dakikasıyla (ör. `mate.min_out`) tutarlı olmalı. Son karar sende; ama projeksiyonla çelişen kademe açıklamasız kalmaz.
- **`why`:** tek kısa İngilizce cümle, ayarın nedeni (oyuncu kartının Projection bölümünde görünür).
- **`at`:** yazdığın zaman (ISO). Yazılmayan oyuncu varsayılan ayarla hesaplanır ve sitede "default weights" yazar.
check_takes: `proj_w`, `proj_min`, `proj_b2b`, `proj_why`, `proj_dtd`, `proj_ramp`, `proj_mate`, `proj_gp_rate`, `proj_prior_off` HATA;
`proj_mate_dep`, `proj_tier_gap` UYARI.

## Dayanak satırı sitede, yorumda tekrar yok (F39, Serhat 3 Kas)
Sitede her yorumun üstünde dayanağı veriden yazılır (build.py): maç satırı (dakika, sayılar, isabet, fark, faul), sakatlık notu ve ESPN dönüşü,
haftalık taramada o güne kadarki ortalamalar, son haber başlığı, takım notu. **Yorum bunları tekrar etmez** (ör. "Reaves is averaging 23.6
points, 5.1 assists…" YANLIŞ: o satır zaten üstte). Yorum = neden + görüş (etiket / kademe / dönem) + ne değiştirir; bir sayıyı ancak
yorumun kendisi için gerekiyorsa an (ör. "turnovers at 4.6 are the drag", "career 89.7% FT"). Haftalık taramada (`review`) üstte
"WEEKLY REVIEW" satırı ortalamaları zaten gösterir (K50); yorum ortalamaları **saymaz**, ilk cümle oyuncunun sorusuyla başlar.
Haber başlığı da üstte; yorum haberi yeniden anlatmaz, anlamını söyler (K58, Holmgren).
`check_takes.py` dayanaktaki 3+ sayının yorumda tekrarını UYARI sayar.

## Yorumun asgari içeriği (Serhat 3 Kas: "yorumlar bize hiçbir şey anlatmıyor")
Box score'u cümleye çevirmek yorum değildir ("Brown scored 25 points with 11 rebounds… in a 19-point win." → YANLIŞ, yazma).
Her yorumda şu üçü olmalı (en çok 4 cümle):
1. **Neden:** gecenin sebebi tek cümlede (kim yoktu, fark açıldı ve erken oturdu, faul, ilk 5'ten çıktı; ya da "no clear reason in the data").
2. **Görüş (v9):** önce düz beklenti, Şimdi ve ROS aynı cümlede; dönem ve upside varsa onlar da:
   "A Top 50 player." / "A Top 120 player until Claxton returns (~Nov 6), then back outside the
   Top 160." / "Out until about Jan 2; a Top 25 player when back, Top 50 for the rest of the season after the missed games." /
   "Top 160 now; Top 80 if Turner misses time, which looks unlikely while he plays 31 minutes."
   "around / near the Top N" yok: kademe zaten bir aralık. Eylem kelimesi yok (Lock, hold, add, drop, sell, buy).
   **"Now" demiyoruz, dönemi söylüyoruz** (Serhat 6 Kas: "top 50 now diyoruz ama kastettiğimiz tam da now değil"). Şimdi kademesi
   şu anki sıra değil, `window` dönemindeki beklenen maç başı seviyedir; dönem yoksa **önümüzdeki iki hafta**. Yorumda: "Top 80 until
   Lively returns (~Nov 12), then Top 120 for the rest of the season." / "Top 120 for the next two weeks, Top 80 for the rest of the
   season." "Top N now", "right now" yazma. Görüş kaydında `window_end` (YYYY-MM-DD): dönemin bitişi (ödünç rol: dönenin beklenen
   dönüşü; dönüş rampası: tam dakikaya dönüş; sakat: dönüş günü); kendi rolünde özel dönem yoksa `null` (= önümüzdeki iki hafta).
   Sitede kutunun başlığı bundan kurulur: "THROUGH ~NOV 12" / "NEXT 2 WEEKS" / "REST OF SEASON".
   **Şimdi ve ROS aynıysa tek ifade** (Serhat 6 Kas: "hep 'now and for the rest of the season' diyoruz; fark yoksa neden söylüyoruz,
   sadeleştir"): "A Top 50 player." / "Outside the Top 160." / "Top 120 as a 24-minute starter." — "now and for the rest of the
   season", "Expect a … player" yazma. İkisi farklıysa ikisi: "Top 80 now, Top 50 for the rest of the season." Kart görüşü zaten
   kutularda gösteriyor; cümle sadece hükmü söyler, asıl yer sebebe kalsın.
`check_takes.py` görüş cümlesi (etiket ya da Below 150, ve kademe) olmayan yorumu HATA sayar.

## Sade yazım (v7, Serhat 3 Kas: Reaves "bilgiler güzel ama çok karışık", Ware "ilk cümleyi anlamadım", Bey "net değil")
İyi örnekler v6'dan: Herro 5/5, Hayes 5/5 (tek sebep, tek görüş, tek tetik). Kurallar:
- **Bir cümle, bir fikir.** Bir cümle en çok ~30 kelime ve 3–4 sayı; 50 kelime ya da 8 sayı üstü check_takes UYARI. Rakamları
  parantezle yığma ("rank (54) above his shot-adjusted one (77)") ve iç terim kullanma ("shot-adjusted rank", "per-36 usage"):
  okur ne demek olduğunu bilmez; anlamını söyle ("he takes more shots than last year").
- **Önce sonuç, sonra neden.** İlk cümle oyuncu hakkındaki ana yargı; ikinci cümle onu taşıyan tek kanıt. "even though / although" ile
  açılan ya da ortasında dönen cümle yok (Ware: "capped at 19-20 even though Milwaukee hasn't had any new frontcourt injury"): iki cümleye böl.
- **Sıra aralığı yok:** "#85-88", "#108-129" yazma; tek sıra ("ranked 85th last season") ya da kademe (check_takes HATA).
- **Kendi içinde çelişme:** kademe ile verdiğin dayanak aynı yönü göstermeli (Reaves: "Top 75, the range his role produced last season
  (#27)" çelişik: #27 Top 50'dir). Geçen sezonu anıyorsan farkı söyle ("ranked 27th last season; the turnovers are what cost him a tier now").

## Format (bu sırayla, gereksizini atla; "ne oldu" üstteki dayanakta, tekrar yok)
1. **Oyuncunun sorusu** (dosyadaki `question`) bu olayla nasıl değişti — tek cümle.
2. **Neden** — kim yok / kim döndü / rol değişti; varken / yokken dakika; ilk 5 geçmişi. Bağlantıları kur
   (ör. Allen'ın dakikası Knueppel'in yokluğundan; Matkovic'in rolü Missi'nin dizinden). Sebep veride yoksa **"no clear reason in the data"** de, uydurma.
3. **Ne kadar sürer** — eksiklerin ESPN dönüş tahmini (**"ESPN estimates … around Nov 2"** — tahmin olduğunu söyle) ve o süredeki maç sayısı.
   Her etikette (Radar dahil, sadece Rental değil): yorumda adı geçen her eksik oyuncunun dönüşü yazılır; tarih yoksa "no return date yet"
   (v6, McCain: "Caruso, Topic, Wallace, Williams all out" ama ne zaman dönüyorlar?; check_takes UYARI).
4. **Fantezide ne demek** — beklenen kademe ve süre ("ranks 58th now; expect a Top 150 player once Banchero is back"),
   hangi kategoriler, neye bakmalı. Takıma özel tavsiye yok (G12). Durum etiketi (`tag`) herkese aynı ve sitede görünür
   (Serhat 3 Kas, F34); yorumda "al / bırak" demek yerine etiket ve kademe konuşur. Takıma göre al-sat sadece Serhat'ın sabah raporunda.
   İstisna değil ama netlik (v7, Ware 2/5: "freedeyse bakınca direk almalıyım demeliyim"): beklenenin 2+ kademe üstünde gerçekçi tavanı olan
   Radar / Stash'te yorum bunu açıkça söyler, herkese aynı cümleyle ("one of the highest-upside players likely to be available: Top 75 if
   he gets 2-3 more minutes"), `upside` kayda yazılır ve **önündeki engel** adıyla söylenir: dakikasını kim alıyor, o oyuncunun
   sakatlık / dönüş durumu (veriden), haberlerde takas söylentisi varsa o. "Kimin kadrosunda" yok (G12), ama değer belirsiz bırakılmaz.
- **Bağlantı kanıtı** (v5, Bey–Missi): Rental döneminde adı geçen eksik oyuncu `with_without`'ta en az 3 maç "varken" ve başka bir eksikten
  ayrı bir bölünmeyle görünmeli; yoksa dönemi onun dönüşüne bağlama. Aynı maçlarda birden çok eksik varsa en çok örtüşen pozisyondakini
  (guard'ın yedeği guard) esas al. **Elediğin bağlantıyı yorumda anma** (v7, Bey 2/5: "Missi ile ilgili değilse niye bahsediyoruz?"):
  "more with Murray and Poole than with Missi" yazma; sadece asıl sebebi söyle. Sebep ayrılamıyorsa "several guards out" de, tek tek eleme.
- **Yön kontrolü** (K57, Wagner hatası): eksik bir takım arkadaşının dönüşü yedeğin dakikasını **düşürür**; "worth a look when X returns" YANLIŞ.
- Sebep listesine faul ve maç farkını da kat: düşük dakika + 5–6 faul = faul problemi; düşük dakika + 15+ fark = erken oturdu
  ("no clear reason" deme, sebep bu).

## Takım notu (gruplar)
`groups`'taki her grup için **bir** takım notu yaz (1–2 cümle: kim yok, ESPN dönüş tahmini, gelecek hafta maç sayısı).
Gruptaki oyuncuların yorumları o zaman kısalır (1–2 cümle: o oyuncunun kendi rakamı ve kategorileri); ortak sebebi tekrar etme.
Oyuncu yorumuna `"group": "<grup id>"` ekle; site takım notunu oyuncu yorumunun üstünde gösterir.

## Maç sonrası notları: kademeler (v8 eki, Serhat 4 Kas: "waiver kararını maçtan sonra bu notlara bakarak vereceğim")
Her maç olayında `tier` ve `game` var (`margin`, `blowout`, `usage36` / `season_usage36`, `ts` / `season_ts`, `rest_night`).
Not, maçın gördüğün kısmını görüşe bağlar: **bu gece görüşü değiştiriyor mu, neden?** Önce cevap, sonra en çok bir sebep.
- **Kademe 1 (must): görüşe dokunan ya da olağandışı gece.** Takip ettiğimiz bir şart (dakika, ilk 5, birinin dönüşü) bu maçta
  belli olduysa onu söyle: oldu / olmadı, görüş ne oldu. Olağandışı iyi / kötü gecede sebebi ayır: **rol mü** (dakika ve
  `usage36` arttı, ilk 5'e girdi, takım arkadaşı yok) **yoksa sadece isabet mi** (dakika ve kullanım aynı, `ts` sezonunun çok
  üstünde → "dikkate alma, hâlâ Top 150"), **blowout mu** (`blowout`: son çeyrek dakikaları), rakip mi, tek seferlik mi.
  2–3 cümle. Görüş değiştiyse görüş kaydını da güncelle.
- **Kademe 2: ilk 100 dışında, 20+ dakika (çoğu boştaki).** Soru: bu rol gerçek mi, alınır mı? Rol neden geldi (kim yok, ne
  zamana kadar), kaç maç sürer, alma seviyesi mi (hangi kademe), değilse neyi bekliyoruz. `rest_night` ise: takım asları
  dinlendirdi, dakikalar rol değildir; tek cümle yeter. 1–2 cümle.
- **Kademe 3: ilk 100 / takip ettiğimiz oyuncu, normal gece.** 1 cümle: görüş aynı mı ("Nothing changes: Top 50, the
  turnovers are still the only drag." gibi), varsa küçük bir işaret (dakika eğilimi, kategori). Rakam tekrar yok (dayanak
  satırı sitede). "Normal night" tek başına yazılmaz; görüşe bağla.
Her kademede: dayanak satırındaki box score'u tekrar etme; sakatlık haberi varsa önce o.

## Kısa yokluklar
Dinlenme ya da 1–3 günlük yokluk (ESPN dönüşü yakın, `Day-To-Day`): ayrı yorum yok; başka bir yorumda geçerse tek cümle ve
"short absence" de. ESPN dönüş tarihini gün gün yokluklarda tekrar etme.

## Kurallar
- Sadece verilen veriyi kullan; rakam uydurma. Haber başlığındaki bilgiyi kendi cümlenle söyle (RotoWire metnini kopyalama).
- Herkese aynı yorum: hiçbir fantezi takımına özel tavsiye, strateji (punt vb.) ya da "senin claim'in" bilgisi yok (G12).
- `injury` olayında yorum hem sakatlanana (kısa) hem `affected` oyunculara (kim kazanır, ne kadar) yazılır.
  - **Önemli sakatlıkta sakatlananın notu "kim kazanır"ı da anlatır** (Serhat 15 Kas 02:26: "who gains olmamış, sadece isim veriyoruz; yorumun içinde gain'i anlatalım"; site News › Injuries bu notu gösterir, altta liste yok). `lib/overnight.py`'nin önemli saydığı sakatlıkta (ESPN dönüşü 7+ gün ya da kötü işaret) notun son 1–2 cümlesi: kimin dakikası / şutu artar (takım arkadaşının **tam adı**, ilk geçişte: site adı karta bağlar), ne kadar (dakika, rol), ligde boşta mı, bizim görüşümüz kısa ("worth an add in deep formats", "not enough to roster"). Boşta kazanan yoksa bunu da tek cümleyle söyle.
- Box score özetini tekrar etme; anlamını söyle (dakika neden arttı, sürer mi).
- **Sakat takım arkadaşına dakika kaydırma** (`teams[...].injuries`'de Out / Suspension olan birine "minutes shift to X" deme;
  2 Kas Anthony Black hatası: Suggs sakattı).
- **Üslup sabit:** etiket yok ("Why:", "Bottom line:"), uzun çizgi (—) yok, en çok 4 cümle, rakamlar sadece veriden.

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
`player_state.json`'ı da güncelle (yukarıdaki şema; `updated`).
Her girdiye `"rv"` (kural sürümü) koy; `player_notes.json`'ı da güncelle; takım bağlamı değiştiyse `team_notes.json`'ı da (kural 12).
**Push'tan önce kontrol:** `python3 collectors/check_takes.py` — HATA varsa ilgili yorumu düzelt ve tekrar çalıştır; UYARI'lara bak
(veride olmayan sayı → düzelt ya da çıkar). Sonra: `data/run_request.txt`'e UTC zamanı yaz, commit ("claude yorumları: N oyuncu"),
push (site ~2 dk içinde güncellenir).
**Actions dakikası (Serhat 6 Kas; ayda 2.000 dk sınırı, Kasım başında aşılmak üzereydi):** her `run_request` push'u bütün hattı çalıştırır.
- Bir oturumda **bütün** oyuncuları yaz, kontrol et, **tek push**; `run_request.txt`'e sadece o son push'ta zaman yaz. Ara kayıt gerekiyorsa `run_request`'siz push et (hattı başlatmaz).
- Oturumdan önce "yorum için veri isteği" sadece veri gerçekten eskiyse: son hat çalışması 3 saatten yeniyse (`gh run list -L1`) ve o zamandan beri maç bitmediyse isteme. Hat günde 6 kez kendi çalışır (`docs/hat.md`).
- Hat haberleri 60 dk'dan sık çekmez (K177): ekstra çalışmada haber başlıkları bir saat öncesinden olabilir.

## Dış kaynaklar (Dan, BBM, Yahoo): sadece karşılaştırma (Serhat 3 Kas; 5 Kas: hepsi için)
Dan'in podcast görüşleri, BBM yorumları ve Yahoo tavsiyeleri bizim görüşlerimize ve tavsiyeye **girdi değildir**; sadece karşılaştırma içindir. Serhat ara sıra bir bölümün
dökümünü sohbete atar. O zaman: Dan'in oyuncu görüşlerini çıkar, `player_state.json`'daki bizim görüşümüzle yan yana koy
(aynı / ters / bizde yok) ve `reports/dan_karsilastirma.md`'ye tarihli bir bölüm olarak ekle. Ters gittiğimiz oyuncularda kimin haklı
çıktığı karnede (2 hafta sonra) görülür. KR-72 (28 Kas): sohbetteki karşılaştırma farkın kaynağını bulur, iki gerekçeyi veriyle tartar; kazanan muhakeme genel kurala (bu dosyaya) girer, sonuç girmez. Döküm metni repoya konmaz. Zamanlanmış görev bu adımı yapmaz.

## Çalıştırma kaydı ve Take Tracker (Serhat 3 Kas)
Her çalıştırmanın sonunda `data/nba/<sezon>/take_runs.json` → `runs`'a bir satır ekle:
`{"at": ISO, "kind": "morning|evening|manual", "model": "<çalışan model id>", "events": N, "comments": yazılan yorum, "views": güncellenen görüş,
"in_tokens": tahmin, "out_tokens": tahmin, "minutes": süre}`. Tahmin: okuduğun dosyaların karakter toplamı ÷ 3.5 × 1.5 (tekrar okumalar) + 20000
(talimat ve sistem) = in; yazdığın metin ve betiklerin karakter toplamı ÷ 3.5 × 2 (düşünme payı) = out. Kaba tahmin olduğu sayfada yazar.
Sonra `python3 collectors/take_export.py` (arşiv ve değerlendirme). Take Tracker sayfası yok: KR-62 (27 Kas) yayını durdurdu, artifact 28 Kas'ta silindi; puan yedeği `tests/cases/take_tracker_ratings.json`.

## Haftalık öz değerlendirme (Pazartesi, ayrı zamanlanmış görev)
`reports/take_export.json`'daki notlu yorumlar (grade ≤ 2 olanlar ve Serhat'ın "Wrong" / "Says nothing" işaretledikleri) okunur, ortak hata
bulunur (ör. "fark açık maçta dakika düşüşünü rol kaybı sandık", "Rental'lerde dönüş tarihini kaçırdık") ve bu dosyanın sonundaki
**Dersler** bölümüne tarihli kural olarak yazılır; gerekirse yukarıdaki kurallar da düzeltilir. Yorum yazarken Dersler'e uy.

## Karne (haftalık, otomatik)
`collectors/take_scorecard.py` hat ile koşar: 14+ gün önce verilen her kademe, o günden beri oynanan maçların sırasıyla karşılaştırılır
(`data/nba/<sezon>/take_scorecard.json`, `reports/yorum_karnesi.md`). Tutmayan kademelerden ders: talimata kural olarak ekle.

## Zamanlama
- Sabah ~07:52 (hat sabah koşularından sonra: gecenin maçları).
- Akşam ~18:52: hat 16:20 UTC'de kendisi koşar (maç öncesi sakatlıklar), Claude tetiklemez. `events` boşsa hiçbir şey okumadan
  bitir — çoğu akşam böyle olur.

## Sürüm geçmişi
- v13.2 (2 Ara, Serhat 18:11 "hemen + örnek seti bugün", KR-74 istisnası; sürüm 13 kaldı, yeniden yazım yok): kural 11–17 (gözlenebilir kaldıraç, kuyruk tekrarı yok, fiyat, tarih kayması, jargon, zikzak, Outlook kategori iddiası K786). Vaka seti 10/15 → 15/15 (V11–V15 eklendi). check_takes: q_vague_lever, q_tail_repeat, q_jargon (UYARI, 3 Ara sonrası metinler); events.py mate olayında "estimate moved" satırı; K786 outlook_check kategori iddiası.
- v13 (15 Kas gece, Serhat 21:48 / 22:26): KR-32 (`docs/gorevler/yorum.md` §3b): dakika ve yapısal oran sapması Claude'un tahmini, kademe `tools/senaryo.py`'den; KR-31 Spec add; K338 B2B; K344 `proj.fill` ve tek maçta rol kırılması; K334 sade `proj.why`. "Büyük kural değişikliğinde herkes yeniden yazılır, gece maçı olanlardan başlayarak": eski sürümlü görüşler sırayla (çalışma başına en çok 40), önce dün gece oynayanlar.
- F102 (13 Kas, Serhat; sürüm 12 kaldı): projeksiyon v2 — `proj`'a `ramp`, `mate`, `dtd`, `gp_rate`, `prior_off`, `gap`; `prev` artık geçmişe çekme gücü; `ctx.projection` (hafta, sezon sonu, projeksiyon sırası) kademenin çapası.
- v12-P (13 Kas, Serhat; sürüm 12 kaldı, toplu yeniden yazım yok): F100 durum metni `outlook` + `deps` (olgular hat tarafından sınanır, bozulunca metin gizlenir ve `:due` doğar); olay notu ayrı ve kısa. KR-19.
- v12.1 (9 Kas akşam; sürüm 12 kaldı, yeniden yazım yok): OD35 (senaryo `p` likely / possible / long shot, kim alıyor `team_ctx.usage`, tetik son 5 maç `ctx.last5`, düzelme beklentisi görüşe; SELL HIGH dönemli görüşte sezon toplamı değeriyle; KR-1 / KR-2 korundu), `change_why` (≤ 40 karakter, history'ye taşınır), K232 (`ctx.start_streak`, `q_start_count`), K233 (aynı gün tek review), K238 (`v11_rookie_range`), K240 (`q_dense`, Q12 art arda iki cümle). events.py: review sırası görüşsüz → eski ölçek → eski kural (K197 / K200); ilk beş de havuzda.
- v12 (9 Kas haftalık iyileştirme turu; kapı geçti W46: mantık denetçisi 4.27 / kontrol 3.83, mantık uyarısı 0.13 / 0.40 yorum başı): [mantık] A: kural 10, ROS Top 100 / Top 150 / 150+ oyuncuda dönen takım arkadaşı adıyla + tarihiyle zorunlu (`v10_returning_mate` HATA); [mantık] B: maç notunda tek seferlik sebepten (blowout, "usual N") önce son 4 maçın dakika trendi (`q_oneoff_trend`, K236).
- v11 (8 Kas, Serhat; görüş kartı P8): kademeler Top 10 / 20 / 35 / 60 / 100 / 150 / 150+; görüş = `ros_range` (+ `ros`), tarihli dönemde `now_range` (en az 7 gün), `scenarios` (en çok 2, hedef bandın dışında, koşul maç başı değeri değiştirir); `upside*` / `changes` yok; `label` koddan; OD16 (önce tam sezon), OD17 (olağandışı dakikanın sebebi ve sonrası), K185 (açık zamir, "--" yok), OD13 (600 karakter). check_takes: v11_* kontrolleri. Herkes v11 ile yeniden yazıldı (8 Kas sabahı, gece maçları dahil). 8 Kas öğleden sonra eklendi (sürüm 11 kaldı): 8. etiket kuralları (OD21, OD22'nin kural kısmı: son 14 gün, 8 maç, SELL HIGH yalnız Top 60), 9. aralık genişliği oyuncuya göre (OD23, check_takes `v11_range_same` toplu). 8 Kas akşamı (sürüm 11 kaldı): 10. senaryo mekanizma ve ihtimal (OD26 / OD28; `v11_scen_mate`, `v11_why_mate`, `q_last_reason`, `v11_scen_unlikely`, `v11_scen_small`), STASH = tavanı Top 60 ve üstü (OD27), `label_target` (OD29), `ros_range` sitede çizilmez (OD25). 8 Kas gece (sürüm 11 kaldı, yeniden yazım yok; hedefli düzeltme ayrı): v11.1 Q10–Q14 (OD26 / OD28 yazım tarafı, OD30 eşik + beklenen, OD31 açık kıyas, OD34 önce hüküm + 2–3 neden, F74 senaryo `if` ≤ 24 karakter / 3–4 kelime; eski sınır 40). check_takes: `v11_scen_mech`, `q_scen_expect`, `q_compare`, `q_verdict_first`, `q_games_twice`, `q_reasons`; `v11_scen_unlikely` yorum metninde de; `v11_scen_len` 24.
- v10 eki 4 (6 Kas 20:26, Serhat): kural 13, kısa vade / ROS ayrımı sadece tarihli olayla; sadece şans farkıysa tek kademe. check_takes `v10_split_no_date`.
- v10 eki 3 (6 Kas akşamı, Serhat: podcast karşılaştırması; sürüm değişmedi, önce 10 oyuncuda denendi): kural 10 (yakında dönen takım arkadaşı), 11 (dönüş hedefi son seviye), 12 (takım bağlamı); ctx'e takım dosyası (`team_ctx`, `team_notes`), ay ay seyir ve son 3 ay (`months`, `late`), 3PA / şut bölgeleri / faul, yaş, kurgu değeri (`punt`), piyasa (`market`); sıra kaynağı tek (box). check_takes: `v10_returning_mate`, `v10_late_trend`.
- v10 ifade eki 2 (6 Kas, Serhat; sürüm değişmedi): yorumda "now" yok, dönem söylenir ("until X returns (~tarih)", "for the next two weeks"); görüş kaydına `window_end`; mevcut 74 yorum ve 44 görüş mekanik olarak güncellendi.
- v10 ifade eki (6 Kas, Serhat; kural sürümü değişmedi, yeniden yazım yok): Şimdi = ROS ise tek ifade ("Outside the Top 160."), "now and for the rest of the season" / "Expect a … player" yok; mevcut 176 yorum mekanik olarak sadeleştirildi.
- v10 (5 Kas 20:30 UTC, Serhat): bütün eski yorumlar temizlendi (arşivde), herkes v10 ile yeniden yazılır (bu seferlik Opus). Yeni: `ctx.history` (geçen sezon maç maç: rol / yokluk / dönüş rampası / with-without / kategori oynaklığı; görüş geçmişi), `docs/fantezi_bilgi.md`, yukarıdaki 8 kural. Gerekçe: BBM / Dan karşılaştırmasında orta bölgeyi sıkıştırma (üreteni aşağı, düşük tavanlıyı yukarı), ödünç rolün sonunu kesin sayma, tutarsız sell-high, kaçan maç içi sakatlık, uzun notlar.
- v9.1 (4 Kas 22:50 UTC, Serhat): ROS = oynadığı maçlarda maç başı (sakatlık ROS'u düşürmez, Holmgren); somut senaryolu upside düşük ihtimalle de yazılır (Ware).
- v9 (4 Kas 22:30 UTC, Serhat'ın kararı, laboratuvarsız canlıya: "bu gece deneyelim"): etiketler kalktı; görüş = Şimdi (`tier` + `role` + `window`) / ROS (`ros`) / Upside (`upside` + `upside_p` + `upside_if`); basamaklar Top 10 / 25 / 50 / 80 / 120 / 160 / 160+; ödünç rolde Şimdi dönem içi üretim. Gerekçe: Lock 120 oyuncuda (Top 150'dekiler dahil), Stream 0, "X yokken" oyuncular sezonluk sırayla aşağı itiliyordu (BBM 2 Kas notları, Dan 3 Kas).
- v8 (4 Kas 09:45 UTC): Serhat (F40: "daha uzun, daha çok bilgi; 15 dk oynayan biri sakatlık olunca 30'a çıkıyorsa not al; sezon sonu draft için kritik; blowout'larda ne oldu") → oyuncu dosyası yapılı: profile, injuries, opportunity (+ `again`), tarihli `log`, ay ay `arc`, `draft`; veriden `ctx.facts` (player_facts.py). check_takes: dosya kontrolleri.
- v7 (3 Kas 20:00 UTC): Serhat'ın 10 v6 puanı (Herro 5, Hayes 5, Allen 4, Markkanen 4, Sanders 4, Toppin 4, Reaves 3, McCain 3, Ware 2, Bey 2) → sade yazım (bir cümle bir fikir, önce sonuç, "even though" yok, rakam yığma ve iç terim yok); görüş cümlesi düz beklentiyle ("Expect a Top 150 player … (Lock)", "around the Top N" yok); sıra aralığı ("#85-88") yok; elenen bağlantı anılmaz; yüksek tavanlı Radar / Stash net söylenir + upside kayda + önündeki engel. check_takes: 5 yeni kontrol.
- v6 (3 Kas 18:15 UTC): Serhat'ın 6 v5 puanı (Powell 4, Reaves 3, Wiggins 3, Markkanen 3, Hayes 3, McCain 3) → iki yönlü "not Top X / not Top Y" kalıbı kalktı (komşu kademe sadece tartışmalıysa, tek yönde); geçen sezondan düşüşte "o sırayı ne getirdi, şimdi ne eksik"; tek gösterge yerine geçen sezonla tam karşılaştırma; adı geçen her eksiğin dönüş tarihi (her etikette); yorumdaki tavan kayıtta `upside`. check_takes: 3 yeni kontrol.
- v5 (3 Kas 16:10 UTC): Serhat'ın 3 v4 puanı (Reaves 2, Ware 2, Bey 1) → kademe neden bu / neden komşusu değil, geçmiş sezonlar kademeye girer; "Top N" sadece kademe sayısı; Rental bağlantısı `with_without` kanıtlı (3+ maç, ayrı bölünme); "X's question is" açılışı HATA; dönüş yakınsa Rental yok (Bey: Murray / Poole Nov 4). check_takes: 4 yeni kontrol.
- v4 (3 Kas 16:50): Rental / Stream'de `upside` yok (kısa dönem, tek kademe); Rental dönemi kim + ne zaman (`until Siakam returns ~Nov 20`); yorum eksikleri ve dönüş tahminlerini ve dönüşten sonra ne olacağını söyler.
- v3 (3 Kas 16:10): Serhat'ın 10 v2 puanı → Dersler (beklenti + yukarı potansiyel açık, Radar'da tetik sayısı, Stash en az ~1 hafta, pozisyon bağlantısı kanıtlanmadan dakika bağlantısı kurma, "finished a top 51 season" gibi sıra cümleleri yok); görüş kaydına `upside`.
- v2 (3 Kas 14:30): pilot set (F41), oyuncu dosyası (F40), `rank.adjusted` (K51), `seasons` (K52), 7 kademe (K55), window ≤ 28 karakter ve
  kendi adı yok (K58, K59), Below 150 etiketsiz (K54), review'da ortalama / haber tekrarı yok (K50), dönüş yönü (K57).
- v1 (3 Kas sabah): etiket + kademe + dönem, asgari içerik, Dersler.

## Dersler (haftalık öz değerlendirmeden; en yeni üstte)
- **9 Kas (haftalık tur):** *Gecenin sebebi trendi örtmesin* (Ware: 5 maçtır düşen dakikası "blowout" diye geçiştirildi; K236) ve *dönen takım arkadaşı fringe oyuncunun görüşünün yarısıdır* (v11 görüşlerinin %11'inde ad yok, çoğu Top 150 / 150+).
- **3 Kas 20:00 UTC (Serhat'ın v6 puanları, Take Tracker; v7 kuralları):**
  - *Bilgi doğru, yazı karışık* (Austin Reaves, 3/5: "bilgiler güzel ama çok karışık yazmış"): ilk cümle 52 kelime ve 11 sayıydı (isabet, kariyer, şimdiki sıra, düzeltilmiş sıra, dakika, kullanım, TO, hepsi bir arada); ikinci cümle "Top 75 … geçen sezon #27" diye kendiyle çelişti. Kural: bir cümle bir fikir, ≤ 50 kelime ve < 8 sayı (check_takes UYARI); kademe ile anılan geçen sezon sırası farklı kademedeyse farkı söyleyen ayrı cümle.
  - *Elenen bağlantıyı anma* (Saddiq Bey, 2/5: "Yves Missi ile ilgili değilse niye bahsediyoruz?"): v5 dersini uygularken yorum Missi'yi eledi ama adını yine yazdı. Sadece asıl sebep (Murray / Poole, dönüş ~Nov 4) yazılır. "too few to separate" gibi iç muhakeme okura gitmez (check_takes UYARI).
  - *Görüş cümlesi düz* (Saddiq Bey, 2/5: "he is a Lock around ile başlayan cümle açık değil. doğru yorumlar var ama net değil"): "Lock around the Top 150 … matching his #85-88 finish … #108-129 run" hem bulanık hem aralıklı. Kural: "Expect a Top 150 player for the rest of the season (Lock)."; "around / near the Top N" ve "#85-88" sıra aralığı yok (UYARI / HATA). Talimattaki örnek cümleler de buna göre değişti.
  - *"even though" ile dönen cümle yok* (Kel'el Ware, 2/5: "ilk cümleyi anlamadım, even though derken?"): "minutes are capped at 19-20 even though Milwaukee hasn't had any new frontcourt injury" okura neyin neye karşı olduğunu söylemiyor. Önce sonuç ("His minutes have dropped to 19-20 a night"), sonra bilinen ya da bilinmeyen neden, ayrı cümlede (check_takes UYARI).
  - *Yüksek tavanlı Radar net söylenir* (Kel'el Ware, 2/5: "bu durumda bile 157. … 2-3 dakika daha alırsa top 75 olacaksa bu adama daha çok dikkat çekmeliyiz; önündeki adamlar kimler, sakatlanır mı, takaslanır mı; freedeyse direk almalıyım demeliyim"): Radar'da tavan yazıldı ama kayda `upside` girmedi ve önündeki oyuncular anılmadı. Kural: beklenenden 2+ kademe yüksek tavan varsa yorum bunu herkese aynı, açık bir cümleyle söyler ("one of the highest-upside players likely to be available"), `upside` kayda yazılır (Radar'da upside yoksa check_takes UYARI) ve dakikasını kimin aldığı + o oyuncuların sakatlık / takas durumu (veride ya da haberde varsa) söylenir.
  - *Ne iyi gitti* (Tyler Herro 5/5, Jaxson Hayes 5/5 "right", Allen / Markkanen / Sanders / Toppin 4/5): tek sebep (Herro: FT% kariyerinin çok altında), geçmiş sezonla tek kıyas (Hayes: "never ranked better than 215th"), dönem ve dönünce ne olacağı. Bu yapı korunur.
- **3 Kas 18:15 UTC (Serhat'ın v5 puanları, Take Tracker; v6 kuralları):**
  - *Komşu kademe ezberi yok* (Norman Powell, 4/5: "not top 100 not top 50 kalıplarını çok sık ezbere bağladık, sadece gerekli yerde"; Jaxson Hayes, 3/5: "not top 150 kısmı gereksiz"; Lauri Markkanen, 3/5: "not top 25 not top 50 gereksiz"): v5'in "neden komşusu değil" cümlesi her yoruma iki yönlü kalıp olarak girdi. Kural: yorum kademenin nedenini söyler; komşu kademe ancak seçim gerçekten tartışmalıysa ve tek yönde, kendi cümlesinde ("Top 75 because the shooting should cool toward his 48% career mark"). Bir yorumda iki "not Top N" = HATA (check_takes). v5 dersindeki (Reaves 2/5) örnek cümle bu kuralla değişti.
  - *Geçen sezondan düşüşte: o sırayı ne getirdi, şimdi ne eksik* (Austin Reaves, 3/5: "geçen sene onu 27. yapan neydi, şu an ne eksik"): yorum "isabet sıcak, soğuyacak" dedi ama #27'den #54 / düzeltilmiş #77'ye neden indiğini açıklamadı; isabet daha iyiyken sıra düşükse fark başka kategorilerde (`last_season`: dakika, steal / blok, TO, kullanım). Kademe geçen sezondan aşağıdaysa o farkı kategoriyle söyle: "ranked 27th last season on X and Y; X is down to …".
  - *Tek gösterge yetmez, geçen sezonla tam karşılaştır* (Andrew Wiggins, 3/5: "sadece usage mı olay, geri kalan her şey aynı mı? geçen sene ortalamada neydi"): Fade tek bir sayıya (usage36 17.4 → 14.3) dayandı. Geçen sezonki sıra ve dakika / isabet / steal / blok aynı mı söyle; düşüş tek kalemse etkisini ölç, değilse hepsini say. Fade yorumunda geçen sezon anılmıyorsa check_takes UYARI.
  - *Adı geçen her eksiğe dönüş tarihi* (Jared McCain, 3/5: "all hurt evet ama ne zaman dönüşleri"): Radar yorumu OKC'nin dört eksik guard'ını saydı ama dönüş tahmini vermedi; v4'teki "kim + ne zaman" kuralı sadece Rental'a yazılmıştı. Her etikette, yorumda adı geçen her Out oyuncu için ESPN tahmini ya da "no return date yet" (check_takes UYARI).
  - *Yorumdaki tavan kayıtta upside* (Lauri Markkanen, 3/5: "o zaman bu adama upside tagi de koymamız lazım, 25 için"): yorum "Top 25 upside back in play" dedi; kayıtta `upside: Top 25` vardı ama Take Tracker görüşü upside'sız gösteriyor ve canlı sitede rozet henüz yok (sadece dev'de): site notu. Yorum kuralı: tavan yorumdaysa `upside` de yazılır, yazılmadıysa tavan yorumda geçmez (Lock / Radar / Stash; check_takes UYARI). Ayrıca tavan yorumun sonunda "upside" kelimesine sıkıştırılmaz; ne olursa oraya çıkacağıyla söylenir ("Top 25 again if the wrist clears and FG returns to 47%").
- **3 Kas 16:10 UTC (Serhat'ın v4 puanları, Take Tracker; v5 kuralları):**
  - *Kademeyi gerekçelendir, komşu kademeleri ele* (Austin Reaves, 2/5: "niye Top 100, 75 veya 50 değil anlamadım"): yorumda #54 şimdi, düzeltilmiş #77, kademe Top 100, upside Top 50 ve geçen sezon #27 yan yana; okur hangisinin neden seçildiğini göremiyor. Kural: tek beklenti cümlesi + tek "neden komşusu değil" cümlesi ("Top 75, not Top 50: the shooting cools toward his 48% career mark; not Top 100: same role that ranked 27th last season."). Rolü değişmeyen oyuncuda geçen sezon (`seasons`) kademeye girer; düzeltilmiş sıra sınıra yakınsa (#77) aşağı yuvarlama. Kademe geçen sezondan 2+ aşağıdaysa yorum nedenini söyler (check_takes UYARI).
  - *"Top N" sadece kademe* (Kel'el Ware, 2/5: "top 51 gibi küsüratlar saçma"; Bey "Top 88"): "last year's Top 51 level" YANLIŞ → "ranked 51st last season" ya da kademe "Top 50". Yorumda ve oyuncu dosyasında (`story`) da (check_takes HATA / UYARI).
  - *Bağlantı kanıtı ve yön* (Saddiq Bey, 1/5 "wrong": "Missi ile alakası var mı? cümle de yanlış"): v3 dersine rağmen Bey'in Rental'ı Missi'ye bağlandı; `with_without`'ta Missi varken sadece 2 maç ve Murray / Poole bölünmesiyle aynı maçlar, yani ayrılamaz. Bölünmesi ayrı ve 3+ maçlı değilse dönemi o oyuncuya bağlama (check_takes UYARI). Asıl sebep (Murray / Poole, aynı mevki) yarın dönüyorsa Rental de yok (Walter dersi): "Below 150 once Murray and Poole are back Nov 4". Bir de cümle yönü: "shrink back toward Top 88" Top 150'den **yukarı**; "küçülür" diyorsan düşen bir kademe yaz.
  - *Kalıp açılış hâlâ var* (v4'teki 5 pilot yorumun hepsi "X's question is…" ile başladı): artık check_takes HATA.
- **3 Kas 16:45 (Serhat, Obi Toppin kartı: "RENTAL · Top 125 · upside 100 · while Indiana's bigs are out"):**
  - *Rental / Stream tek kademe:* dönem zaten kısa; `upside` sadece Lock / Radar / Stash'te. Rental'de iki sayı yazma.
  - *Dönem ölçülebilir:* "while Indiana's bigs are out" yetmez; kim ve ne zaman: window `until Turner returns ~Nov 20` (çok kişiyse en geç dönen ve tarih: `until ~Nov 20 (2 bigs out)`), yorumda isimler, ESPN / haber tahminleri ve **dönünce ne olur** ("back to 15 minutes, Below 150").
- **3 Kas 16:00 (Serhat'ın v2 puanları, Take Tracker; v3 kuralları):**
  - *Beklentini söyle, güvenli kademeye saklanma* (Reaves, 3/5): "Top 75" deyip bırakma; ana beklenti + yukarı / aşağı senaryo ve hangisini beklediğimiz: "We expect Top 75; Top 50 needs his threes back to 2.8, which we don't expect with LeBron back." Yukarı tavan varsa `upside`.
  - *Radar'da tetik sayıyla* (McCain, 4/5): "shooting must improve" yetmez; normali ne (kariyer / geçen sezon FG%), hangi sayıda alınır: "Add if his FG gets back toward his 44% from last season over the next 5 games while starting."
  - *Sıra cümleleri anlaşılır* (Ware, 3/5): "finished a top-51 season" gibi yarım ifade yok; "ranked 51st last season" de. Kademe beklentidir; şimdiki sıra ayrıca söylenir ("#120 now, expected Top 150, upside Top 50").
  - *Bağlantıyı kanıtla* (Wagner–Demin 2/5, Saddiq Bey–Yves Missi 3/5): bir oyuncunun dakikasını bir eksik oyuncuya bağlamadan önce `with_without`'ta fark olmalı **ve** pozisyonlar örtüşmeli (aynı mevki ya da aynı rotasyon dakikaları). Pozisyonlar farklıysa bağlantıyı kurma ya da nasıl etkilediğini açıkla ("Missi out means Bey plays some small-ball four"); veri desteklemiyorsa "no clear link" de.
  - *Yarın dönen oyuncu Stash değildir* (Toppin, 2/5 "wrong"): ESPN dönüşü 7 günden yakınsa Stash verme; haftalık kilit için dönüş haftasındaki beklentiyle Lock / kademe yaz ("back Nov 4; expect a Top 150 player from next week (Lock)"). Stash sadece en az ~1 hafta dışarıda olan için.
  - *Renk = değer* (Dean Wade 4/5): site rozet rengini kademeye göre soldurur (Below 150 gri); yorum bundan etkilenmez (backlog K76).
- **3 Kas, v2 pilot (Claude'un kendi kontrolü):**
  - *Kademe = düzeltilmiş sıranın kademesi* (Herro: düzeltilmiş #60, yorum "FT dönerse Top 75" diyor ama kademe Top 100 yazıldı). Başlangıç `rank.adjusted`'ın düştüğü kademe; ondan ayrılırsan nedenini yorumda söyle (sakatlık riski, rol değişikliği). check_takes iki kademeden fazla farkı UYARI sayar.
  - *Kalıp açılış yok:* "X's question is…" ile başlama; soruyu cevapla ("Powell's 42% shooting is a slump, not a role change: …").
- **3 Kas (Serhat'ın puanları, Take Tracker):**
  - *Rental + Below 150 olmaz* (Jamal Cain, 1/5 "says nothing"): rolü büyüse bile ilk 150'ye giremeyecek oyuncuya etiket verme (ya da Radar); yorum "dakikası arttı ama şu sebeplerden ilk 150'ye girmez" desin (kategoriler, isabet, kullanım).
  - *Yarın dönen yıldızın yedeği işe yaramaz* (Walter Clayton Jr., 2/5): haftalık kilit var; eksik oyuncu 1–3 gün içinde dönüyorsa (Kyrie ~4 Kas) yorum bunu söylesin: "Irving is due back Nov 4; his minutes drop then, so this is not usable in a locked weekly lineup." Rental etiketi sadece eksik en az ~1 hafta sürüyorsa.
  - *Kademe ileriye bakar, şimdiki sıraya değil* (Norman Powell, Lock · Top 150 dendi): 7 maçta %41.8 FG, kariyeri 4 sezon üst üste ~%48, rol ve kullanım aynı, haber yok → büyük ihtimalle şans; geçen sezon #78. Kısa dönem isabet / steal sapması kariyer ortalamasına döner kabul edilir; kademe o dönüşle verilir (Powell ≈ Top 100) ve yorum bunu açıkça söyler ("shooting should return toward his career 48%").

**K660 (Serhat 24 Kas 08:47, Tobi Lawal STASH):** `ros_range`'in iyi ucu ROS'tan 2+ kademe yukarıdaysa (ör. ROS 150+, aralık [Top 100, 150+]) o ucu taşıyan bir **yukarı senaryo** (koşuluyla) yazılır; yoksa bant daraltılır. Çaylaklar hariç (geniş bant kural, K238). `check_takes` HATA `k660_range_up`, 24 Kas 08:00 UTC'den sonra yazılan görüşlerde. Sebep: STASH etiketi aralığın iyi ucuna bakıyor; gerekçesiz geniş bant 5 dakikalık bir yedeği "sakatken tut" yapıyor.
