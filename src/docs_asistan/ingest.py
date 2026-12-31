from pathlib import Path
import re

BASLIK_DESENI_MD = re.compile(r"^(#{1,6})\s+(.*)")
CIZGI_DESENI_RST = re.compile(r"^([=\-~^*+#_`:.'\"])\1{2,}\s*$")
HAM_VERI = Path("./data/raw/sentence-transformers")
CIKTI = Path("./data/chunks.jsonl")
MIN_KELIME_DOSYA = 50
HARIC_KLASORLER = {"package_reference", "_static", "_templates"}
MODEL_TURLERI = {"sentence_transformer", "cross_encoder", "sparse_encoder", "multi_vector_encoder"}
MAX_KELIME = 200
MIN_KELIME = 30

def dosyalari_bul(kok: Path) -> list[Path]:
    """Dahil/hariç kurallarına uyan .md ve .rst dosyalarını döndürür."""

    rst_dosyalari = [
        f for f in kok.glob("docs/**/*.rst")
        if not haric_mi(f)
    ]

    md_dosyalari = [
        f for f in kok.glob("docs/**/*.md")
        if not haric_mi(f)
    ]

    readme_dosyalari = [
        f for f in kok.glob("examples/**/README.md")
        if not haric_mi(f)
    ]

    print(f"Bulunan .rst dosya sayısı: {len(rst_dosyalari)}")
    print(f"Bulunan .md dosya sayısı: {len(md_dosyalari)}")
    print(f"Bulunan README.md dosya sayısı: {len(readme_dosyalari)}")

    return sorted(rst_dosyalari + md_dosyalari + readme_dosyalari)

def haric_mi(yol: Path) -> bool:
    """Yol hariç tutulan bir klasörün içindeyse ya da sidebar dosyasıysa True döner."""


    if any(parca in HARIC_KLASORLER for parca in yol.parts):
        return True
    if yol.name.endswith("_sidebar.rst"):
        return True
    return False   


def oku_ve_temizle(yol: Path) -> str:
    """Dosyayı okur, '.. include::' satırlarını siler."""
    metin = yol.read_text(encoding="utf-8")
    satirlar = metin.splitlines()
    temiz_satirlar = [s for s in satirlar if not s.lstrip().startswith(".. include::")]
    return "\n".join(temiz_satirlar)

def model_turu(yol: Path) -> str:
    """Dosya yoluna göre model türünü döndürür.""" 
    parcalar = yol.relative_to(HAM_VERI).parts
    for tur in MODEL_TURLERI:
        if tur in parcalar:
            return tur
    return "genel"

def rst_baslik_mi(satirlar: list[str], i: int) -> bool:
    """i. satır başlık, i+1. satır alt çizgisi mi?"""
    if i + 1 >= len(satirlar):
        return False
    baslik, cizgi = satirlar[i], satirlar[i + 1]
    if not baslik.strip() or baslik[0].isspace():   # boş ya da girintili
        return False
    if i > 0 and satirlar[i - 1].strip():           # üstü boş satır olmalı
        return False
    return bool(CIZGI_DESENI_RST.match(cizgi)) and len(cizgi.rstrip()) >= len(baslik.rstrip())

def basliklara_bol(metin: str, yol: Path) -> list[dict]:
    """Metni başlıklara göre böler. Her bölüm: kaynak_dosya, baslik_yolu, metin."""
    kaynak = yol.relative_to(HAM_VERI).as_posix()
    tur = model_turu(yol)

    bolumler = []
    baslik_yigini = []
    mevcut_satirlar = []
    kod_blogunda = False

    def bolumu_kaydet():
        bolum_metni = "\n".join(mevcut_satirlar).strip()
        if bolum_metni:                          # boş bölümleri kaydetme
            bolumler.append({
                "kaynak_dosya": kaynak,
                "baslik_yolu": " > ".join([tur] + [b for _, b in baslik_yigini]),
                "metin": bolum_metni,
            })

    satirlar = metin.splitlines()
    md_mi = yol.suffix == ".md"
    cizgi_sirasi = []                    # RST: karakterlerin görülme sırası
    i = 0

    while i < len(satirlar):
        satir = satirlar[i]
        seviye = None
        adim = 1

        if md_mi:
            if satir.lstrip().startswith("```"):
                kod_blogunda = not kod_blogunda
            elif not kod_blogunda:
                eslesme = BASLIK_DESENI_MD.match(satir)
                if eslesme:
                    seviye = len(eslesme.group(1))
                    baslik = eslesme.group(2).strip()
        elif rst_baslik_mi(satirlar, i):
            karakter = satirlar[i + 1][0]
            if karakter not in cizgi_sirasi:
                cizgi_sirasi.append(karakter)
            seviye = cizgi_sirasi.index(karakter) + 1
            baslik = satir.strip()
            adim = 2                     # alt çizgiyi de atla

        if seviye is None:
            mevcut_satirlar.append(satir)
        else:
            bolumu_kaydet()
            mevcut_satirlar.clear()
            while baslik_yigini and baslik_yigini[-1][0] >= seviye:
                baslik_yigini.pop()
            baslik_yigini.append((seviye, baslik))

        i += adim

    bolumu_kaydet()                              # son bölümü de kaydet
    return bolumler    

