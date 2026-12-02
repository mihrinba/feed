# Projeksiyon: gereksinimler (F102)

Serhat 13 Kas 2026. Durum: **onaylandı (13 Kas 23:13), tek seferde uygulanıyor** ("staging yapmıyoruz, her parametreyi yap bitir"); aşağıdaki [13 Kas] notları Serhat'ın cevaplarıdır. Onaylanan maddeler `docs/kararlar.md`'ye (KR), ekran kuralları
`docs/tasarim.md`'ye, yorum kuralları `docs/claude_yorum.md`'ye işlenir. Mevcut motor: F32 (`collectors/projections.py` → `proj_week.json`).

## A. Amaç ve kapsam
- A1. Asıl kullanım: **sıradaki eşleşmeyi** kategori kategori görmek. Takımları genel ortalamayla karşılaştırmak (Compare teams) yetmez;
  o haftanın maç sayısı × oyuncunun o haftaki beklenen üretimi gerekir.
- A2. Projeksiyon ve oyuncu görüşü (kademe, Outlook) **el ele** ilerler: görüş projeksiyonun varsayımlarını belirler, projeksiyonun
  sonucu bir sonraki görüşün girdisidir.
- A3. Sitede projeksiyonla ilgili her şey **Settings › Experimental features** açıkken görünür; kapalıyken hiçbir yerde görünmez.
- A4. Dış kaynak projeksiyonu (BBM, Yahoo, ESPN) kullanılmaz.

## B. Oyuncu projeksiyonu: hesap
- B1. Formül her oyuncuda aynı iskelettir: **beklenen dakika × dakika başı oran × beklenen maç**; ama **her oyuncunun ayarı ayrıdır**
  ve o ayarı Claude o oyuncunun yorumunu yazarken verir (B4–B6).
- B2. Dakika başı oranlar **ağırlıklı son dönem performansından** gelir (bu sezon, son 14 / 7 gün, geçen sezon; ağırlığı Claude seçer).
- B3. Her kategori kendi ölçüsünde **uzun dönem ortalamasına çekilir**:
  - FT%: belirleyici olan **kariyer** ortalamasıdır. FG% de kariyere çekilir ama **rol de belirleyicidir** [13 Kas]: 3'lük atmaya
    başlayan uzunun FG'sinin düşmesi normaldir → FG ayrı tahmin edilmez; 2'lik ve 3'lük yüzdeleri ayrı ayrı kariyere çekilir, FG şut
    dağılımından çıkar. 3PA / 3P% ve şut bölgeleri oyuncu başına tutulur (`box.jsonl` `tpa`, `zones`; FG düşüşünü / sayı artışını açıklar).
    5 yıldır %90 atan biri 3–5 maç %78 attıysa projeksiyon %90'a yakın kalır.
  - Kullanım (usage): takım içi dinamik değişmediyse ve oyuncu takım değiştirmediyse **oynamaz**.
  - Sayı ayrıca tahmin edilmez; dakika, kullanım ve yüzdelerden türer.
  - Üçlük, top çalma, blok: orta güçte çekilir.
- B4. **İstisnaları Claude yazar**, nedeni ile: "bilek sakatlığı var, FT'yi kariyere çekme", "takas oldu / rol değişti, kullanımı yeni
  dönemden al", "yeni şut profili kalıcı". İstisna yoksa B3 geçerlidir.
- B5. **Dakika planını Claude belirler, maç maç yazılabilir:** o hafta hangi maçta kaç dakika beklediğimiz.
  - Sakat takım arkadaşının yerine oynuyorsa: o yokken X dakika, dönünce Y dakika; dönüş tarihi veriden.
  - Sakatlıktan yeni dönüyorsa: kademeli artış (ör. 18 → 22 → 26).
  - Plan Outlook'taki olgulara (`deps`) bağlanır: olgu bozulunca plan da kendiliğinden diğer dakikaya geçer / yeniden yazdırılır.
- B6. O dakikada nasıl istatistik yapacağı, oyuncu hakkında tuttuğumuz bilgiden gelir (dakika başı oranlar, "X yokken" üretimi,
  oyuncu dosyası); Claude sayı uydurmaz, veride olmayan eşik / dakika yazmaz.
