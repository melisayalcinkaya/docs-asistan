from collections import Counter
from pathlib import Path
import re
import json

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
    """Dosyayı okur, '.. include::' satırlarını ve eval-rst işaretlerini siler."""
    temiz_satirlar = []
    rst_blogunda = False
    kod_blogunda = False

    for satir in yol.read_text(encoding="utf-8").splitlines():
        s = satir.strip()
        if s.startswith(".. include::"):
            continue
        if not kod_blogunda and s.startswith("```{eval-rst}"):
            rst_blogunda = True
            temiz_satirlar.append("")           # işaret yerine boş satır
        elif rst_blogunda and s == "```":
            rst_blogunda = False
            temiz_satirlar.append("")
        else:
            if s.startswith("```"):             # normal kod bloğu, kalsın
                kod_blogunda = not kod_blogunda
            temiz_satirlar.append(satir)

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
        if s.startswith("```"):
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
    """Parçalara id verip JSONL olarak yazar, istatistikleri yazdırır."""
    if not parcalar:
        raise ValueError("Kaydedilecek parça yok, HAM_VERI yolunu kontrol et.")

    sayac = Counter()                            # her dosyanın kendi sırası
    with cikti.open("w", encoding="utf-8", newline="\n") as f:
        for p in parcalar:
            kaynak = p["kaynak_dosya"]
            kayit = {"id": f"{kaynak}#{sayac[kaynak]}", **p}
            sayac[kaynak] += 1
            f.write(json.dumps(kayit, ensure_ascii=False) + "\n")

    kelime_sayilari = [len(p["metin"].split()) for p in parcalar]
    print(f"Toplam parça: {len(parcalar)}")
    print(f"En kısa: {min(kelime_sayilari)}, en uzun: {max(kelime_sayilari)}, ortalama: {sum(kelime_sayilari) // len(kelime_sayilari)}")
    print(f"Kaydedildi: {cikti}")
    print(f"Farklı dosya: {len({p['kaynak_dosya'] for p in parcalar})}")
    uzunlar = [p for p in parcalar if len(p["metin"].split()) > MAX_KELIME]
    print(f"{MAX_KELIME} kelimeyi aşan parça: {len(uzunlar)} ({len(uzunlar) * 100 // len(parcalar)}%)")


def main() -> None:
    """Dosyaları okur, parçalara böler ve JSONL olarak kaydeder."""
    dosyalar = dosyalari_bul(HAM_VERI)
    tum_parcalar = []
    elenenler = []

    for yol in dosyalar:
        metin = oku_ve_temizle(yol)
        if len(metin.split()) < MIN_KELIME_DOSYA:
            elenenler.append(yol)
            continue
        bolumler = basliklara_bol(metin, yol)
        tum_parcalar.extend(boyut_ayarla(bolumler))   # her dosya ayrı işlenir

    print(f"İşlenen dosya: {len(dosyalar) - len(elenenler)}, kısa olduğu için elenen: {len(elenenler)}")
    for yol in elenenler:
        print(f"  {yol.relative_to(HAM_VERI).as_posix()}")

    kaydet(tum_parcalar, CIKTI)
    #     # En uzun 5 parça
    # en_uzunlar = sorted(tum_parcalar, key=lambda p: len(p["metin"].split()), reverse=True)[:5]
    # for p in en_uzunlar:
    #     ilk = p["metin"].splitlines()[0][:60]
    #     print(f"  {len(p['metin'].split())} kelime | {p['kaynak_dosya']} | {ilk}")

    # # Rastgele 5 parça (okunabilirlik kontrolü)
    # import random
    # random.seed(42)
    # for p in random.sample(tum_parcalar, 5):
    #     print("\n" + "=" * 60)
    #     print(p["kaynak_dosya"], "|", p["baslik_yolu"])
    #     print("-" * 60)
    #     print(p["metin"][:600])


if __name__ == "__main__":
    main()
