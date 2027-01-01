import json
from datetime import date
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

PARCALAR = Path("data/chunks.jsonl")
VEKTORLER = Path("data/embeddings.npy")
IDLER = Path("data/embedding_ids.json")
META = Path("data/embedding_meta.json")
MODEL_ADI = "sentence-transformers/all-MiniLM-L6-v2"


def parcalari_yukle(yol: Path) -> list[dict]:
    """chunks.jsonl dosyasını okur, parçaların listesini döndürür."""
    with open(yol, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def embedding_metni(parca: dict) -> str:
    """Embedding'e verilecek metni oluşturur: başlık yolu önce, metin sonra."""
    return f"{parca['baslik_yolu']}\n{parca['metin']}"


def main() -> None:
    parcalar = parcalari_yukle(PARCALAR)
    metinler = [embedding_metni(p) for p in parcalar]

    model = SentenceTransformer(MODEL_ADI)
    vektorler = model.encode_document(
        metinler,
        batch_size=32,
        show_progress_bar=True,
        normalize_embeddings=True,
    )

    meta = {
        "model_adi": MODEL_ADI,
        "parca_sayisi": len(parcalar),
        "vektor_boyutu": vektorler.shape[1],
        "max_seq_length": model.max_seq_length,
        "tarih": date.today().isoformat(),
    }

    np.save(VEKTORLER, vektorler)
    IDLER.write_text(json.dumps([p["id"] for p in parcalar], ensure_ascii=False), encoding="utf-8")
    META.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    # Kontrol: dosyalardan tekrar yükle
    yuklenen = np.load(VEKTORLER)
    idler = json.loads(IDLER.read_text(encoding="utf-8"))
    uzunluklar = np.linalg.norm(yuklenen, axis=1)
    print(f"Vektörler: {yuklenen.shape}, id sayısı: {len(idler)}")
    assert len(idler) == len(yuklenen), "Id sayısı ile vektör sayısı uyuşmuyor"
    print(f"Vektör uzunlukları: en az {uzunluklar.min():.4f}, en çok {uzunluklar.max():.4f}")
    assert np.allclose(uzunluklar, 1.0, atol=1e-3), "Vektörler normalize edilmemiş"
if __name__ == "__main__":
    main()