# Görev: haftalık projeksiyon değerlendirmesi (F102)

**Önce: `docs/gorevler/ortak.md`** (kopyayı güncelle, mesaj biçimi, hafta planı; K331).

Serhat 13 Kas: "her hafta bitiminde bir değerlendirme istiyorum: ne kadar tutturduk, en yanıldıklarımız neler, bir örüntü var mı, bariz
düzeltebileceğimiz hata." Salı sabahı raporu (`docs/gorevler/sabah_raporu.md` 7b) bu dosyayı uygular ve sonucu rapora ekler.

1. `reports/proj_eval/` altında en son biten haftanın raporu (`W<n>.md`, `W<n>.json`) var mı bak. Yoksa `python3 tools/proj_eval.py`
   (hat da her çalışmada dener; rapor ancak hafta dosyası ve hafta öncesi saklanan projeksiyon `data/nba/<sezon>/proj_hist/W<n>.json` varsa çıkar).
   Rapor hâlâ yoksa mesajda tek satır: "Hafta n için projeksiyon değerlendirmesi yok (neden)".
2. Raporu oku ve **yorumla** (sayıları tekrar etme): 
   - Tutturma: eşleşmelerde kategori kazananı (kaçta kaç), maç sayısı ve sayı hatası; önceki haftaların raporlarıyla kıyas (iyileşiyor mu).
   - En çok yanılınan 5 oyuncu: her biri için **neden** yanıldık — `box.jsonl`, sakatlık, `player_state.json` → `proj` ve Outlook'a bakarak:
     ayar mı yanlıştı (dakika, `mate`, `dtd`, `ramp`), öngörülemez bir şey mi oldu (maç içi sakatlık, takas), formül mü (oran)?
   - Örüntü: aynı tür hata tekrar ediyor mu (dönen oyuncuların dakikası hep yüksek, day-to-day'ler hep oynuyor, belirli kategori hep yüksek …).
   - Bariz düzeltilebilir: (a) yorum kuralı (ör. "dönüşte `ramp` yazılmıyor") → `reports/oneriler.json`'a öneri; (b) formül ayarı →
     `docs/backlog.md`'ye K satırı (öneri: `config/projeksiyon.json`'da yeni sürüm, hangi sayı, beklenen etki; `tools/proj_eval.py --backtest`
     ile ölçülmeden etkin yapılmaz); (c) veri hatası → K satırı.
3. `config/projeksiyon.json`'a dokunma, sürüm değiştirme: yalnız öner. Değişikliği Serhat onaylar.
4. Serhat'a mesajın içinde ayrı bölüm "Projeksiyon · Hafta n" (5–8 satır): tutturma, en çok yanılınan 3–5 oyuncu ve nedeni, örüntü,
   önerilen düzeltme (varsa backlog numarası).