def paragraflara_ayir(metin: str) -> list[str]:
    """Metni paragraflara ayırır. Kod blokları ve girintili paragraflar bölünmez."""
    paragraflar = []
    mevcut_paragraf = []
    kod_blogunda = False
    rst_blogunda = False                                # ```{eval-rst} içi: kod değil, metin

    def paragrafi_bitir():
        if not mevcut_paragraf:
            return
        girintili = mevcut_paragraf[0][:1].isspace()
        metin_parcasi = "\n".join(mevcut_paragraf).rstrip()   # ilk satırın girintisi kalsın
        if girintili and paragraflar:
            paragraflar[-1] += "\n\n" + metin_parcasi
        else:
            paragraflar.append(metin_parcasi)
        mevcut_paragraf.clear()

    for satir in metin.splitlines():
        s = satir.strip()
        if not kod_blogunda and s.startswith("```{eval-rst}"):
            paragrafi_bitir()
            rst_blogunda = True                         # işaret satırını metne ekleme
        elif rst_blogunda and s == "```":
            paragrafi_bitir()
            rst_blogunda = False
        elif s.startswith("```"):
            kod_blogunda = not kod_blogunda
            mevcut_paragraf.append(satir)
        elif not s and not kod_blogunda:
            paragrafi_bitir()
        else:
            mevcut_paragraf.append(satir)

    paragrafi_bitir()
    return paragraflar

def uzun_bolumu_bol(bolum: dict) -> list[dict]:
    """MAX_KELIME'den uzun bir bölümü paragraf sınırlarından parçalara ayırır."""

    metin = bolum["metin"]
    if len(metin.split()) <= MAX_KELIME:
        return [bolum]

    paragraflar = paragraflara_ayir(metin)
    yeni_bolumler = []
    mevcut_paragraflar = []

    for p in paragraflar:
        mevcut_paragraflar.append(p)
        toplam_metin = "\n\n".join(mevcut_paragraflar)
        if len(toplam_metin.split()) > MAX_KELIME and len(mevcut_paragraflar) > 1:
            mevcut_paragraflar.pop()   # son paragrafı çıkar
            yeni_bolumler.append({
                "kaynak_dosya": bolum["kaynak_dosya"],
                "baslik_yolu": bolum["baslik_yolu"],
                "metin": "\n\n".join(mevcut_paragraflar).strip(),
            })
            mevcut_paragraflar = [p]   # son paragrafla başla

    if mevcut_paragraflar:
        yeni_bolumler.append({
            "kaynak_dosya": bolum["kaynak_dosya"],
            "baslik_yolu": bolum["baslik_yolu"],
            "metin": "\n\n".join(mevcut_paragraflar).strip(),
        })

    return yeni_bolumler

def ikisini_birlestir(a: dict, b: dict) -> dict:
    """İki bölümü yeni bir sözlükte birleştirir. Uzun olanın başlık yolu kalır."""
    if a["baslik_yolu"] == b["baslik_yolu"]:
        return {**a, "metin": a["metin"] + "\n\n" + b["metin"]}

    uzun = a if len(a["metin"].split()) > len(b["metin"].split()) else b
    metinler = []
    for x in (a, b):
        if x is uzun:
            metinler.append(x["metin"])
        else:                                   # kısa olanın başlığı metinde kalsın
            baslik = x["baslik_yolu"].split(" > ")[-1]
            metinler.append(baslik + "\n\n" + x["metin"])
    return {**uzun, "metin": "\n\n".join(metinler)}

def kisa_bolumleri_birlestir(bolumler: list[dict]) -> list[dict]:
    """Kısa bölümleri sonrakiyle, sondaki kısa bölümü öncekiyle birleştirir."""
    sonuc = []
    bekleyen = None

    for bolum in bolumler:
        if bekleyen is not None:
            bolum = ikisini_birlestir(bekleyen, bolum)
            bekleyen = None
        if len(bolum["metin"].split()) < MIN_KELIME:
            bekleyen = bolum
        else:
            sonuc.append(bolum)

    if bekleyen is not None:                    # sonda kısa bölüm kaldıysa
        if sonuc:
            sonuc[-1] = ikisini_birlestir(sonuc[-1], bekleyen)
        else:
            sonuc.append(bekleyen)

    return sonuc

