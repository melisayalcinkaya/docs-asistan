## 2026-12-26 — 1. gün

**Hedef:** Repo kurulumu, veri kaynağının analizi, README.
**Durum:** Tamamlandı.

**Ne yaptım?**
- Repo, uv ortamı ve klasör yapısını kurdum.
- Sentence Transformers reposunu klonlayıp dosya türlerini analiz ettim.
- Dahil/hariç kurallarını belirledim, README'yi doldurdum.

**Nerede takıldım?**
- Kullandığımız kaynak içerisindeki belgelerin hangisini kullanabileceğim konusunda takıldım.


**Öğrendiğim:**
- Ham veriyi değiştirmek yerine filtreyi kodda tutmak tekrarlanabilirlik sağlar.
- Dokümanda benzer sayfalar var (3 model türü), arama için risk.

**Yarın ilk iş:** `training_overview` sayfasını okuyup ilk 5 test sorusunu yazmak.

## 2026-12-29 — 2. gün

**Hedef:** Test seti için 20 tane soru hazırlamak.
**Durum:** Tamamlandı.(27–29 Aralık, 3 oturumda)

**Ne yaptım?**
- quickstart.rst'den ilk 10 soruyu yazdım. Hepsi kavram sorusuydu ve
  birbirine çok benziyordu. Benzerleri birleştirip 6 soruya indirdim.
- Yapay zekaya belgeleri referans 70 soruluk geniş bir liste hazırlattım. İçinden tekrar etmeyen ve
  gerçek kullanıcı sorusuna benzeyenleri seçtim, kalanları
  questions_extra.csv'ye taşıdım.
- Training Overview sayfalarından eğitim soruları çıkardım.
- PowerShell'de `ara` ve `goster` fonksiyonlarıyla her sorunun
  cevabını ve kaynak dosyasını dokümanda buldum.
- 3 `yok` sorusunu dokümanda arama yaparak doğruladım.

**Sonuç:** 20 soru — 5 kavram, 7 nasıl, 3 detay, 2 ayrım, 3 yok.

**Öğrendiğim:**
- Soru dokümanın verdiğinden fazlasını soruyorsa cevabı uydurmak
  yerine soruyu daraltmak gerekiyor (4 ve 5 numaralı sorular).
- `yok` sorularında bilginin dokümanda olmaması yetmiyor; soruya
  benzeyen bir bilgi de olmamalı. 18 ve 20 numarayı bu yüzden değiştirdim.
- Kelimenin bir dosyada geçmesi, cevabın orada olduğu anlamına
  gelmiyor (Sigmoid araması, efficiency.rst).
- Hariç tuttuğum klasörleri (package_reference) kaynak olarak
  yazamam; sistem o dosyaları hiç görmeyecek.
- Bazı sayfalar birebir aynı metni içeriyor (quickstart.rst ve
  sparse_encoder/usage/usage.rst). Parçalamada aynı paragraf iki kez
  çıkacak.

**6. gün için değerlendirme notları:**
- Soru 9: Sistem "MTEB liderlik tablosuna bak ve kendi görevinde dene"
  fikrini veriyorsa doğru.
- Soru 18: Sistem "minimum bellek belirtilmemiş" der ve cached loss
  ipucunu eklerse doğru. GB miktarı ya da RTX 3090'ı gereksinim gibi
  sunarsa yanlış.

**Yarın ilk iş:** 3. gün — parçalama. Önce kodun nerede duracağına
karar vermek (src/ mi, src/docs_asistan/ mı), sonra ingest.py için
dosya filtreleme kısmını yazmak.

## 2026-12-30 — 3. gün (1. oturum)

**Hedef:** ingest.py — dosyaları bulmak, okuyup temizlemek, başlıklara göre bölmek.
**Durum:** Kısmen tamamlandı. Adım 1, 2 ve 3'ün Markdown kısmı bitti.
RST başlıkları, boyut ayarı ve kaydetme kaldı.

**Ne yaptım?**
- Modülleri `src/docs_asistan/` paketinin içine taşıdım. Kodu artık
  `uv run python -m docs_asistan.ingest` ile repo kökünden çalıştırıyorum.
- Adım 1 (`dosyalari_bul`, `haric_mi`): 115 dosya bulundu
  (27 .md, 20 .rst, 68 README). package_reference ve sidebar
  dosyaları elendi.
- Adım 2 (`oku_ve_temizle`): include satırları siliniyor. 50 kelime
  filtresi 4 dosyayı eledi; hepsi `training/examples.rst`. Açıp baktım,
  sadece README'lere link veren içindekiler sayfaları. 111 dosya işlenecek.
- Adım 3 (`basliklara_bol`): Markdown başlıklarına göre bölme çalışıyor.
  training_overview.md 17 bölüme ayrıldı, kod bloğundaki Python
  yorumları başlık olarak algılanmıyor.

