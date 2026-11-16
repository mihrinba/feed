# Hafta röntgeni: geçmiş ve Serhat'ın tavsiyeleri

Hangi hafta hangi konuları nasıl işlediğimiz ve Serhat'ın röntgen için verdiği tavsiyeler, tarih sırasıyla.
Konu numaraları (T…) ve sıklıklar `docs/rontgen_konular.md`'de; kararlar `docs/kararlar.md`'de (KR-7, KR-21, KR-30).
Her röntgenden sonra bu dosyaya hafta bölümü ve o haftanın geri bildirimleri eklenir (skill `mihrinba-hafta-rontgeni`, Adım 3.5).

## Haftalar

### H1 · 20–25 Eki (26–27 Eki'de üretildi)
- **Resimler (2):** röntgen (T1 sonuçlar + ödüller, T7 kategori liderleri tablosu), oyuncular broşürü (T8).
- **Nasıl:** `facts.py` + `render.py`, `render_players.py`. Takım toplamları ESPN box score'dan; Yahoo ile birebir tuttu.
- Ayrıntılı geri bildirim kaydı yok.

### H2 · 26 Eki – 1 Kas (2 Kas)
- **Resimler (7):** T1 + T7, T8 oyuncular, T9 draft karnesi (oyuncu bazında, 3 fiyat grubu), T10 fiyat vs performans grafiği,
  T4 kaçan maçlar, T11 kategori tablosu 14 × 9.
