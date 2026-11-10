# mihrinba-feed — Claude için çalışma kuralları

Serhat (takım: Underwood) ile Türkçe konuş; sitenin arayüzü İngilizce kalır. Büyük resim: `docs/mimari.md`.

## Dev / prod
- **prod** = `main` dalı → https://mihrinba.homebrew.workers.dev (Cloudflare, giriş korumalı; hat.yml yayınlar; 9 Kas'a kadar mihrinba.github.io, repo arşivlendi). **dev** = `dev` dalı → https://mihrinba-dev.homebrew.workers.dev (Cloudflare, giriş korumalı; 9 Kas'a kadar ssolak.github.io/mihrinba-dev)
  (dev.yml; site kodu dev'den, veri main'den; üstte turuncu DEV etiketi).
- Site / tasarım değişiklikleri **dev**'e: `git checkout dev && git pull -q && git merge -q main` (güncel veri ve hat düzeltmeleri),
  değiştir, test et, `git push -q origin dev`. **Dev kendiliğinden kurulmaz (KR-14, Serhat 10 Kas):** her iş bitince Serhat'a "dev'i kurayım mı?" diye sor; "kur" derse `gh workflow run dev.yml --ref dev -R mihrinba/feed`. Push ya da hat dev'i kurmaz.
- Veri (kadro, hareketler, hafta dosyaları) ve acil düzeltmeler doğrudan **main**'e (canlı veri bekleyemez).
- Serhat **"proda aktar"** derse: `git checkout main && git pull -q && git merge --no-edit dev && python3 -m pytest -q && git push -q`,
  sonra `git checkout dev && git merge -q main && git push -q origin dev`. Kısa not: ne canlıya çıktı (dev'deki commit başlıkları).
  Canlı site bir sonraki hat çalışmasında güncellenir; hemen istenirse `data/run_request.txt`'e UTC zamanı yazılıp aynı push'la gönderilir.
  Aynı push'ta `docs/backlog.md`'deki "Dev'de, canlıyı bekliyor" bölümünün bütün satırları "Bitti"ye taşınır (8 Kas: dev 9 gün canlıya çıkmadı, "dev'de" satırları birikti).
- Kökte `.prod-paused` varsa canlı yayın duraklatılmıştır (hat.yml yayın adımını atlar; veri ve tavsiye çalışır, dev güncellenir).
  Canlı açık (30 Eki 2026; 9 Kas'tan beri Cloudflare). Duraklatmak için `.prod-paused` geri konur. Serhat "produ aç" derse
  `.prod-paused`'ı sil, push et: hat.yml Cloudflare'e yeniden yayınlar.

## Gereksinimler (git-gel olmasın)
- **Karar kaydı `docs/kararlar.md`** (9 Kas): Serhat'ın verdiği kararlar, nedenleri ve reddedilen seçenekler. Bir istek, backlog maddesi, tasarım / yorum kuralı ya da kod değişikliği oradaki bir kararla çelişiyorsa **değiştirmeden önce** söyle: "bu, KR-n kararını bozar; değiştirelim mi?" Onaylanan yeni karar kayda eklenir, eskisi "yerine KR-m" olur. Zamanlanmış görevler kararı kendi başına değiştirmez.
- **Backlog tek liste, asıl kopya `main`'deki `docs/backlog.md`** (9 Kas: dev ve main kopyaları ayrışınca K203–K209, OD34, F79 iki dalda farklı işlere verildi). Backlog'a yalnız main'de yaz (dev'de çalışırken de main'e ayrı commit); dev'e main → dev merge'üyle gelir. Yeni numara vermeden önce dosyadaki en büyük numaraya bak (`grep -o '^| K[0-9]*'`). İş grubu bitince (commit'ten önce) `python3 tools/backlog_check.py`: numara çakışması HATA (pytest de yakalar); açık bölümde "pkg-…'de / dev'de / yapıldı" duran satır UYARI → ilgili bölüme taşı. İşi yapan aynı commit'te satırın durumunu ve bölümünü günceller. Durum: açık → dev'de yapılınca "Dev'de, canlıyı bekliyor" bölümüne, main'de (yorum / veri / hat) yapılınca ve proda aktarınca "Bitti"ye.
- **Varsayılan akış (Serhat 7 Kas):** Serhat bir hata / sorun söylediğinde varsayılan `docs/backlog.md`'ye yazmaktır, hemen düzeltilmez (açıkça "düzelt / yap / fixle" demedikçe).
  "Düzelt" dediğinde varsayılan hattı çalıştırmamaktır: `data/run_request.txt` yazılmaz, `dev.yml` elle başlatılmaz; mesajın sonunda tek satır "Hattı çalıştırmadım (değişiklik bir sonraki çalışmada görünür)." denir.
  Hat yalnızca Serhat "hattı çalıştır" (ya da açıkça hemen görünsün) dediğinde çalıştırılır. Kadro / veri güncellemeleri de bu kurala uyar.
- Serhat "known issues'a ekle" derse iş hemen yapılmaz: `docs/backlog.md`'ye yazılır (özellik → F, sorun → K/B; öncelik, bağımlılık, dal). Dev'e alınmamış bir özelliğin dalındaki hata o özelliğin altına; düzeltme bir daldaysa dal adı yazılır. Toplu halledilince "Bitti"ye taşınır.
- Serhat'ın her site isteği `docs/tasarim.md`'ye kural olarak yazılır (genel → G, ekran → S, ölçülebilir → R + `qa/run.py`), aynı commit'te.
- Yeni istek mevcut bir kuralı bozuyorsa **değiştirmeden önce** söyle: "bu, S6'yı bozar (…); kuralı şöyle değiştirelim mi?" — onay gelince kural da değişir.

## Siteye dokunan her değişiklik (site/template.html, site/build.py, site/haram.py)
1. **Önce** `docs/tasarim.md`'yi oku. İstek bir kuralla çakışıyorsa değişiklikten önce söyle: "bu, G4'ü bozar; kuralı şöyle değiştirelim mi?"
   Kural değişirse `docs/tasarim.md`'yi de güncelle (ve ölçülebiliyorsa `qa/run.py`'ye ekle).
