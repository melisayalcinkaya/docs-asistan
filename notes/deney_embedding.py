import numpy as np
from sentence_transformers import SentenceTransformer
import json


model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

cumleler = [
    "How do I train a model on my own data?",
    "What is the process for fine-tuning an embedding model?",
    "The weather in Istanbul is sunny today.",
]
vektorler = model.encode(cumleler)

print("Vektör boyutu:", vektorler.shape)
print("Model en fazla kaç token görüyor:", model.max_seq_length)
print("İlk vektörün ilk 5 sayısı:", vektorler[0][:5])


def kosinus(a: np.ndarray, b: np.ndarray) -> float:
    """İki vektör arasındaki kosinüs benzerliği."""
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))


print("1-2:", kosinus(vektorler[0], vektorler[1]))
print("1-3:", kosinus(vektorler[0], vektorler[2]))
print("2-3:", kosinus(vektorler[1], vektorler[2]))

# Kendi hesabını kütüphanenin hesabıyla karşılaştır
print(model.similarity(vektorler, vektorler))

with open("data/chunks.jsonl", encoding="utf-8") as f:
    parcalar = [json.loads(satir) for satir in f]

token_sayilari = [
    len(model.tokenizer(f"{p['baslik_yolu']}\n\n{p['metin']}")["input_ids"])
    for p in parcalar
]
sinir = model.max_seq_length
asanlar = sum(1 for t in token_sayilari if t > sinir)

print(f"Ortalama token: {sum(token_sayilari) // len(token_sayilari)}")
print(f"{sinir} tokeni aşan parça: {asanlar} ({asanlar * 100 // len(parcalar)}%)")