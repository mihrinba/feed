# Görev: iyileştirme turunun denetimi (Serhat 29 Ara 03:32)

**Önce: `docs/gorevler/ortak.md`** (kopyayı güncelle, mesaj biçimi; bu görevin mesajı §6'daki biçimle gider). Tasarım: `docs/iyilestirme_sistemi.md`.

Her Salı 09:17 (Amsterdam), haftalık iyileştirme turundan (`docs/gorevler/iyilestirme.md`, Salı 00:47) sonra. İki iş:
1. Turun backlog'a yazdıklarının **doğruluğunu** bağımsız olarak kontrol etmek.
2. Turun bulgularının tipine bakıp **gözden kaçan iyileştirme alanları** önermek (eksik bir değişken, yeni bir parametre, ölçülmeyen bir durum).

Serhat'ın kuralı: denetimin itiraz ettiği bir maddeye **Serhat kontrol edene kadar ne tur ne denetim ne de başka bir oturum dokunur** (içerik, durum, kod).
Denetim yalnız not ekler; madde metnini, durumunu, numarasını değiştirmez.

## 1. Turun bu hafta ne yazdığını bul
- `git log --since="8 days ago" --format="%h %ad %s" --date=iso -- docs/backlog.md reports/karne docs/claude_yorum_aday.md docs/claude_yorum.md`:
  mesajı "iyileştirme turu" ile başlayan commit(ler). Klon sığsa önce `git fetch -q --unshallow`.
- `git show <commit> -- docs/backlog.md`: turun **eklediği ya da değiştirdiği** her backlog satırı (K numarası). Aday / talimat değişiklikleri de listeye girer.
- Tur bu hafta çalışmadıysa (commit yok): mesajda tek satır "Tur bu hafta çalışmamış", 4. adımı yine yap, bitir.

## 2. Her maddeyi bağımsız doğrula
Turun cümlesine değil, veriye bak. Her madde için turun kullandığı veriden (`data/nba/<sezon>/proj_hist/`, `box.jsonl`, `reports/karne/`,
`reports/eval/`, git geçmişi) **kendi kısa script'inle** aynı sayıyı yeniden hesapla (turun aracını da çalıştırabilirsin, ama en az bir sayıyı
kendi kodunla üret). Kontrol listesi:
1. **Sayılar tutuyor mu:** turun verdiği her sayı (oran, hata, n, güven aralığı) ±%5 (ya da son hanede ±1) içinde yeniden çıkıyor mu?
2. **Payda / örneklem doğru mu:** kim dahil, kim hariç (oynamayanlar, sakatlar, <N maç), hangi haftalar; tur bunu doğru söylüyor mu?
3. **Seçim yanlılığı:** sonuç yalnız "oynadığı maçlar" gibi sonuca bağlı bir süzgeçten mi geliyor (örn. dakika tahmini yalnız oynanan maçlarda ölçülünce düşük çıkar)?
4. **Gürültü:** fark önyükleme (bootstrap, oyuncu bazında, ≥1000 tekrar) güven aralığının dışında mı? Bandın içindeki fark hipotez değildir (§5).
5. **Karıştırıcı:** başka bir değişken aynı farkı açıklıyor mu (hafta, rol, sakat dönüşü, dakika grubu)? En az bir kesitle (örn. dakika grubu ya da hafta) kontrol et.
6. **İddia edilen araç / komut** var mı, söylendiği gibi çalışıyor mu?
7. **Önerilen düzeltme** kanıtla uyumlu mu (kanıt A'yı söylerken öneri B'yi değiştirmiyor mu)?

Karar, madde başına bir tane: **doğrulandı** · **kısmen** (sayı tutuyor ama yorum / payda / öneri sorunlu) · **itiraz** (hesap hatası, yanlılık ya da gürültü yüzünden iddia ayakta durmuyor).

## 3. Not et (yalnız ekle)
- Her maddenin satırının **sonuna** (durum sütunundan önce, aynı hücreye) ekle:
  `· **Denetim <G Ay>: doğrulandı / kısmen / itiraz** — <tek iki cümle: neyi yeniden hesapladın, ne çıktı, sorun ne>.`
- **itiraz** ve **kısmen** maddelerinde ayrıca durum hücresinin başına `denetim: Serhat bekliyor · ` ekle (mevcut durumu silme).
  Bu etiket duran maddeye tur ve diğer görevler dokunmaz (`docs/gorevler/iyilestirme.md` §3).
- Ayrıntılı hesap (script, sayılar, kesitler) `reports/denetim/YYYY-MM-DD.md`'ye; backlog notu oraya atıf yapar.

## 4. Yeni iyileştirme alanları (en çok 3)
Turun maddelerinin **tipine ve karakterine** bak (hangi katman, hangi değişken, tekrar eden tema: örn. üst üste dakika sorunları, hep aynı
oyuncu grubu, hep sakat dönüşü). Algoritmada gözden kaçan şeyi ara: projeksiyonda hiç kullanılmayan bir değişken (arka arkaya maç, maç sıklığı,
rakip tempo, ev / deplasman, farkla biten maç, faul sorunu, koçun rotasyon genişliği, oyuncunun yaşı / dönüş rampası …), yanlış sabit bir
parametre, ölçülmeyen bir durum. Her öneri için:
- **Somut teklif:** hangi dosyada, hangi değişken / parametre, nasıl hesaplanır, varsayılan değer.
- **Kanıt:** ayar / test ayrımıyla (örn. W5–W7'de ölç, W8–W9'da sına; ya da geçen sezon Set A'da sına): etki büyüklüğü + önyükleme güven aralığı,
  basit tabanla kıyas. Ayarda iyileşip testte iyileşmiyorsa **aşırı uyum** (overfitting) say.
- **Aşırı uyum kontrolü:** kaç serbest parametre, kaç gözlem; test setinde tutuyor mu; geçen sezonda da var mı.
- **Karar:** öneri (kanıt güçlü) · zayıf (yönü doğru, bant içinde) · red (testte tutmuyor / aşırı uyum). **Zayıf ve red de yazılır**, nedeniyle.
Backlog'a "İyileştirme kuyruğu" bölümüne, en büyük K'nin bir fazlası numarayla (`grep -o '^| K[0-9]*'`), başlık **"Denetim önerisi: …"**,
durum `öneri · Serhat bekliyor` / `zayıf · Serhat bekliyor` / `red (not)`. Kod **değiştirilmez**.

## 5. Kaydet
`python3 tools/backlog_check.py` (0 hata). Tek commit: `docs/backlog.md`, `reports/denetim/`; mesaj "denetim <tarih>: …" + oturumun
Co-Authored-By / Claude-Session satırları; `git pull -q --rebase && git push -q`. **`data/run_request.txt` yazma**, hattı çalıştırma.

## 6. Mesaj (SendUserMessage, Türkçe, en çok 8 satır)
- Turun maddeleri: her biri tek satır, "K904 doğrulandı · K905 itiraz (neden)".
- Yeni öneriler: numara, tek cümle, karar (öneri / zayıf / red).
- Son satır: "Senin kontrolünü bekleyen: K…, K…" (yoksa "Bekleyen yok").

Değişebilecek dosyalar: `docs/backlog.md` (yalnız not ekleme ve yeni "Denetim önerisi" satırları), `reports/denetim/`. Kod, site, config,
workflow, Yahoo dosyaları, `docs/claude_yorum*.md`, `docs/kararlar.md`: dokunma.