2. Değişikliği yap. Yeni CSS `site/template.html`'de son `</style>`'dan önce.
3. `python3 -m pytest -q` ve **ekran testi, her zaman tüm cihaz × tema × ekranlarda ve kapsamla**: `python3 qa/run.py --before HEAD --scope <dokunulan ekranlar>` (ör. `--scope haram` ya da `--scope desk_tpage,desk_team`). Kapsam dışında değişen her ekran R0 ihlalidir: bir ekranı düzeltirken başkası bozulmasın. Hızlı deneme serbest, ama commit öncesi tam koşu şart (tümü ~4 dk; hızlı deneme için
   `--only android,desk --light --views mu,lg`). Rapor `qa/out/report.md`.
4. `qa/out/diff_<cihaz>.png` (önce | sonra) ve gerekirse `qa/out/sheet_<cihaz>.png` görüntülerine **kendin bak**; G kurallarını
   da kontrol et. Kural ihlali varsa düzelt, gerçekten istisnaysa nedeniyle `qa/known.json`'a yaz.
5. Serhat'a: ne değişti (1–3 madde), değişen ekranın önce/sonra görüntüsü (SendUserFile), test sonucu; kural değişikliği önerisi varsa.
6. `python3 site/build.py`, commit, `git pull -q --rebase && git push -q`.

## Actions dakikası (Ekim 2026'da kota doldu: ekran testi her push'ta GitHub'da 10 dk koşuyordu, main'e her push tüm hattı + testleri çalıştırıyordu)
- Push = bitmiş iş grubu. Her küçük düzeltme ayrı push edilmez; dev'e bir istek grubu bitince tek push (dev.yml arka arkaya gelenleri iptal eder).
- Testler (`pytest`, `qa/run.py`) yerelde koşar; GitHub'da `tests.yml` / `qa.yml` sadece elle (workflow_dispatch) ya da PR'da.
- `hat.yml` sadece zamanlanmış saatlerde, elle, ya da `data/run_request.txt` push'unda çalışır. Kadro / kod push'u hattı çalıştırmaz;
  sitede hemen görünmesi gerekiyorsa aynı commit'te `data/run_request.txt`'e zaman yazılır.
- **Kod / kural / tavsiye düzeltmeleri `run_request` yazmaz** (Serhat 6 Kas: 15 dk'da 5 düzeltme = 5 hat). Düzeltme bir sonraki zamanlanmış çalışmada devreye girer; hemen görünmesi şartsa iş grubu bitince tek push'ta bir kez yazılır. Yorumlar: `docs/claude_yorum.md` (oturum başına tek push).
- Her iş akışında `timeout-minutes` var; yeni iş akışı eklenirse o da konur.
- Ekran testi: her değişiklikte `--scope` ile sadece dokunulan ekranlar (tüm cihaz × tema); tam koşu gün sonunda ve "proda aktar"dan önce.

## Sabit kurallar
- Gizli bilgiler sohbete yazılmaz; repo görünürlüğü / ayarları değiştirilmez.
- Yahoo entegrasyonuna dokunma (`collectors/yahoo_feed.py`, `feed.yml`, `auth.yml`).
- Site `advisor/` ve `strategy.json`'u okumaz (G12).
- Kadro verisi olmadan oyuncu önerisi yapılmaz.
- Geçmiş yeniden yazma (force push) sadece Serhat'ın onayı ve yedekle.
- Repoya ekran görüntüsü commit'leme (`qa/out/` ve `*.png` kökte yok).
- Commit mesajlarının sonunda oturumun verdiği Co-Authored-By / Claude-Session satırları.

## Sürüm
Etiket `vX.Y` (bu repo `mihrinba/feed`; eski site reposu `mihrinba/mihrinba.github.io` 9 Kas'ta arşivlendi). Bu oturumun bağlantısı etiket atamaz; Serhat GitHub'da Releases'tan atar.