- B7. **Beklenen maç sayısı (projected GP)** takvimden hesaplanır ve şunlar düşülür: sakat olduğu günler (dönüş tarihine kadar),
  B2B'nin ikinci maçında dinlenme (geçmişine ya da Claude'un kararına göre), **sık maç kaçıran oyuncuda** kaçırma oranı. Sonuç
  kesirli olabilir (4 maç → 3,4).
- B8. Day-to-day oyuncu [13 Kas]: **Claude belirler** (probable / questionable / doubtful / out): sakatlığın nedeni, bu durumda genelde
  ne olduğu; B2B'leri hep kaçıran biri questionable ise o B2B maçını kaçırır. Claude yazmadıysa motor ilk maçı %75 sayar.
- B9. Yüzdeler her yerde isabet / deneme toplamından hesaplanır (oyuncuda, takım toplamında, haftada).

## C. Hafta ve sezon sonu
- C1. **Haftalık projeksiyon** (belirlenen fantezi haftası, Pzt–Paz) ve **sezon sonu (ROS) projeksiyonu** ayrı tutulur ama **aynı
  fonksiyonun** iki tarih aralığıdır; iki ayrı sistem yazılmaz.
- C2. İçinde bulunulan hafta: gerçekleşen + kalan maçların projeksiyonu = hafta sonu tahmini.
- C3. Gelecek hafta: Yahoo'daki kilit öncesi dizilişe göre (ilk 10); kilide kadar diziliş değiştikçe güncellenir.
- C4. ROS projeksiyonundan bir **projeksiyon sırası** çıkar (maç başı ve toplam). [13 Kas] Bütün sezon maç maç hesaplanmaz: olağan
  dakika × oran × beklenen kalan maç (kapalı form).