def boyut_ayarla(bolumler: list[dict]) -> list[dict]:
    """Uzun bölümleri böler, kısa bölümleri komşusuyla birleştirir."""
    parcalar = []
    for bolum in bolumler:
        parcalar.extend(uzun_bolumu_bol(bolum))
    return kisa_bolumleri_birlestir(parcalar)

def kaydet(parcalar: list[dict], cikti: Path) -> None:
    """Parçaları JSONL olarak yazar, istatistikleri yazdırır."""
    ...


if __name__ == "__main__":
    dosyalar = dosyalari_bul(HAM_VERI)
    print(f"Toplam: {len(dosyalar)}")
    metinler = {}
    elenenler = []

    for yol in dosyalar:
        metin = oku_ve_temizle(yol)
        if len(metin.split()) < MIN_KELIME_DOSYA:
            elenenler.append(yol)
            continue
        metinler[yol] = metin

    print(f"Kısa olduğu için elenen: {len(elenenler)}")
    # Elenen dosyaların yollarını yazdır
    for yol in elenenler:
        print(f"Relative path: {yol.relative_to(HAM_VERI).as_posix()}")
    print(f"İşlenecek dosya: {len(metinler)}")

    
    # test_yolu = HAM_VERI / "docs/sentence_transformer/training_overview.md"
    # bolumler = basliklara_bol(metinler[test_yolu], test_yolu)

    # print(f"Bölüm sayısı: {len(bolumler)}")
    # for b in bolumler[:15]:
    #     print(b["baslik_yolu"], "|", len(b["metin"].split()), "kelime")
    # test_dosyalari = [
    # "docs/sentence_transformer/training_overview.md",
    # "docs/quickstart.rst",
    # "docs/sentence_transformer/usage/usage.rst",
    # ]
    # for t in test_dosyalari:
    #     yol = HAM_VERI / t
    #     bolumler = basliklara_bol(metinler[yol], yol)
    #     print(f"\n{t}: {len(bolumler)} bölüm")
    #     for b in bolumler[:8]:
    #         print(" ", b["baslik_yolu"], "|", len(b["metin"].split()), "kelime")

    #     for b in bolumler:
    #         ilk_satir = b["metin"].splitlines()[0]
    #         if set(ilk_satir.strip()) <= set("=-~^*+#"):
    #             print("  UYARI çizgi kalmış:", b["baslik_yolu"])

    # yol = HAM_VERI / "docs/sentence_transformer/usage/usage.rst"
    # paragraflar = paragraflara_ayir(metinler[yol])
    # print(f"{len(paragraflar)} paragraf")
    # for p in paragraflar:
    #     print(len(p.split()), "kelime,", len(p.splitlines()), "satır |", p.splitlines()[0][:60])

    # yol = HAM_VERI / "docs/sentence_transformer/training_overview.md"
    # bolumler = basliklara_bol(metinler[yol], yol)
    # model_bolumu = next(b for b in bolumler if b["baslik_yolu"].endswith("> Model"))
    # parcalar = uzun_bolumu_bol(model_bolumu)
    # print(f"Model bölümü: {len(model_bolumu['metin'].split())} kelime → {len(parcalar)} parça")
    # for p in parcalar:
    #     print(" ", len(p["metin"].split()), "kelime |", p["baslik_yolu"])

    yol = HAM_VERI / "docs/sentence_transformer/training_overview.md"
    bolumler = basliklara_bol(metinler[yol], yol)
    parcalar = boyut_ayarla(bolumler)
    kelimeler = [len(p["metin"].split()) for p in parcalar]
    print(f"{len(bolumler)} bölüm → {len(parcalar)} parça")
    print(f"En kısa: {min(kelimeler)}, en uzun: {max(kelimeler)}, ortalama: {sum(kelimeler) // len(kelimeler)}")
    print(f"Toplam kelime: önce {sum(len(b['metin'].split()) for b in bolumler)}, sonra {sum(kelimeler)}")
    # 1. Beklenen kayıp: her eval-rst bloğu 2 satır siler
    blok_sayisi = metinler[yol].count("{eval-rst}")
    print(f"eval-rst blok sayısı: {blok_sayisi} → beklenen kayıp ≈ {blok_sayisi * 2}")

    # 2. Sadece bölme adımından sonra toplam
    bolunmus = [p for b in bolumler for p in uzun_bolumu_bol(b)]
    print(f"Bölmeden sonra: {sum(len(p['metin'].split()) for p in bolunmus)}")

    # 3. Birleştirmeden sonra toplam (zaten hesaplanıyor)
    print(f"Birleştirmeden sonra: {sum(kelimeler)}")