**Nerede takıldım?**
- README kalıbını `"README.md"` yazdım, sadece kökteki dosyayı buldu.
  Doğrusu `"examples/**/README.md"`.
- Dosyaları `git mv` ile değil normal taşıdığım için git onları
  "silinmiş + yeni dosya" olarak gördü.

**Öğrendiğim:**
- `glob` sonucunu sıralamazsam dosya sırası bilgisayara göre değişebilir;
  bu da parça id'lerinin değişmesi demek.
- `git reset --soft HEAD~1` son commit'i geri alır ama değişiklikleri
  korur; `--hard` değişiklikleri de siler. Push edilmiş commit'lerde
  kullanılmaz.
- `__pycache__/` repoya girmemeli, `.gitignore`'a ekledim.
- Farklı işleri (yapı değişikliği ve kod) ayrı commit'lere koymak
  geçmişi okumayı kolaylaştırıyor.

**Gözlem:**
- Bazı bölümler çok uzun: Model 1048, Multi-Dataset Training 653,
  Evaluator 604 kelime. Model yaklaşık 200 kelimeden sonrasını
  görmediği için boyut_ayarla şart.
- docs/pretrained-models/ altındaki eski model listeleri aramayı
  bozabilir. Sonra bakılacaklar listesine ekledim.

**Yarın ilk iş:** RST başlıklarını eklemek.

## 2026-12-31 — 3. gün (2. oturum)

**Hedef:** RST başlıkları, boyut ayarlama ve chunks.jsonl'u oluşturmak.
**Durum:** Tamamlandı. 3. gün bitti.

**Sonuç:**
- 111 dosya → 880 parça (ortalama 135, en kısa 30, en uzun 858 kelime)
- 64 parça (%7) 200 kelimeyi aşıyor
- Rastgele 5 parçanın 4'ü tek başına anlaşılır; biri birleştirme
  yüzünden yanlış başlık yolu taşıyor

**Ne yaptım?**
- `model_turu`: Bilinen model türlerini yolun parçalarında arıyor,
  bulamazsa "genel" döndürüyor.
- RST başlıkları: Düzenli ifade ile bütün metni taramak yerine satır satır
  yaklaşımı seçtim; Markdown ile aynı döngüyü kullanıyor. Seviyeler
  çizgi karakterinin dosyadaki görülme sırasından geliyor.
- `paragraflara_ayir`: Kod bloklarını ve girintili blokları bölmüyor.
- `uzun_bolumu_bol` ve `kisa_bolumleri_birlestir`: 200 kelimeden uzunlar
  bölünüyor, 30 kelimeden kısalar komşusuyla birleşiyor.
- `kaydet`: Her parça `dosya_yolu#sıra` biçiminde bir id ile
  JSONL'a yazılıyor.

**Nerede takıldım ve nasıl çözdüm?**
- Kod blokları paragraflara bölünüyordu. İki neden: RST girintisi 4 değil
  3 boşluktu ve kural satır düzeyinde uygulanıyordu. Çözüm: girintili
  paragrafı paragraf düzeyinde öncekine eklemek ve girintiyi strip'ten
  önce kontrol etmek.
