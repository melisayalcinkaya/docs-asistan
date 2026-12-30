from pathlib import Path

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


def basliklara_bol(metin: str, yol: Path) -> list[dict]:
    """Metni başlıklara göre böler. Her bölüm: baslik_yolu, metin."""
    ...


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

    