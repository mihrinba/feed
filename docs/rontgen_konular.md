# Hafta röntgeni: konu havuzu ve yayın kaydı

Serhat 14 Kas: "Önemli olan ilginç olanı bulmak; her hafta her şeyi her takım için detaylı göstermek bayar." (KR-21)
Her pazartesi ~11:00 zamanlanmış görev (`docs/gorevler/rontgen_oneri.md`) bu dosyadan o haftanın önerilerini çıkarır.
Skill `mihrinba-hafta-rontgeni` resimleri üretir. Haftalık geçmiş (nasıl işlendi) ve Serhat'ın tavsiyeleri: `docs/rontgen_gecmis.md`. Yeni konu fikri (Serhat'tan, lig üyelerinden, Claude'dan) buraya eklenir.

## Seçim ilkeleri
- **Sabit çekirdek (KR-30, KR-7'nin yerine):** her hafta kapak + kulis, hafta odaklı. Güç sıralaması ~4 haftada bir (son: H3; sıradaki ~H7). Gerisi dönüşümlü.
- Kapak: alt satır manşetin detayı; sonuçlarda takım başına maç / kaçan; yedek kulübesi bütün kategorilere bakılır, en ilginci (maçı çevirecek yedek); rekor yalnız kırıldıysa "KISA KISA"da tek cümle (eski rekor kimde, kaç).
- Kulis: en iyi streamer'lar (önceki hafta alınıp bu hafta katkı veren; # = haftalık sıra), revir haftanın en çok kaçıranı + kısa sezon ilk 3, ardından haftanın bir hikâyesi (H4: maç sayısı farkı). Sonuçlarda "27 oynadı · 10 kaçırdı".
- Bir konu ancak **o hafta hikâyesi varsa** önerilir: uç değer, rekor, sürpriz, sıra değişimi, iki takım arasında çarpıcı fark. Sayı sıradansa konu o hafta geçilir.
- **14 takımın tam dökümü yok:** ilk 3 / son 3, tek kazanan, tek mağdur. Tam tablo yalnız ayda bir (kategori tablosu gibi).
- Aynı konu en erken "sıklık" sütunundaki aradan sonra tekrar; aradan önce yalnız büyük haber varsa.
- Her sayı repodaki veriden; uydurma yok. Lige tarafsız.

## Havuz
Durum: **hazır** = çizici var · **kısmi** = veri var, çizici / hesap eksik · **fikir** = hesap da yok.

| # | Konu | Ne gösterir | İlginçlik ölçütü | Sıklık | Durum (veri / çizici) | Kaynak | Yayın |
|---|---|---|---|---|---|---|---|
| T1 | Sonuçlar + ödüller (haftanın takımı, en haram, en mağdur) | Kapak | her hafta | her hafta | hazır (`render_v2.py kapak`) | baştan | H1, H2, H3, H4 |
| T2 | Güç sıralaması | Herkesle oynasa; lig sırasıyla farkı; neden | her hafta | her hafta | hazır (`render_v2.py guc`) | 9 Kas | H3, H4 |
| T3 | Waiver'ın altınları + FAAB | En iyi waiver alımları, en pahalı FAAB | yeni isim listeye girdiyse | her hafta (kulis) | hazır (`render_v2.py kulis`) | 9 Kas | H3, H4 |
| T4 | Revir (haftalık kaçan maç, takım bazında) | Bu haftanın en çok kaçıranı + sezon | bir takım planın %15+'ini kaçırdıysa öne çıkar | her hafta (kulis) | hazır (kulis; detay `render_missed.py`) | lig üyesi (2 Kas) | H2, H3, H4 |
| T5 | Yedek kulübesi | Yedekte bırakılan sayı | sonucu değiştirecek kadar büyükse | her hafta (kapak ödülü) | hazır | 9 Kas | H3 |
| T6 | Tek hafta rekorları | 8 kategori, YENİ etiketi | rekor kırıldıysa | her hafta (kapak) | hazır | 9 Kas | H3 |
| T7 | Kategori liderleri (haftalık en iyi / en kötü) | Eski röntgen tablosu | — | kalktı (kapakta yok, KR-7) | hazır (`render.py`) | baştan | H1, H2 |
| T8 | Oyuncular broşürü | Haftanın oyuncu liderleri | yıldız olmayan biri zirvedeyse | 2–3 haftada bir | hazır (`render_players.py`) | baştan | H1, H2 |
| T9 | Draft karnesi (oyuncu bazında, maç başı) | 3 fiyat grubunda en kârlı 3 | sıra değiştiyse | ayda bir | hazır (`render_draft.py`) | Serhat (2 Kas) | H2 |
| T10 | Fiyat vs performans | Dağılım + 5 kâr / 5 zarar | — | ayda bir (T9 ile) | hazır (`render_price_chart.py`) | Serhat (2 Kas) | H2 |
| T11 | Kategori tablosu 14 × 9 | Hafta + sezon, toplam / maç başı | — | ayda bir | hazır (`render_category_table.py`) | lig üyesi (2 Kas) | H2 |
| T12 | **Maç sayısı ligi** | Sezon toplamında en çok / en az maç oynayan takımlar (ilk 3 / son 3), fark kaç maç, kaç kategoriye mal oldu | uçlar arası fark 10+ maç | ayda bir (ilk: H4) | kısmi (`box_weeks.week_stats` gp toplamı; çizici yok) | Serhat (14 Kas) | | H6 (kulis; hesap scratch) |
| T13 | **En iyi draft yapan takımlar** | Takım bazında: draft edilen oyuncuların şu ana kadar ürettiği **toplam** değer (maç başı z × oynanan maç, ya da $ karşılığı) → ilk 3 takım (+ istenirse son). Oynayan kazanır; sakat da draft sonucudur. Sonradan bırakılan / takaslanan da draft eden takıma yazılır | ilk 3 net ayrışıyorsa | ayda bir (ilk: H4) | hazır (`render_v2.py draft`; hesap H4'te scratch: (maç başı z − 150. oyuncu, TO 0,5) × maç, toplam draft $'ına oranla $'a çevrilir. Serhat 16 Kas: oyuncu yalnız draft eden takımdayken oynadığı maçlarla sayılır (bırakılan / takaslanan sonrası yok); en iyi 2 draft + herkesin en pahalı 3 alımı "şu an kaçlık"; 5 maçtan az oynayıp sakatlanana değer yazılmaz, "sakat, ~dönüş") | Serhat (14 Kas) | H4 |
| T14 | **Sakatlık mağdurları** | Sakatlıktan en çok vurulan takımlar: kaybedilen değer = kaçan maç × oyuncunun maç başı değeri (sayı değil ağırlık: Kawhi'nin 4 maçı ≠ 12. adamın 4 maçı), + IL'de yatan draft $'ı | bir takım bariz öndeyse | 3–4 haftada bir (ilk: H4) | hazır, kulis içinde (`render_v2.py` `kulis.magdur`); hesap H4'te scratch betiğiyle: starter kaçan maç (koç kararı hariç) × (maç başı z − 150. oyuncunun z'si, TO 0,5), ortalama ilk-10 maç değerine bölünür | Serhat (14 Kas) | H4 (kulis) |
| T15 | FAAB cüzdanı | Kim ne kadar harcadı, ne kaldı, harcanan dolar başına üretilen değer; en savurgan / en cimri | bütçesi biten ya da hiç harcamayan varsa | ayda bir | fikir (`transactions.json` faab + z) | Claude | — |
| T16 | Kıl payı | Haftayı tek blok / top çalma / üçlükle kazanan-kaybeden kategori ("1 blok daha olsa 5–4 olurdu") | bir eşleşmenin sonucu 1–2 birimle döndüyse | her hafta bakılır, varsa kapağa tek satır | fikir (hafta toplamlarından kolay) | Claude | — |
| T17 | Lineup hatası | Yedektekini oynatsa sonuç değişir miydi (kategori / eşleşme bazında) | sonuç gerçekten değişiyorsa | varsa (kapakta yedek kulübesi ödülü) | kısmi (H4'te scratch: her yedek × her ilk-10 tek değişim, 9 kategori yeniden; pozisyon kontrolü yok) | fikir havuzu | H4 (kapak) |
| T18 | Fikstür şansı | Aynı skorlarla başka fikstürde puan; rakibinin sezonun en iyi haftasına denk gelen | sezon haramı ±4 puanı geçen varsa | ayda bir | kısmi (haram sezon toplamı var) | Claude | — |
| T19 | Bıraktın, parladı | Bırakılan oyuncunun sonrasında yaptıkları (başka takımda ya da boşta) | bırakılan biri ilk 60'a girdiyse | varsa | fikir (transactions + box) | Claude | — |
| T20 | Draft pişmanlığı | En pahalı hayal kırıklıkları (sağlam olup üretmeyen; sakatlar ayrı) | T9'un tersi; T9 ile dönüşümlü | ayda bir | kısmi (`draft_value` zarar listesi) | Claude | — |
| T21 | Yükselen / düşen | Son 2 hafta vs önceki haftalar: güç oranı en çok değişen 2 takım ve nedeni | fark 15+ puan (yüzde) ise | 2–3 haftada bir | fikir (haram haftalık) | Claude | H4 (güç satırlarında "geçen hafta N.") |
| T22 | Kategori kimliği (punt profili) | Her takım neyi bırakmış, neyin kralı; "ligde 4 takım asisti bırakmış" | — | sezonda 2–3 kez | fikir | fikir havuzu | — |
| T23 | Takas karnesi | Takastan sonra iki taraf ne kazandı | takas olduysa, 2+ hafta sonra | varsa | hazır (`render_sezon.py takas`, hesap `sezon_calc.py`) | Claude | 6H özel (30 Kas) |
| T24 | Hareket karnesi | En çok / hiç hareket yapmayan takım, hareket başına kazanç | — | ayda bir | fikir | fikir havuzu | — |
| T25 | Tahmin ligi | WhatsApp anketi; ertesi hafta doğru bilenler | — | Serhat isterse | fikir | fikir havuzu | — |
| T26 | Playoff yarışı (hazır: `render_sezon.py playoff`, 20.000 simülasyon; 6H özel 30 Kas) | Kalan fikstür simülasyonu, ilk 6 / 8 ihtimali | sezon ortasından sonra | Ocak'tan itibaren ayda bir | fikir | 24 Eki teklifi | — |
| T27 | Seriler | 3+ hafta üst üste kazanan / kaybeden, haram / mağdur serisi | seri 3+ ise | varsa (kapağa satır) | hazır (`facts.py seriler`) | baştan | — |
| T29 | Maç sayısı farkı | Eşleşmelerde maç sayısı farkı ve sonuç: "7 eşleşmenin 6'sını çok oynatan kazandı", en büyük 3 fark | çok oynatanın kazanma oranı sıradışıysa ya da bir fark 8+ ise | varsa (kulis) | hazır (kulis `magdur` bloğu genel liste olarak) | Claude (16 Kas) | H4 (kulis) |
| T28 | Tek kategori farkı karnesi | Sezonda tek kategori farkla (5–4) biten eşleşmelerde takım G–M; rekoru kıl paylarına dayanan / hep kıl payı kaybeden. H4 sonu: 28 eşleşmenin 11'i tek kategoriyle bitti; GTD 3–0 (3 galibiyetinin üçü de 5–4), Nevermind 0–2 | bir takım 3+ yakın maçta hep kazandıysa / kaybettiyse | ayda bir | fikir (hafta toplamlarından kolay; çizici yok) | Claude (16 Kas) | — |
| T30 | Maçın adamı / derinlik | Kazanan takımdan tek bir starter çıkarılınca (maçları ve sayıları düşülür) eşleşme döner miydi: galibiyeti tek başına taşıyan oyuncu ve hiçbir oyuncuya bağlı olmayan galibiyet. H5: SRTKLR Cedric Coward'sız (4 maç, 80 sayı) 6–3 yerine 2–7 kaybederdi; Roosters'ın 10 starter'ından hangisi çıkarılsa 6–3 yine Roosters'ın | bir oyuncunun çıkması sonucu 3+ kategori salladıysa ya da bir galibiyet hiçbir oyuncuya bağlı değilse | varsa (kapağa / kulise tek satır) | fikir (H5'te scratch: kazananın her starter'ı tek tek çıkarılır, 9 kategori yeniden; boş kalan yere yedek konmaz) | Claude (23 Kas) | — |
| T31 | Maç başına eşitlenseydi (hacim mi verim mi) | Aynı kadrolarla toplam yerine maç başı sayılarla 9 kategori yeniden: hangi eşleşmeyi maç sayısı belirledi, hangisini oyuncuların kalitesi. H6: 7 eşleşmenin hiçbiri dönmedi (THNC 36 – Y. Bloods 27 maç dahil; Underwood–Monk 2–7 → 3–6) | maç başına çevrilince 1+ eşleşmenin galibi değişiyorsa | varsa (kulis, T29 yerine) | fikir (H6'da scratch: kazanan / kaybeden toplamları o takımın ilk-10 maç sayısına bölünür, FG% / FT% aynen; çizici yok) | Claude (30 Kas) | — |
| T32 | Menajer karnesi | 14 takıma harf notu (herkesle oranı) + draft / waiver sırası + takas sonucu, tek sert cümle | sezon ortası, ayda bir değil | 6 haftada bir | hazır (`render_sezon.py karne`) | Serhat (30 Kas) | 6H özel |
| T33 | Devre arası (iki haftalık eşleşmenin ilk yarısı) | NBA Cup'ta (W7, 30 Kas–13 Ara) 7. gün sonunda eşleşmeler kaç kategoride kim önde, hangisi dönebilir (maç sayısı, kaçan maç); yalnız ESPN hesabı, Yahoo yarı skoru yok → "geçici" yazılır. H7 (7 Ara): ESPN ilk yarı 7 eşleşmenin 1'i berabere (Nevermind–Young Bloods 4–4), en geniş fark 3 kategori; The Monk 28 / 28 maç oynayıp 3–6 geride | bir eşleşme ilk yarıda 1 kategoriyle öndeyse / berabereyse ya da en çok maç oynayan geride kalıyorsa | iki haftalık eşleşmede 1 kez (ilk yarı bitince; bu hafta uygun) | fikir (`box_weeks.week_stats` yarı aralığıyla; çizici yok) | Claude (7 Ara) | — |
| T34 | (altyapı) İki yarılı hafta | `box_weeks.week_stats / week_missed` ve `facts_v2` bench / revir `seg_ranges`'i (iki yarının kadrosu) kullanmıyor; H7'de elle hesaplandı | iki haftalık eşleşme | bir sonraki iki haftalık eşleşmeden önce | fikir | Claude (14 Ara) | — |
| T35 | Rekor ama zor galibiyet | Tek hafta rekorunu kıran takımın o eşleşmede kalan kategorileri nasıl gitti; iki rekor kırıp 5–4 alan ya da rekor kırıp kaybeden. W7: GTD 3PT 104 (eski 83) ve AST 208 (eski 178) rekoru kırdı, eşleşme yine yalnız 5–4 (FT%, REB, STL, BLK skynet'te; BLK 21–31) | rekor sahibi eşleşmesini 5–4 ya da daha kötü bitirdiyse | varsa (kapak, KISA KISA'ya tek cümle) | fikir (`facts.py` rekorlar + hafta toplamları; çizici yok) | Claude (14 Ara) | — |
| T36 | Kıl payı | Haftanın en dar kategori farkları (bir şut, bir sayı) ve sezonda 5–4 biten maçların karnesi (T28'i içerir). H7: Nevermind – Y. Bloods FG% ,4547 – ,4545, PTS 712 – 713; sezonda 49 maçın 16'sı 5–4, GTD 4–0, skynet 0–3 | bir kategori %0,5'ten az farkla bittiyse | varsa | hazır (`render_ek.py kil`, hesap H7 scratch) | Claude (14 Ara) | H7 (seçim için) |
## Yayın kaydı
Üretilen resimler (gruba atılanı Serhat söylerse "atıldı" diye işaretle; bilinmiyorsa "üretildi").

| Hafta | Tarih | Konular | Not |
|---|---|---|---|
| H1 | 26–27 Eki | T1, T7, T8 | 2 resim (röntgen, oyuncular); üretildi |
| H2 | 2 Kas | T1, T7, T8, T9, T10, T4 (kaçan maçlar), T11 | 7 resim; üretildi |
| H3 | 9 Kas | T1, T5, T6 (kapak), T2, T3, T4 (kulis) | 3 resim (v2); güç sıralamasının ilk yayını |
| H4 | 16 Kas | T1, T17 (yedek: Thybulle maçı çevirirdi), T6 (kısa haber), T27 (kapak); en iyi streamer'lar (önceki hafta alınıp bu hafta katkı), T4, maç sayısı farkı (kulis); T13 (draft karnesi) | 3 resim (kapak, kulis, draft); üretildi. Güç sıralaması bu hafta yok (KR-30). Not: `haram.season` power_rank son 3 haftaya bakıyor, sezon oranı değil; H4'te ayrıştı, karar bekliyor |
| H6 | 30 Kas | T1, T27 (kapak: Roosters 6–0, Adi 0–6), T6 (FG% rekoru), lig üçe bölündü (kapak, puan boşlukları 4,5 / 4,5), T3 (streamer), T4, T12 (maç sayısı ligi, kulis) | 2 resim (kapak, kulis); üretildi. Güç sıralaması H7. Serhat ek konu seçmedi; T28 / T30 / T31 beklemede |
| 6H özel | 30 Kas | Sezon ara raporu (Serhat: "6 haftalık takım, menajer değerlendirmeleri, takaslar, playoff umutları, ligdeki bölünme"; ton sert): kopuş (puan tablosu üç kat, 4,5 / 4,5 puan boşluk), T26 playoff yarışı, menajer karnesi (yeni: not + draft / waiver / takas sırası, T13 + T24 ile), T23 takas karnesi | 4 resim (`render_sezon.py kopus / playoff / karne / takas`); üretildi |
| H7 | 14 Ara | T1, T27 (kapak: Roosters 7–0, Adi 0–7, SRTKLR 5 seri), T6 (6 yeni rekor, iki haftalık eşleşme notuyla), T5 (güç sıralaması, ok yok: önceki yayın H3), T2, T3, T4 (revir iki yarının kadrosuyla) | 3 resim (kapak, güç, kulis); üretildi. W7 toplamları ESPN box + yarı kadroları, Yahoo 7 sonuçla birebir. Not: `facts_v2` bench / revir hafta sayıları segment (yarı) kadrolarını bilmiyor, elle düzeltildi → T34. Serhat: "tek hafta rekorları lüzumsuz, çok maç yaptık" → kapaktan çıktı, yerine KISA KISA. Seçim için ek sayfalar üretildi (`render_ek.py`): T36 kıl payı, T33 devre arası, T30 maçın adamı, T26 playoff yarışı |
