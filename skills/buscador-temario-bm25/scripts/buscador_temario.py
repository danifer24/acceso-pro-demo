#!/usr/bin/env python3
"""
AccesoPro - Buscador de Temario BM25
Skill: búsqueda por relevancia en el temario mock.

Uso:
  python3 scripts/buscador_temario.py "consulta de búsqueda"
  python3 scripts/buscador_temario.py "consulta" --limite 5 --prueba "Grado Superior"
  python3 scripts/buscador_temario.py "consulta" --json
"""

import json
import math
import re
import sys
import os
from collections import Counter
from dataclasses import dataclass, field, asdict

# ─── BM25 implementation (pure Python, zero dependencies) ───

@dataclass
class Documento:
    id: str
    titulo: str
    contenido: str
    prueba: str
    asignatura: str
    palabras_clave: list
    dificultad: str


def tokenizar(texto: str) -> list[str]:
    """Tokeniza a palabras minúsculas, sin signos de puntuación."""
    texto = texto.lower()
    texto = re.sub(r'[^\w\sáéíóúüñÁÉÍÓÚÜÑ]', ' ', texto)
    texto = re.sub(r'\s+', ' ', texto).strip()
    # Filtrar tokens muy cortos
    tokens = [t for t in texto.split() if len(t) > 1]
    return tokens


class BM25:
    """
    Okapi BM25 implementation.
    k1 = 1.5, b = 0.75 son valores estándar.
    """
    def __init__(self, k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self.documents: list[Documento] = []
        self.doc_lengths: list[int] = []
        self.avgdl: float = 0.0
        self.idf: dict[str, float] = {}
        self.doc_freqs: list[Counter] = []
        self.N: int = 0

    def fit(self, documents: list[Documento]):
        self.documents = documents
        self.N = len(documents)
        self.doc_lengths = []
        self.doc_freqs = []
        
        df: dict[str, int] = {}  # document frequency
        
        for doc in documents:
            tokens = tokenizar(doc.titulo + " " + doc.contenido + " " + doc.asignatura + " " + doc.prueba + " " + " ".join(doc.palabras_clave))
            freq = Counter(tokens)
            self.doc_freqs.append(freq)
            self.doc_lengths.append(len(tokens))
            
            for token in set(tokens):
                df[token] = df.get(token, 0) + 1
        
        self.avgdl = sum(self.doc_lengths) / self.N if self.N > 0 else 0.0
        
        # IDF: log(1 + (N - df + 0.5) / (df + 0.5))
        # Fórmula Robertson-Sparck Jones, evita IDF negativos
        self.idf = {}
        for token, freq in df.items():
            self.idf[token] = math.log(1 + (self.N - freq + 0.5) / (freq + 0.5))

    def search(self, query: str, top_k: int = 5) -> list[tuple[Documento, float]]:
        query_tokens = tokenizar(query)
        if not query_tokens:
            return []
        
        scores = [0.0] * self.N
        
        for token in query_tokens:
            if token not in self.idf:
                continue
            idf_val = self.idf[token]
            
            for i in range(self.N):
                tf = self.doc_freqs[i].get(token, 0)
                if tf == 0:
                    continue
                # BM25 score for this term
                score = idf_val * (tf * (self.k1 + 1)) / (tf + self.k1 * (1 - self.b + self.b * self.doc_lengths[i] / self.avgdl))
                scores[i] += score
        
        # Sort by score descending
        ranked = sorted(
            [(self.documents[i], scores[i]) for i in range(self.N) if scores[i] > 0],
            key=lambda x: x[1],
            reverse=True
        )
        
        return ranked[:top_k]


# ─── Cargar y preparar datos ───

def cargar_temario(path: str = None) -> list[Documento]:
    if path is None:
        # desde scripts/ -> subimos hasta la raiz del workspace
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "data", "temario.json")
    
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    docs = []
    for t in data["temas"]:
        docs.append(Documento(
            id=t["id"],
            titulo=t["titulo"],
            contenido=t["contenido"],
            prueba=t["prueba"],
            asignatura=t["asignatura"],
            palabras_clave=t.get("palabras_clave", []),
            dificultad=t.get("dificultad", "")
        ))
    return docs


# ─── CLI ───

def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description="AccesoPro - Buscador de temario con BM25",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  python3 buscador_temario.py "fracciones"
  python3 buscador_temario.py "guerra civil" --limite 3
  python3 buscador_temario.py "derivadas" --prueba "Universidad" --json
  python3 buscador_temario.py "verbos" --asignatura "Lengua"
        """
    )
    parser.add_argument("consulta", help="Términos de búsqueda")
    parser.add_argument("--limite", "-l", type=int, default=5, help="Número de resultados (default: 5)")
    parser.add_argument("--prueba", "-p", type=str, default=None, help="Filtrar por tipo de prueba")
    parser.add_argument("--asignatura", "-a", type=str, default=None, help="Filtrar por asignatura")
    parser.add_argument("--json", action="store_true", help="Salida en JSON")
    
    args = parser.parse_args()
    
    # Cargar documentos
    docs = cargar_temario()
    
    # Filtrar si se especifica
    if args.prueba:
        docs = [d for d in docs if args.prueba.lower() in d.prueba.lower()]
    if args.asignatura:
        docs = [d for d in docs if args.asignatura.lower() in d.asignatura.lower()]
    
    if not docs:
        print(json.dumps({"error": "No hay documentos con esos filtros", "resultados": []}, ensure_ascii=False))
        sys.exit(0)
    
    # Indexar BM25
    bm25 = BM25()
    bm25.fit(docs)
    
    # Buscar
    resultados = bm25.search(args.consulta, top_k=args.limite)
    
    if args.json:
        output = {
            "consulta": args.consulta,
            "total_resultados": len(resultados),
            "resultados": [
                {
                    "id": doc.id,
                    "titulo": doc.titulo,
                    "asignatura": doc.asignatura,
                    "prueba": doc.prueba,
                    "dificultad": doc.dificultad,
                    "relevancia": round(score, 4),
                    "resumen": doc.contenido[:200] + ("..." if len(doc.contenido) > 200 else ""),
                    "palabras_clave": doc.palabras_clave
                }
                for doc, score in resultados
            ]
        }
        print(json.dumps(output, ensure_ascii=False, indent=2))
    else:
        print(f"\n🔍 '{args.consulta}' — {len(resultados)} resultado(s)\n")
        for i, (doc, score) in enumerate(resultados, 1):
            print(f"  {i}. {doc.titulo}")
            print(f"     📚 {doc.asignatura} · {doc.prueba} · {doc.dificultad}")
            print(f"     📊 Relevancia: {score:.4f}")
            print(f"     🏷️  {', '.join(doc.palabras_clave)}")
            print(f"     {doc.contenido[:200]}{'...' if len(doc.contenido) > 200 else ''}")
            print()


if __name__ == "__main__":
    main()