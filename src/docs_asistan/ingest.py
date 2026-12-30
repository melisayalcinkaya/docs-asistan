from pathlib import Path
import re

BASLIK_DESENI = re.compile(r"^(#{1,6})\s+(.*)")
HAM_VERI = Path("./data/raw/sentence-transformers")
CIKTI = Path("./data/chunks.jsonl")
MIN_KELIME_DOSYA = 50
HARIC_KLASORLER = {"package_reference", "_static", "_templates"}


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

def model_turu(yol: Path):
    """Dosya yoluna göre model türünü döndürür."""
    if "sentence_transformer" in yol.relative_to(HAM_VERI).parts:
        return "sentence_transformer"
    elif "cross_encoder" in yol.relative_to(HAM_VERI).parts:
        return "cross_encoder"
    elif "bi_encoder" in yol.relative_to(HAM_VERI).parts:
        return "bi_encoder"
    else:
        return "bilinmiyor"
    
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
                "baslik_yolu": " > ".join([tur] + baslik_yigini),
                "metin": bolum_metni,
            })

    for satir in metin.splitlines():
        if satir.lstrip().startswith("```"):
            kod_blogunda = not kod_blogunda
            mevcut_satirlar.append(satir)        # kod bloğu metinde kalsın
            continue

        if not kod_blogunda:
            eslesme = BASLIK_DESENI.match(satir)
            if eslesme:
                bolumu_kaydet()                  # önceki bölümü kaydet
                mevcut_satirlar.clear()          # yeni bölüme başla
                seviye = len(eslesme.group(1))
                baslik = eslesme.group(2).strip()
                baslik_yigini = baslik_yigini[:seviye - 1] + [baslik]
                continue

        mevcut_satirlar.append(satir)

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

    test_yolu = HAM_VERI / "docs/sentence_transformer/training_overview.md"
    bolumler = basliklara_bol(metinler[test_yolu], test_yolu)
    print(f"Bölüm sayısı: {len(bolumler)}")
    for b in bolumler[:15]:
        print(b["baslik_yolu"], "|", len(b["metin"].split()), "kelime")
    