# docs-asistan

Sentence Transformers dokümantasyonuyla ilgili soruları, cevabın
dayandığı kaynak sayfaları göstererek yanıtlayan bir RAG asistanı.

> Durum: Geliştiriliyor — 1. hafta (arama katmanı)

## Problem

Sentence Transformers dokümantasyonunda birçok konu farklı sayfalara
dağılmış durumda. Örneğin bir modeli eğitmek için gereken bilgi;
eğitim, loss fonksiyonları ve veri formatı sayfalarına bölünmüş.
Bu proje, kullanıcının sorusuyla ilgili bölümleri bulur ve sade bir
cevap hazırlar. Cevabın altında bilginin alındığı kaynak sayfalar da
gösterilir.

## Kullanıcı

Sentence Transformers ile embedding modeli kullanan ya da eğiten
geliştiriciler. Özellikle belirli bir işi (ör. model eğitmek,
ONNX'e çevirmek, doğru loss fonksiyonunu seçmek) yapmak isteyen
ama hangi sayfaya bakacağını bilmeyen kişiler.

## Başarı ölçütü

- Arama: Doğru dokümanın ilk 3 sonuç içinde olma oranı (hit@3)
- Cevap: Kaynağı doğru gösterilen cevap oranı
- Dokümanda olmayan sorularda "bulamadım" deme oranı

## Sonuçlar

| Tarih | Değişiklik | hit@3 | Not |
| --- | --- | --- | --- |
| — | Henüz ölçülmedi | — | 6. günde ilk ölçüm |

## Veri kaynağı

- Kaynak: [Sentence Transformers GitHub reposu](https://github.com/huggingface/sentence-transformers)
- Lisans: Apache-2.0 ([LICENSE](https://github.com/huggingface/sentence-transformers/blob/main/LICENSE))
- Dahil edilenler: `docs/` altındaki `.md` ve `.rst` dosyaları,
  `examples/**/README.md`
- Hariç tutulanlar:
  - `docs/package_reference/` — otomatik üretilmiş API referansı,
    dosyalarda okunabilir metin yok
  - `*_sidebar.rst` — başka sayfalara eklenen parçalar
  - 50 kelimeden kısa dosyalar
  - Kaynak kod, testler, notebook'lar, görseller
- Temizlik: `.. include::` satırları parçalamadan önce siliniyor
- Toplam: 111 dosya, 880 parça (ortalama 135 kelime, en kısa 30, en uzun 858)
- Sürüm: commit `a664e91` (2026-12-29 tarihinde alındı)

Ham veri `data/raw/` altında tutulur ve değiştirilmez. Tüm seçim
`src/ingest.py` içinde yapılır.


## Kurulum

```bash
git clone https://github.com/melisayalcinkaya/docs-asistan.git
cd docs-asistan
uv sync
git clone https://github.com/huggingface/sentence-transformers.git data/raw/sentence-transformers
git -C data/raw/sentence-transformers checkout a664e91a001764b7ec2e9cc5fe90d0f3d7a4c0ea
```

## Kullanım
Henüz yok, 5. günde eklenecek.


## Kararlar

| Karar | Neden | Eksi yanı |
| --- | --- | --- |
| Framework kullanmadan RAG | Her adımı anlamak için | Daha çok kod |
| Veri kaynağı olarak dokümantasyon | Doğru cevap belgeden kontrol edilebilir | Tek kütüphaneyle sınırlı |
| Ham veriyi değiştirmeden filtrelemeyi kodda yapmak | Tekrarlanabilirlik, sonradan farklı filtreleri deneyebilmek | Filtre kuralları kodda bakım gerektirir |
| Parça id'si `dosya_yolu#sıra` biçiminde (ör. `docs/quickstart.rst#3`) | Bir dosya eklenip çıkarıldığında diğer dosyaların parça id'leri değişmez; deneyleri karşılaştırmak kolaylaşır. Id'ye bakınca parçanın hangi dosyadan geldiği de görülür. | Sayısal id'ye göre daha uzun; aynı dosya içinde bölümler değişirse o dosyanın id'leri kayar. |
| Kod `src/docs_asistan/` paketinde | Modüller birbirini import edebilir; ileride test ve API eklemek kolaylaşır | `python -m` ile repo kökünden çalıştırmak gerekiyor |
| Parça boyutu en fazla 200, en az 30 kelime | Embedding modeli yaklaşık 256 token (≈200 kelime) görüyor | Parça boyutu deneyi Faz 2'de yapılacak |
| Kod blokları, girintili bloklar ve tablolar bölünmüyor | Ortasından kesilen kod anlamsız olur | Parçaların %7'si 200 kelimeyi aşıyor |
| Kısa bölümler komşusuyla birleşiyor, uzun olanın başlık yolu kalıyor, kısa olanın başlığı metne ekleniyor | Kısa bölümün başlığı kaybolmuyor | Başlık yolu bazen içeriğin yalnızca bir kısmını tanımlıyor |
| Token sınırı sorunu ilk ölçümden sonra düzeltilecek | Önce mevcut parçalamayla ilk hit@3 puanı alınacak, sonra token bazlı parçalama ile farkı ölçülecek | İlk puan, parçaların %65'si kesilmiş haliyle alınacak |

## Bilinen sınırlar

- Benzer içerikli sayfalar var (ör. üç model türü için ayrı
  `efficiency` sayfaları). Arama yanlış model türünün sayfasını
  getirebilir.
- Parçaların %65'si (572 parça) embedding modelinin 256 token sınırını
  aşıyor; ortalama parça 430 token. Parçalama kelime sayısıyla yapılıyor
  ama kod ve RST işaretleri kelime başına yaklaşık 3 token üretiyor.
  Bu parçaların 256 tokenden sonraki kısmı aramada görülmüyor.
  Faz 2'de token bazlı parçalama denenecek.
- 30 kelimeden kısa bölümler komşusuyla birleştiriliyor ve uzun olanın
  başlık yolunu alıyor. Kısa bölümün başlığı metnin başına ekleniyor,
  ama başlık yolunda görünmüyor (ör. msmarco-v5.md'de "Changes in v4"
  içeriği "Changes in v3" etiketiyle kaydediliyor).

## Yol haritası

- [x] Veri analizi ve kaynak seçimi
- [ ] Test soruları (20)
- [ ] Parçalama
- [ ] Embedding ve arama
- [ ] İlk ölçüm
- [ ] LLM ile cevap üretimi