- C5. [13 Kas] Haftanın projeksiyonu, özellik açıksa kendiliğinden görünür; hafta içinde gerçekleşen + kalan.
- C6. [13 Kas] **Hafta başlamadan önceki son projeksiyon saklanır** (`proj_hist/W<n>.json`); hafta bitince değerlendirme: ne kadar
  tutturduk, en çok yanıldıklarımız, örüntü, bariz düzeltilebilir hata (`tools/proj_eval.py` → `reports/proj_eval/W<n>.md`; Salı sabah
  raporu yorumlayıp Serhat'a yazar: `docs/gorevler/projeksiyon_degerlendirme.md`).
- C7. [13 Kas] Güncelleme sıklığı: her hat çalışmasında (günde 3 + elle); Claude'un ayarı görüş yazıldıkça değişir.

## D. Claude yorumu ve kademe
- D1. Bugün kademe (Top 150 vb.) ve "2 hafta Top 100" gibi dönemler formülle değil, yorum yazılırken muhakemeyle veriliyor; kod yalnız
  girdi sağlıyor (sezon sırası, şansa göre düzeltilmiş sıra, geçmiş). Bu değişir:
- D2. Claude yorum yazarken oyuncunun **haftalık ve ROS projeksiyonunu ve projeksiyon sırasını görür**.
- D3. Kademe projeksiyon sırasına dayanır; **bir kademeden fazla** ayrılıyorsa yorumda nedeni yazılır (denetim uyarır). Tarihli dönemin
  kademesi (ör. "Top 100 until …") o dönemin projeksiyonundan gelir. Son karar yine Claude'dadır.
- D4. Görüş her yazıldığında projeksiyon ayarı da (ağırlık, dakika planı, istisnalar, B2B) birlikte yazılır; ek yorum çalışması açılmaz.
- D5. Kartta projeksiyonun **nedeni** tek cümleyle görünür (ör. "Same starting role; last season sets his free throws").

## E. Ekranlar (hepsi Experimental features açıkken)
- E1. **Matchups › gelecek hafta:** 0 / tire yerine iki takımın kategori kategori beklenen toplamı, "Projected" etiketi, beklenen skor
  (ör. 5–4). Hafta başlayınca gerçek skora döner.
- E2. **Matchups › bu hafta:** gerçek skorun yanında hafta sonu tahmini (C2).
- E3. **Haftalık toplamlar sayfası (weekly totals):** her oyuncunun o haftaki **toplam projeksiyonu** satır satır (maç sayısı,
  dakika, 9 kategori), altta takım toplamı; böylece takım rakamının hangi oyuncudan geldiği görülür. Yedek ve IL'dekiler ayrı,
  toplama katılmaz.
- E4. **Oyuncu kartı** [13 Kas]: "3.4/4 GP" — beklenen maç projeksiyon renginde, takvimdeki sayı normal. Projeksiyon değerleri sitede
  her yerde aynı ayrı renkte gösterilir. Düşen maçın nedeni (B2B / out / day-to-day) görülebilir.
- E5. Compare teams'e "Next week (projected)" seçeneği eklenir [13 Kas: tamam].
- E6. Her ekran 360 px telefonda sığar (ekran testi kuralı).

## F. Mimari, sürümleme, ölçüm
- F1. Kod karmakarışık olmaz: tek saf fonksiyon (`girdi verisi + Claude'un ayarı + takvim + sürüm ayarları → projeksiyon`); site hesap
  yapmaz, sonucu gösterir.
- F2. Formülün ayarları (çekme güçleri, varsayılan ağırlıklar, B2B / kaçırma kuralları) **numaralı sürüm dosyasında** durur
  (`v1`, `v2`, …). Her üretilen projeksiyon sürüm numarasını taşır.
- F3. **Eskiye dönmek tek satır** (etkin sürüm); eski sürümlerin dosyası silinmez.
- F4. Günlük tahminler saklanır; bir ölçüm betiği tahmini gerçekleşenle karşılaştırır: kategori başına hata, beklenen maç sayısı
  hatası, haftalık eşleşmelerde doğru bilinen kategori sayısı. Sürümler aynı geçmiş üzerinde yan yana ölçülür.
- F5. Yeni sürüm ölçümde eskisini geçmeden etkin olmaz.
- F6. [13 Kas] Aşamalı değil, **tek seferde**: bütün parametreler v2'de; ölçüm (geriye dönük + her hafta) sonradan ayıklar.

## G. Uygulama (13 Kas)
- Motor: `collectors/projections.py` (v2), ayarlar `config/projeksiyon.json`, ölçüm `tools/proj_eval.py`, raporlar `reports/proj_eval/`.
- Geriye dönük ilk ölçüm (Hafta 2–3, yalnız formül): `reports/proj_eval/backtest.md`.
- Yorum kuralı: `docs/claude_yorum.md` → "Projeksiyon ağırlıkları"; `ctx.projection`; `check_takes` `proj_*`.
- Site (dev): Matchups, Weekly totals, oyuncu kartı, Compare teams — `docs/tasarim.md` S122–S125.

## H. Kararlar
- H1. Day-to-day: Claude belirler (B8).
- H2. Compare teams'e projeksiyon seçeneği: evet.
- H3. Rakibin dizilişi: Yahoo'da o an dizili olan.
- H4. "Şu oyuncuyu oynatsam ne olur" denemesi: sonra (backlog).
- H5. Projeksiyon herkese açık (Experimental features'ı açan herkes görür).

## Ölçüm araçları (2 Ara 2026, K784)
- `tools/proj_eval.py --backtest`: yalnız formül (sakatlık / görüş yok) — oran kalitesi.
- `tools/proj_replay.py --weeks 3-6 --versions v4,v7`: tam yeniden oynatma — her hafta başının girdileri (görüş, ESPN sakatlık raporu, takım notları) git geçmişinden; maç sayısı (oyun ihtimali grubuna göre), maç başı kategoriler, FG% / FT% (hafta ve sezonun kalanı), kategori kazananı → `reports/proj_eval/replay.md`. Yeni sürüm bunu da geçmeden `active` olmaz.
- Sürüm parametresi `ret_slip` [katsayı, gün]: ESPN'in kendi dönüş tarihinden sonraki günlerin maçlarını indirir (v4'te kapalı; v8–v13 denendi, etkin değil).