- 1048 kelimelik bölüm tek paragraf çıkıyordu: Bölüm ```{eval-rst}
  bloğunun içindeydi ve kod sanılıyordu. Çözüm: Bu işaretleri en başta,
  oku_ve_temizle içinde silmek.
- msmarco-v5.md'deki yanlış etiketin kaynak dosyadan geldiği düşünüldü;
  ham dosyaya bakınca başlıkların düzgün olduğunu, nedenin kendi
  birleştirme kuralım olduğunu gördüm.

**Öğrendiğim:**
- Python'da bir sözlüğü bir listeden diğerine koymak onu kopyalamaz.
  Fonksiyon aldığı sözlüğü değiştirirse, aynı sözlüğü gösteren diğer
  listeler de değişir. Yeni sözlük döndürmek ({**a, ...}) daha güvenli.
- Hatanın yerini bulmak için her adımın çıktısını ayrı ölçmek gerekiyor.
  Aynı yöntem ileride RAG hatalarında da işe yarayacak: arama mı, üretim mi?
- Bir hipotezi ham veriyle doğrulamadan kabul etmemeliyim.
- PowerShell Get-Content dosyaları varsayılan olarak UTF-8 okumuyor;
  karakter bozukluğu görürsem önce -Encoding UTF8 ile kontrol etmeliyim.

**Sonra bakılacaklar (Faz 2):**
- 200 kelimeyi aşan parçalar: tabloları satır gruplarına bölmek
- `.. raw:: html`, `<details>` ve `<img>` gürültüsünü temizlemek
- `.. toctree::` bloklarını temizlemek
- docs/pretrained-models/ klasörünü hariç tutmayı denemek
- Birleştirilen bölümlerin başlık yolu kuralını gözden geçirmek

**Yarın ilk iş:** 4. gün — embedding. Önce 3 cümleyle küçük bir deney,
sonra model.max_seq_length değerini kontrol etmek.

## 2027-01-01 — 4. gün

**Hedef:** Parçaları vektörlere çevirip kaydetmek.
**Durum:** Tamamlandı.

**Sonuç:**
- 880 parça → 880 × 384'lük vektör matrisi (data/embeddings.npy)
- Id listesi ve meta dosyası (model adı, parça sayısı, boyut,
  max_seq_length, tarih) kaydedildi
- Bütün vektörlerin uzunluğu 1 (normalize edildi)
- Üretim süresi: yaklaşık 45 saniye (CPU)

**Deney (3 cümle):**
- Vektör boyutu 384, model en fazla 256 token görüyor.
- Anlamca yakın iki soru ("train a model on my own data" ve
  "fine-tuning an embedding model"): 0.33. İlgisiz cümleyle: ≈ 0.
- Kendi yazdığım kosinüs fonksiyonu kütüphanenin sonucuyla aynı:
  nokta çarpımı / uzunlukların çarpımı.

**Büyük bulgu: token sınırı**
- 3. günde kelimeyle tahmin ettiğim oran %7'ydi.
- Token ile ölçünce: parçaların %65'i (572 parça) 256 tokeni aşıyor,
  ortalama 430 token. (İlk ölçüm sadece metin üzerindeydi, %62;
  başlık yolu da modele gittiği için gerçek oran %65.)
- Neden: kod ve RST işaretleri kelime başına yaklaşık 3 token üretiyor.
- Karar: Şimdilik düzeltmiyorum. 6. günde ilk hit@3 puanını alıp,
  Faz 2'de token bazlı parçalama ile farkı ölçeceğim.
- Kesmenin etkisini azaltmak için başlık yolunu embedding metninin
  en başına koydum; metin kesilse de konu bilgisi kalıyor.

**embed.py kararları:**
- `encode_document` kullanıyorum: bu model için encode ile aynı, ama
  prompt kullanan bir modele geçince kodu değiştirmem gerekmeyecek.
- `normalize_embeddings=True`: kosinüs benzerliği nokta çarpımına
  dönüşüyor, 5. günde tek matris çarpımıyla arama yapılacak.
- Meta dosyası: yanlış modelin vektörleriyle arama yapmak sessiz bir
  hata olurdu; meta ile bunu kontrol edebileceğim.

**Nerede takıldım?**
- Meta iki kez yazılıyordu, biri repo kökünde yanlış bir meta.json
  oluşturuyordu. Sildim.
- JSON anahtarlarında Türkçe karakter kullanmışım; ASCII'ye çevirdim.
- Kontrol satırları sadece yazdırıyordu; assert ekledim ki uyuşmazlık
  olursa program dursun.

**Sürüm kayması:**
- README 127d1de diyordu, diskteki dokümanlar a664e91 sürümündeydi.
  Muhtemelen data/raw klasöründe git pull çalıştırmışım.
- Test setini kontrol ettim: bütün kaynak dosyalar mevcut. İki sürüm
  arasında 9 .md/.rst dosyası değişmiş, hiçbiri test kaynağı değil.
- README'yi a664e91'e güncelledim ve klasörü bu commit'e kilitledim
  (detached HEAD). data/raw altında git pull çalıştırılmaz.

**Öğrendiğim:**
- Kosinüs benzerliğinde mutlak değer değil sıralama önemli. 0.33 düşük
  görünse de ilgisiz cümlelerin 0'ına göre açık ara önde. Skorlar
  modelden modele değişir, farklı modellerin skorları karşılaştırılmaz.
- Kullanıcı dilindeki sorular küçük model için zor olacak; ilk hit@3
  puanının düşük çıkması beklenen bir şey.
- Tahmin ile ölçüm arasında 9 kat fark çıktı (%7 ve %65). Ölçüm, modele
  gerçekten giden metin üzerinde yapılmalı.
- Bir değerlendirmeyi uygulamadan önce kendim doğrulamalıyım: sürümü
  ve token oranını kendi komutlarımla kontrol ettim.

**Sonra bakılacaklar:**
- Token bazlı parçalama (Faz 2'nin ilk deneyi)
- examples/.../hpo/README.rst dahil edilmiyor (.md değil .rst)

**Yarın ilk iş:** 5. gün — search.py. Yükleme ile aramayı ayrı
fonksiyonlara bölmek, meta kontrolü, ara() fonksiyonunu yazmak.