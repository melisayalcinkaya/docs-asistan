from pathlib import Path
import re

BASLIK_DESENI_MD = re.compile(r"^(#{1,6})\s+(.*)")
CIZGI_DESENI_RST = re.compile(r"^([=\-~^*+#_`:.'\"])\1{2,}\s*$")
HAM_VERI = Path("./data/raw/sentence-transformers")
CIKTI = Path("./data/chunks.jsonl")
MIN_KELIME_DOSYA = 50
HARIC_KLASORLER = {"package_reference", "_static", "_templates"}
MODEL_TURLERI = {"sentence_transformer", "cross_encoder", "sparse_encoder", "multi_vector_encoder"}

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


def boyut_ayarla(bolumler: list[dict]) -> list[dict]:
    """Uzun bölümleri böler, kısa bölümleri komşusuyla birleştirir."""
    ...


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
    test_dosyalari = [
    "docs/sentence_transformer/training_overview.md",
    "docs/quickstart.rst",
    "docs/sentence_transformer/usage/usage.rst",
    ]
    for t in test_dosyalari:
        yol = HAM_VERI / t
        bolumler = basliklara_bol(metinler[yol], yol)
        print(f"\n{t}: {len(bolumler)} bölüm")
        for b in bolumler[:8]:
            print(" ", b["baslik_yolu"], "|", len(b["metin"].split()), "kelime")

        for b in bolumler:
            ilk_satir = b["metin"].splitlines()[0]
            if set(ilk_satir.strip()) <= set("=-~^*+#"):
                print("  UYARI çizgi kalmış:", b["baslik_yolu"])