- **Nasıl:** `draft_value.py` (maç başı z → sıra → o sıraya draft'ta ödenen fiyat = "değeri"), `render_draft.py`,
  `render_price_chart.py`, `render_missed.py`, `render_category_table.py`.
- **Tavsiyeler (2 Kas):** draft karnesi ve fiyat vs performans Serhat'tan; kaçan maçlar ve kategori tablosu lig üyelerinden geldi.

### H3 · 2–8 Kas (9 Kas) — v2 tasarım
- **Resimler (3):** kapak (T1 sonuçlar, 4 ödül: haftanın takımı / en mağdur / en haram / yedek kulübesi T5, T6 tek hafta rekorları),
  güç sıralaması (T2, ilk yayın), kulis (T3 waiver'ın altınları + FAAB, T4 revir).
- **Nasıl:** `facts_v2.py` + `render_v2.py`. Güç sırası = sezon "herkesle" oranı, yanında lig sırası.
- **Tavsiyeler (9 Kas, KR-7):**
  - Amaç etkileşim: "WhatsApp'ta muhabbet açsın"; bilgi yığını değil, hikâye.
  - Güç sıralamasında her takım için **neden** iyi / kötü olduğu yazılsın ("neyin ne olduğunu yaz").
  - Ok (▲▼) yalnız önceki sıralama yayınlandıysa; yayınlanmamışa göre ok konmaz (9 Kas hatası).
  - Draft $ ile FAAB ayrı yazılır ("$30'lık Fears" FAAB'dı, draft değil; 9 Kas hatası).
  - Waiver altını = ilk 10'da en az bir hafta oynamış; FA'dan alınıp hiç oynamamış biri (Ben Simmons) haber değil.
  - Revir takım bazında; oyuncu listesi tek başına bir şey anlatmıyor. Önemsiz sakatlık haber değil.
  - Manşet olgusal: "Kazanan da kaybeden de mağdur" gibi edebî cümle beğenilmedi.
  - "Haftanın maçı / gelecek hafta" kutusu lüzumsuz; kategori liderleri kapakta yok. Rekor = tek hafta, toplam değil.

### Ara · 14 Kas (KR-21)
- "Önemli olan ilginç olanı bulmak; her hafta her şeyi her takım için detaylı göstermek bayar." → konu havuzu (`rontgen_konular.md`),
  her pazartesi öneri görevi, 14 takımın tam dökümü yok (ilk 3 / son 3).
- Yeni konu istekleri: T12 maç sayısı ligi, T13 en iyi draft yapan takımlar (toplam değer; sakat da draft sonucu),
  T14 sakatlık mağdurları (kaçan maç × oyuncunun değeri: "Kawhi'nin 4 maçı ≠ 12. adamın 4 maçı").

### H4 · 9–15 Kas (16 Kas) — hafta odaklı paket (KR-30)
- **Resimler (3):** kapak, kulis, draft karnesi. Güç sıralaması bu hafta yok.
- **Kapak:** manşet "The Monk zirvede." + alt satırda detayı (GTD'yi 8–1, kategori puanı 25,5; Roosters 23,5 ile ikinci).
  Sonuçlarda takım başına "35 oynadı · 0 kaçırdı". Ödüller: haftanın takımı skynet (6,5 hak), en mağdur Wonderkid (−1,7; 2 asistle 5–4),
  en haram The Monk (+2,4), yedek kulübesi Wonderkid (T17: yedekteki Thybulle Curry'nin yerinde olsa maç 6–3 Wonderkid'in).
  "KISA KISA": blok rekoru (46; eski SRTKLR 39, H3), Roosters 4 haftada 4 galibiyet, Adi ve Y. Bloods 0–4.
- **Kulis:** en iyi streamer'lar (3. haftada alınıp bu hafta ilk 10'da: Cam Spencer, Day'Ron Sharpe, Jalen Smith; # = haftalık sıra / 417),
  revir (haftanın en çok kaçıranı Underwood 10 / 37 + sezon ilk 3), maç sayısı farkı (T29: 7 eşleşmenin 6'sını çok oynatan kazandı).
- **Draft karnesi (T13):** en iyi 2 draft (Wonderkid $310, The Monk $288 / $200) + herkesin en pahalı 3 alımı "şu an kaçlık".
- **Nasıl (scratch hesapları; repoda çizici var, hesap betiği yok):**
  - Hafta 4 takım toplamları ESPN box score'dan (`box_weeks.week_stats`), final yapıldı.
  - Değer = (maç başı 9 kategori z, TO yarım ağırlık − maç başı 150. oyuncunun z'si) × maç. Draft $'ı: ligin toplam draft harcaması ($2.797)
    bu değere oranla dağıtılır. Oyuncu yalnız draft eden takımdayken oynadığı maçlarla sayılır.
  - Yedek kulübesi: her takımda her yedek × her ilk-10 oyuncusu tek değişim, 9 kategori yeniden; pozisyon uygunluğuna bakılmadı.
  - Streamer sırası: haftanın box score'larından aynı z ile haftalık değer, oynayan 417 oyuncu içinde.
- **Tavsiyeler (16 Kas):**
  - Pazartesi önerisinden: güç sıralamasında büyük değişimler söylensin; sakatlık mağdurlarından bahsedilsin.
  - Cümleler açık olsun: "bu skorla" değil "bu haftaki kategori toplamları", rakibin adı yazılsın; "yenilmeyen" değil "4 haftada 4 galibiyet".
  - Manşetin alt satırı manşetin detayı olsun; başka takımın hikâyesi alt satıra girmesin (The Monk başlığı altında Roosters).
  - Yedek kulübesinde her hafta sayı verilmesin; bütün kategorilere bakılıp en ilginç olan seçilsin.
  - Rekorlar çip listesi değil kısa haber: kim kırdı, önce kimdeydi, kaçla; tek cümle.
  - Güç sıralaması her hafta değil, ~4 haftada bir.
  - Waiver'ın sezonluk altınları her hafta değil; broşür çoğunlukla o hafta olanlara yer versin (ör. önceki hafta alınıp en çok katkı verenler).
    Bu bölümün adı "en iyi streamer'lar" olabilir; "en pahalı yeni" satırı gerekmez.
  - Revir: haftanın en çok kaçıranı üstte, sezon listesi altında ve kısa (ilk 3).
  - Sonuçlarda oynanan / kaçan maç görünsün: "27 oynadı · 10 kaçırdı" diye (sayı · etiket değil).
  - Kawhi örneği ("4 maçı 12. adamın 4 maçı değil") iyi bulundu; sakatlık mağdurları bloğu yine de bu hafta çıkarıldı, yerine başka hikâye (maç sayısı farkı).
  - Draft: bırakılan oyuncu bırakana sayılmaz (GTD – Davion Mitchell); en iyi 2 draft yeter; herkesin en pahalı ilk 3 alımı ve şu an kaçlık oynadığı;
    birkaç maç oynayıp sakatlanana değer yazılmaz ("sakat, ~dönüş").
- **Açık:** güç sırası sezon oranına mı son 3 haftaya mı göre (`haram.season` power_rank son 3 haftaya bakıyor; H4'te ayrıştı). Sıradaki güç sıralaması ~H7.
