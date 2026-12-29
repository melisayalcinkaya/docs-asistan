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