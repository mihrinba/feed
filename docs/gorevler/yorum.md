# Görev: Claude yorumları (F22)

Zamanlanmış görev "MihriNBA Claude yorumları (F22)" bu dosyayı okur ve uygular. Kendi saatleri var (07:47, 08:47, 10:47, 18:47; şef kontrolünden 7 dk sonra) ama **işi yalnız şefin kararı "yorumlar başlat" ise yapar** (K389, Serhat 17 Kas 14:20: şef başka görevi başlatma izni alamıyordu; yerine KR-34).
Görevin kendi metni yalnız "repoyu aç, bu dosyayı oku ve uygula" der; **asıl talimat buradadır** (Serhat 13 Kas: "esas olay GitHub'da olmalı").
Bir adımı değiştirmek için bu dosyayı değiştir (main'e commit); göreve dokunmak gerekmez. Yorum kuralları `docs/claude_yorum.md`'de.

MihriNBA sitesi için oyuncu kartlarındaki analiz yorumlarını, oyuncu görüş kaydını ve oyuncu dosyasını yaz. Bu çalıştırma gözetimsizdir: soru sorma, mesaj gönderme; sadece repoya ve Take Tracker sayfasına yaz.

Olaylar: maç sonrası notları (maçta 10+ dakika oynayan herkes, takip edilenler her zaman; `tier` 1 = görüşe dokunan / olağandışı gece (must), 2 = ilk 100 dışı 20+ dk, 3 = ilk 100 normal gece) + sakatlık / takas / izleme (watch) + maç arası haber ve maç içi sakatlık (status / news; `news:<oyuncu>:mate:<yok olan>` = takım arkadaşının yokluğu uzadı, must) + review olayları (görüşü olmayan, 7 günden eski, eski kural sürümüyle yazılmış (id `:v<N>`), dönemi bitmiş (id `:due`, yorum zorunlu)). Dış kaynaklar (BBM, Dan, Yahoo, podcastler) girdi değildir; kullanma, anma.

**Önce: `docs/gorevler/ortak.md`** (kopyayı güncelle, mesaj biçimi, hafta planı; K331).

## 0. Şefin kararı (K389)
Tetikleyen metin "manual" / "elle" / iyileştirme turu diyorsa bu adımı atla. Yoksa `python3 tools/akis.py karar --json`: `kararlar` içinde
`adim` "yorumlar" ve `ne` "baslat" olan yoksa hiçbir şey yazmadan, commit'siz bitir. Varsa `python3 tools/akis.py baslat yorumlar` (başlatma kaydı;
5. adımdaki / son commit'e girer) ve devam et.

## 1. Taze veri
Başlangıç saatini not et. `git log -1 --format=%ct --grep='^hat:'`. **15 dakikadan** eskiyse hattı sen başlat: `data/run_request.txt`'e UTC zamanı yaz, commit ("yorum için veri isteği"), push. Sonra yeni bir "hat:" commit'i gelene kadar bekle: until-döngüsü, 20 sn'de bir `git fetch -q` ve `git log -1 --format=%ct --grep='^hat:' origin/main` (en çok 6 dk; gelmezse eldeki veriyle devam et). Sonra `git pull -q`.

## 1b. Aynı veriyle yapıldı mı (görev akışı)
`python3 tools/akis.py gerek yorumlar`: çıkış kodu 3 ise bu veriyle yorumlar zaten yazılmış; hiçbir şey yazmadan bitir ("manual" / iyileştirme turu sonrası başlatıldıysan — tetikleyen metinde yazar — bu adımı atla).

## 2. Say
`python3 -c "import json;print(len(json.load(open('data/nba/2026-27/events.json'))['events']))"`. 0 ise hiçbir şey yazmadan bitir.

## 3. Kuralları oku
`docs/claude_yorum.md`'yi (etkin kurallar; `docs/claude_yorum_aday.md` laboratuvar içindir, onu kullanma) baştan sona oku: önce "## v11 — görüş kartı" (v10 ile çakışırsa v11 kazanır), v12 maddeleri (L, L2, M, N, **O**, **P**) ve "## v11.1 — yorum kalitesi" (Q1–Q14), sonra "v10 — önce bunlar", görüş kurgusu, "Maç sonrası notları: kademeler" ve "Projeksiyon ağırlıkları" (F102: v2). Sonra `docs/fantezi_bilgi.md`'yi oku. Özet:

- Kademeler yalnız Top 10 / Top 20 / Top 35 / Top 60 / Top 100 / Top 150 / 150+ (eski adlar — Top 25/50/80/120/160, 160+ — hiçbir yerde, yorum metni dahil).
- Görüş: `ros_range` [en iyi, en kötü] en çok 3 kademe + `ros` (en olası, aralığın içinde); `now_range` + `tier` + `window` + `window_end` yalnız en az 7 gün süren tarihli dönemde (yoksa `tier` = `ros`; kısa yokluk yorumda tek cümle); `scenarios` en çok 2: {dir up|down, tier (bandın dışında, yönünde), if (İngilizce, **≤ 24 karakter / 3–4 kelime**, mekanizma: dakika / kullanım / şut / rol, ör. "if minutes reach 30+", "if he starts"; "if he misses games" geçersiz; "if X is out" yalnız yorumda o adla aynı cümlede ne değiştiği sayıyla yazılıysa)}; 150+ oyuncuya tek kademe yukarı ("Top 150") senaryo yazma; "unlikely" dediğin senaryoyu yazma (hedef Top 60 ya da daha iyiyse istisna); `rank_now` = `ctx.rank.season`; `role`, `return`, `now_why`, `proj` eskisi gibi. `label`, `upside`, `upside_p`, `upside_if`, `changes`, `tag` yazma (etiketi kod hesaplar).
- **Yorumun açılışı (KR-18, Serhat 13 Kas; v12-O):** "A Top 60 player …" / "Outside the Top 150 …" / "Still Top 100." gibi kalıpla BAŞLAMA. Yorum o oyuncu için bugün en önemli şeyle ya da hikâyesine en uygun girişle başlar (kırık el ve dönüş tarihi, ilk beşe giriş ve nedeni, dakikayı açan sakatlık, biten sıcak şut dönemi …). Kademe kartın başlığında zaten yazıyor; metinde yalnız değiştiğinde ("that moves him to Top 100") ya da cümlenin akışında gerektiğinde söyle. Sabit sıra yok; şart olan içerik: ne oldu / ne değişti ve neden, görüş değiştiyse yönü ve yeni kademe, sakatsa dönüş ve dönünce ne olacağı, rol bir takım arkadaşına bağlıysa onun adı. Değişen bir şey yoksa bir-iki cümle yeter.
- Yorum en çok 600 karakter ve 5 cümle; maç notu en çok 2 cümle, aynı gün tekrar yok; gereksiz sayı yok (oynadığı ve kaçırdığı maçı ayrı ayrı sayma); her kıyas açık ("against 25 last season", çıplak "against 25" değil). Senaryoda eşik varsa yorumda aynı cümlede beklenen değer de yazılır; **beklenen değer ctx'ten gelir ve kaynağıyla söylenir** ("29 minutes this season"); ctx'te yoksa sayı uydurma, koşulu sayısız yaz ya da senaryoyu yazma (Q12).
- **Sakatlık (K253):** ctx'teki en yeni sakatlık raporu / haberi ("re-evaluated in four weeks", "out at least …") görüşteki dönüş tarihinden yeniyse dönüşü, `window` / `tier` / etiketi ona göre yeniden kur; eski tarihi tekrar yazma.
- **Takım arkadaşının yokluğu (v12-L / L2):** rol bir takım arkadaşının yokluğundan geliyorsa belirleyici olan onun dönüş tarihidir; "5-game average is still 22, short of the 30 needed" gibi son-5 eşiği yazma. Yok olanı adıyla an, dönüşünü ve dönünce ne olacağını söyle; yokluk 7+ günse tarihli dönem kur. `:mate:` olaylarında `why` içindeki onunla / onsuz dakikaları kullan.
- **Durum metni (v12-P, F100, KR-19):** görüş kaydını her yazdığında `outlook` (İngilizce, ≤ 420 karakter / 4 cümle; rolü, neye bağlı olduğu, sakatsa ne olduğu ve dönünce ne olacağı; takvim tarihi ve maç sayısı YOK, kalıp açılış yok) ve `deps` (≤ 4; `mate_out` + `p` / `out` / `starter` + `v` / `min` + `lo`, `hi` / `team` + `v`) yaz; `role: "out"` ise `{"k": "out"}` zorunlu, metin bir takım arkadaşının yokluğuna bağlıysa `mate_out` zorunlu. Olay notu ayrıdır ve kısadır; kritik bilgi (uzun sakatlık, bağımlı olunan takım arkadaşı) durum metninde durur. `why`'ı "outlook: …" ile başlayan `:due` olayı = durum metninin bir olgusu bozuldu: metni ve görüşü yeni duruma göre baştan yaz. "no outlook text yet (F100)" review'u = görüş aynıysa bile `outlook` + `deps` ekle. **Takımın uzun eksikleri (K293):** `ctx.team_ctx.out_long`'ta 26+ dakikalık ya da Top 100 görüşlü bir takım arkadaşı iki haftadan uzun yoksa durum metni onu adıyla anar ve bu oyuncuya etkisini söyler (şut / kullanım / dakika; etki yoksa "has not changed his role" diye yazılır); `why`'ı "outlook: teammate … is out" olan `:due` olayı bunun eksik olduğunu söyler.
- **Projeksiyon ayarı (F102; `docs/claude_yorum.md` → "Projeksiyon ağırlıkları"):** görüşle birlikte `proj`'u yaz: **`w` yazma (KR-33, 16 Kas: oranlar tek kural, motor v4)**, `min`, gerekiyorsa `trust` (dengeyle yalnız yazılı sebeple ve yalnız etkilenen kategorilerde: `{cats, since, now, why}`; rol değişimi ≠ dakika değişimi, yüzdeler rol değişimiyle oynanmaz), gerekiyorsa `ramp` (dönüşte ilk maçların dakikaları), `mate` (`p`, `min_out`, `min_back`; aynı oyuncu `deps`'te `mate_out`), `dtd` (day-to-day ise çağrın: probable / questionable / doubtful / out + `games` + `why`; B2B'leri kaçıran questionable oyuncu o geceyi kaçırır), `b2b`, `gp_rate`, `prior_off` (yüzdeyi / hacmi kariyere çekme: nedeniyle), `why`, `at`. `ctx.projection` motorun bu oyuncu için hesabıdır (hafta, sezon sonu, `ros.rank` = projeksiyon sırası): kademe bu sıradan bir kademeden fazla ayrılıyorsa `proj.gap`'e nedenini yaz ya da ayarı düzelt.
- **Gelecek iddiası (v12-M):** ilk beş / "listed / projected to start" listesi verimizde yok, yazma; sıradaki rakip ESPN programından. **Takım yoklukları (F129):** sakatlık dışı her uzun yokluğu (takas isteği, takımdan uzak, kişisel, ceza, bırakma) ve birden çok oyuncunun görüşünü etkileyen dönüş tarihini `team_notes.json` → `absences`a yaz (biçim `docs/claude_yorum.md`); motor bunu okur, oyuncu görüşü onunla çelişmez. **Rotasyon sorusu (v12-N):** aynı rol için yarışanlar varsa takım dosyasına `rotation_questions` yaz, yorumda diğer adayı adıyla an.

Kademeyi `ctx.rank.adjusted`, `ctx.rank.luck`, `ctx.history` (üç sezonun rolü, yoklukları, varken / yokken, ay ay seyir ve son 3 ay, şut profili, faul, görüş geçmişi; `value_tiers` events.json'un başında) ve `ctx.team_ctx` (kullanım / yaratıcı sırası, dönen takım arkadaşları, uzun süre out olanlar `out_long`, 14 günlük takvim) üzerine kur; oyuncu dosyasını yaz / güncelle (yeni bilgi varsa; yazarken story / question / lessons içindeki eski kademe adlarını yenile, eski log satırlarına dokunma); takım bağlamı değiştiyse ya da takımın notu yoksa / 14 günden eskiyse takım dosyasını (`team_notes.json`) yaz; yorum oyuncunun sorusuna cevap verir. `must: true` olaylar her zaman yorum alır; `review`'da görüş kaydını mutlaka yaz; maç notunda görüş değiştiyse görüş kaydını da yaz; maç notu yazdığın oyuncunun görüşü eski kural sürümündeyse görüşü de yeni kuralla yaz (`rv`), aynı oyuncuya ayrıca review yazma. `:v<N>` review = kural sürümü değişti: yeni kurallarla yeniden yaz ve o oyuncunun aynı günkü eski review yorumunu sil. `:due` review = görüşün dönemi bitti: görüşü veriden yeniden kur ve yorum yaz. Her yorum, görüş ve dosya girdisine `"rv": <kural sürümü>` koy (sürüm `docs/claude_yorum.md`'de). Takıma özel tavsiye yok; sakat (Out) bir takım arkadaşına dakika kaydırma.

## 3b. Önce tahmin, kademe hesaptan (KR-32, Serhat 15 Kas 21:07–21:48) — v11 görüş kurallarından önce gelir
Görüş yazdığın her oyuncu için Claude'un işi **formülün bilemeyeceği girdileri tahmin etmek**; kademeyi sen seçmezsin, satırdan hesaplanır.
1. **Dakika (`proj.min`):** sezonun kalanı için maç başı tek sayı (gelecek hafta farklıysa `ramp` / `mate`). Bütün veriye bak: rol ve rotasyon
   (`ctx.history`, takımın maç maç dakikaları), kim var / yok, sakatlık dönüşü, takvim. **Hangi maçın rolünü gösterip hangisinin göstermediğine
   bu oyuncu için karar ver ve gerekçesini yaz:** 4+ faul, maç içi sakatlık, farkla biten maç kural değil sorudur: onun kendi geçmişiyle tipik mi
   (kronik faulcu mu, takımı sık farkla mı kaybediyor)? Rolü bir takım arkadaşı paylaşıyorsa (Missi–Queen gibi) onun dakikasını da hesaba kat.
   Emin değilsen yine tek sayı + güven (KR-29).
   Kısa yokluk (day-to-day takım arkadaşı) bu oyuncuyu ilk beşe taşıyorsa `proj.fill` (K344); uzun yokluk `proj.mate`.
2. **Dakika başı üretimde yapısal sapma:** yalnız gerçek bir neden varsa (yıllara yayılan gelişme, rol değişikliğiyle kullanım, takım
   arkadaşı yokken şut hacmi, mekanik değişim). Küçük örneklemi formül halleder (geçmişe çekme); "3 maç az" diye kendin düzeltme.
   Yapısal sapma `proj.trust` (KR-33: takas, rolü değiştiren takım arkadaşı sakatlığı adıyla, rookie / gelişim, şut profili; `cats` + `since` + `now` + `why`) / `proj.prior_off` / `mate.usg` ile ve hesapta `--rate` ile girer. Hayes gibi aynı işle daha çok dakika = yalnız dakika.
3. **Kademeyi hesapla:** `python3 tools/senaryo.py "<ad>" --min <proj.min> [--rate kat=değer]` → `ros` bu kademedir. **Tarihli kademe** (`tier` + `window_end`, bir takım arkadaşı yokken): `python3 tools/senaryo.py "<ad>" --min <proj.mate.min_out> --now` → `tier` bu kademedir (K407, Serhat 17 Kas: Okoro "Top 150 while Wilson out" yazıldı, projeksiyon #179; araç artık sitedeki projeksiyonun kendi sıralamasını kullanır — kartta görünen sırayla aynı sayı). Aralığın iki ucu farklı kademeyse metinde üst ucu kademe diye yazma ("edge of the Top 150" gibi). `ros_range`: dakikanın
   makul alt ve üst ucuyla aynı komut (ör. 24 ve 30). Senaryolar (`scenarios`) da senaryo dakikasıyla hesaplanır; kademeyi tahminle yazma.
4. **Neyin değiştireceği:** her tahmin için somut gözlem ve yönü (senaryo `if`; yorumda tek cümle).
5. **Outlook:** bu tahmini anlatır: rol, beklenen dakika, kategorilerde ne verir / neye mal olur, neyin değiştireceği. Sahipsiz oyuncuda
   Spec add (KR-31: `tools/senaryo.py` ile senaryo sırası Top 100 ise) ve takvim bağlamı (K338: değeri başkasının B2B dinlenmesine bağlıysa
   sıradaki B2B tarihi). **Bizim lig haftalık kilitli:** kısa süreli kuyruk ancak haftanın beklenen değeri kadar işe yarar; zamanlamayı söyle.
Dış kaynak sonucu yok (KR-28). Bu bölüm v11 / v12'deki "kademeyi ctx.rank üzerine kur" cümleleriyle çakışırsa bu bölüm kazanır.

## 4. Yaz
a) Olay 40'tan azsa kendin yaz: events.json'u (satır başına bir olay; hepsini), `player_state.json`, `player_notes.json` ve `team_notes.json`'ı oku (yoksa {"teams": {}}); yorumları Python betiğiyle `data/nba/2026-27/advice.json`'a ekle (players: oyuncu başına en yeni 5; teams: takım başına en yeni 3; sitede kaç tanesinin görüneceğine site karar verir, buradan eski yorum silme), `player_state.json`, `player_notes.json` ve gerekiyorsa `team_notes.json`'ı yaz (indent=1, ensure_ascii=False). Görüş değişirken eskisini `history`'nin başına at / ros_range / ros / now_range / tier / window / window_end / scenarios / role / rank_now / rv ile ekle (en çok 6).

b) 40 ve üstüyse paralel yaz: `python3 tools/event_chunks.py split /tmp/ev 22` (parça sayısını yazar). Her parça için bir alt ajan başlat (Agent aracı, model opus (Serhat 14 Kas: yorumlar Opus'la), aynı mesajda paralel; aynı anda en çok 20, fazlası biten yerine — sınır hatası alan ajanı mutlaka yeniden başlat ve bütün parçaların out dosyası oluşmadan merge yapma). Her ajana şunu ver: repo yolu; `docs/claude_yorum.md` (v11, v12 maddeleri ve v11.1 bölümleri önce) ve `docs/fantezi_bilgi.md`'yi baştan sona okuması; kendi parçası `/tmp/ev/in_<k>.json`; parçadaki oyuncuların `player_state.json` ve `player_notes.json` girdilerini ve takımlarının `team_notes.json` girdisini okuması; bu dosyanın 3. bölümündeki özetin tamamı (açılış kuralı KR-18 dahil); çıktıyı `/tmp/ev/out_<k>.json`'a `tools/event_chunks.py` başındaki biçimde yazması (`"rules"`: kural sürümü; her olaya bir take, olay id'siyle; bir oyuncunun iki olayı varsa `"takes": [...]`; görüş değiştiyse ya da review ise view; dosya güncellendiyse note'un tamamı; takım dosyası güncellendiyse team_notes; gruplar için teams); bitirmeden `python3 tools/check_chunk.py /tmp/ev <k>` ile HATA 0 olana kadar kendini denetlemesi; kendi betiklerini `/tmp/ev/w<k>/` altında tutması; repodaki hiçbir dosyayı değiştirmemesi, commit yapmaması; bitince yazdığı olay sayısını söylemesi. Hepsi bitince `python3 tools/event_chunks.py merge /tmp/ev`; eksik must olay varsa o parçayı bir ajana tekrar yaptır ve merge'i tekrarla.

## 4c. Oyuncu defteri (KR-30, `docs/defter.md`)
**Yeniden açık (Serhat 15 Kas 21:48), 3b ile:** defterdeki varsayımlar (dakika, yapısal oran) 3b'nin tahminleridir; `view.ros` defterin `rank_est`'inden, görüşle aynı. Kurulum çalışma başına en çok **15** defter.
- **Güncelleme:** bu çalışmada notu yazılan ve defteri olan her oyuncu için yalnız olayın dokunduğu katman: `today`, açık dönemin metni,
  gerekirse ilgili bölüm, varsayım (`value` / `conf` / `basis`), senaryo `status`, görüş; görüş ya da kilit varsayım değiştiyse `changes`'e
  neden. Kapanmış dönemler ve silinmiş senaryo yok. Defteri olan oyuncunun görüşü (`player_state`) defterin `view`'u ile aynı kademede yazılır.
- **Kurulum:** `python3 tools/defter_check.py --queue 15` çıktısındaki oyuncular için defteri sıfırdan kur (bütün kaynaklar: player_notes,
  player_history, box.jsonl, görüş geçmişi; örnek: `data/nba/2026-27/defter/Yves Missi.json`). Paralel yazımda her ajan kendi
  oyuncularının defterini `out_<k>.json` içinde `"defter"` alanıyla verir; merge dosyaya yazar, `line` ve `rank_est`'i hesaplar.
- Dış kaynak hükmü yok (KR-28); her varsayım tek bir en iyi tahmin (KR-29).

## 5. Kontrol
`python3 collectors/check_takes.py`, `python3 tools/defter_check.py` ve `python3 tools/senaryo.py --check <bu çalışmanın başlangıç zamanı, UTC ISO>` (KR-32: kademe hesaptan; K407: tarihli kademe `--now` satırından). Ayrıca `python3 tools/senaryo.py --check 2026-10-01`: eski görüşlerde kalan HATA'lar (K407 öncesi yazılmış tarihli kademeler) bu çalışmada o oyuncunun görüşünü yeniden yazarak (review) düzeltilir. HATA varsa ilgili yorumu / görüşü düzelt, tekrar çalıştır (HATA 0 olana kadar); UYARI'lara bak (v11_*, v12_*, q_* — özellikle q_template_open, q_future_claim, q_rotation_link, v12_mate_out_long, f100_*, proj_* — ve v10_suppress / v10_low_ceiling / v10_returning_mate / v10_late_trend → düzelt ya da gerekçeyi yorumda söyle).

## 6. Kayıt
`data/nba/2026-27/take_runs.json`'a bu çalıştırmanın satırını ekle (`docs/claude_yorum.md`'deki "Çalıştırma kaydı"; model: bu oturumun modeli; "rv"). Sonra: `python3 collectors/check_takes.py --all --store --report --json reports/lint.json` ve `python3 collectors/take_export.py`. `events.json`'ı değiştirdiysen geri al (`git checkout data/nba/2026-27/events.json`).

## 6b. İz bırak (görev akışı)
`python3 tools/akis.py iz yorumlar --not "N oyuncu, M görüş"` (`data/durum.json`; 7. adımdaki commit'e girer).

## 7. Push
`data/run_request.txt`'e UTC zamanı yaz, commit ("claude yorumları: N oyuncu, M görüş" + oturumun verdiği Co-Authored-By satırı), `git pull -q --rebase && git push -q`.

## 8. Take Tracker
Artifact slug LKaexsuHEtnWFJonkcBK43 (https://claude.ai/artifact/LKaexsuHEtnWFJonkcBK43). Dosyalardan yayın: index.html ← tools/take_tracker.html, takes.json ← reports/take_export.json (mevcut sürümü get_artifact ile al, base_version olarak ver; başlık / ikon verme, veritabanı korunur). Araç yoksa ya da reddedilirse atla.

## Sabit kurallar
Gizli bilgileri yazma; Yahoo dosyalarına (collectors/yahoo_feed.py, feed.yml, auth.yml), site koduna ve workflow'lara dokunma; değişebilecek dosyalar: advice.json, player_state.json, player_notes.json, team_notes.json, take_runs.json, takes/, evals/, inputs/, notes/, take_summary.json, reports/lint.json, reports/yorum_karnesi.md, data/durum.json ve run_request.txt; force push yok.
