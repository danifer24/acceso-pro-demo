#!/usr/bin/env python3
"""
AccesoPro - Generador de Preguntas Test

Genera preguntas tipo test a partir del temario mock.
Usa el contenido real del temario para crear preguntas con 4 opciones.

Uso:
  python3 scripts/generador_preguntas.py "tema o consulta"
  python3 scripts/generador_preguntas.py "fracciones" --cantidad 5
  python3 scripts/generador_preguntas.py --tema-id gm-001
  python3 scripts/generador_preguntas.py "matemáticas" --json
"""

import json
import math
import re
import sys
import os
import random
from dataclasses import dataclass, field


# ─── Cargar temario ───

def cargar_temario(path: str = None) -> dict:
    if path is None:
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "data", "temario.json")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# ─── Preguntas generadas a partir del contenido real ───

def tokenizar(texto: str) -> list[str]:
    texto = texto.lower()
    texto = re.sub(r'[^\w\sáéíóúüñÁÉÍÓÚÜÑ]', ' ', texto)
    return [t for t in texto.split() if len(t) > 2]


def extraer_frases_clave(texto: str, n: int = 3) -> list[str]:
    """Extrae frases relevantes del texto para usarlas en preguntas."""
    oraciones = re.split(r'[.?!]', texto)
    oraciones = [o.strip() for o in oraciones if len(o.split()) > 5]
    if not oraciones:
        return []
    seleccionadas = random.sample(oraciones, min(n, len(oraciones)))
    return seleccionadas


def generar_alternativas(respuesta: str, tema_actual: dict, todos_los_temas: list[dict]) -> list[str]:
    """Genera 3 alternativas falsas pero creíbles para una pregunta."""
    alternativas = []
    temas_pool = [t for t in todos_los_temas if t["id"] != tema_actual["id"]]
    random.shuffle(temas_pool)
    
    for t in temas_pool:
        if len(alternativas) >= 3:
            break
        # Extraemos conceptos de otros temas como opciones plausibles
        oraciones = re.split(r'[.?!]', t["contenido"])
        oraciones = [o.strip() for o in oraciones if len(o.split()) > 4 and len(o) < 120]
        if oraciones:
            alt = random.choice(oraciones)
            if alt != respuesta and alt not in alternativas:
                alternativas.append(alt)
    
    # Si faltan alternativas, rellenamos con conceptos genéricos del temario
    while len(alternativas) < 3:
        otros = [t for t in todos_los_temas if t["id"] != tema_actual["id"]]
        if otros:
            t = random.choice(otros)
            alt = f"{t['titulo']}: {t['contenido'][:80]}..."
            if alt not in alternativas:
                alternativas.append(alt)
    
    random.shuffle(alternativas)
    return alternativas


def generar_pregunta_desde_oracion(oracion: str, tema: dict, todos: list[dict]) -> dict | None:
    """Convierte una oración del temario en una pregunta tipo test."""
    # Buscamos un concepto clave dentro de la oración
    palabras_importantes = [w for w in tokenizar(oracion) if len(w) > 4]
    if len(palabras_importantes) < 2:
        return None
    
    # Elegimos una palabra clave para ocultar
    random.shuffle(palabras_importantes)
    palabra_clave = palabras_importantes[0]
    
    # Formateamos la pregunta
    enunciado = oracion.replace(palabra_clave, "________")
    respuesta = palabra_clave
    alternativas = generar_alternativas(respuesta, tema, todos)
    
    # Insertamos la respuesta en una posición aleatoria entre las alternativas
    pos = random.randint(0, len(alternativas))
    alternativas.insert(pos, respuesta)
    
    return {
        "enunciado": enunciado.strip(),
        "opciones": alternativas,
        "respuesta": respuesta,
        "respuesta_idx": pos,
        "tema_id": tema["id"]
    }


def generar_preguntas_desde_tema(tema: dict, todos: list[dict], cantidad: int = 3) -> list[dict]:
    """Genera N preguntas tipo test a partir del contenido de un tema."""
    frases = extraer_frases_clave(tema["contenido"], n=cantidad * 2)
    preguntas = []
    
    random.shuffle(frases)
    for frase in frases:
        if len(preguntas) >= cantidad:
            break
        pregunta = generar_pregunta_desde_oracion(frase, tema, todos)
        if pregunta:
            preguntas.append(pregunta)
    
    return preguntas


# ─── CLI ───

def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description="AccesoPro - Generador de preguntas test",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("consulta", nargs="?", default=None, help="Tema o consulta sobre la que generar preguntas")
    parser.add_argument("--tema-id", type=str, default=None, help="ID del tema directamente")
    parser.add_argument("--cantidad", "-n", type=int, default=3, help="Número de preguntas (default: 3)")
    parser.add_argument("--asignatura", "-a", type=str, default=None, help="Filtrar por asignatura")
    parser.add_argument("--prueba", "-p", type=str, default=None, help="Filtrar por prueba")
    parser.add_argument("--json", action="store_true", help="Salida en JSON")
    
    args = parser.parse_args()
    
    data = cargar_temario()
    temas = data["temas"]
    
    tema_seleccionado = None
    
    if args.tema_id:
        for t in temas:
            if t["id"] == args.tema_id:
                tema_seleccionado = t
                break
    elif args.consulta:
        # BM25 simple para encontrar el tema más relevante
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "..", "buscador-temario-bm25", "scripts"))
        from buscador_temario import BM25, cargar_temario as ct, Documento
        docs = ct()
        bm25 = BM25()
        bm25.fit(docs)
        resultados = bm25.search(args.consulta, top_k=1)
        if resultados:
            doc_id = resultados[0][0].id
            for t in temas:
                if t["id"] == doc_id:
                    tema_seleccionado = t
                    break
    
    if not tema_seleccionado:
        # Si no hay selección o no se encontró, elegir aleatorio
        filtrados = temas
        if args.asignatura:
            filtrados = [t for t in filtrados if args.asignatura.lower() in t["asignatura"].lower()]
        if args.prueba:
            filtrados = [t for t in filtrados if args.prueba.lower() in t["prueba"].lower()]
        if filtrados:
            tema_seleccionado = random.choice(filtrados)
    
    if not tema_seleccionado:
        print(json.dumps({"error": "No se encontró ningún tema", "preguntas": []}, ensure_ascii=False))
        sys.exit(0)
    
    preguntas = generar_preguntas_desde_tema(tema_seleccionado, temas, cantidad=args.cantidad)
    
    if args.json:
        output = {
            "tema": tema_seleccionado["titulo"],
            "asignatura": tema_seleccionado["asignatura"],
            "prueba": tema_seleccionado["prueba"],
            "total_preguntas": len(preguntas),
            "preguntas": preguntas
        }
        print(json.dumps(output, ensure_ascii=False, indent=2))
    else:
        print(f"\n🧪 Preguntas tipo test — {tema_seleccionado['titulo']}")
        print(f"   📚 {tema_seleccionado['asignatura']} · {tema_seleccionado['prueba']}\n")
        for i, p in enumerate(preguntas, 1):
            print(f"  {i}. {p['enunciado']}")
            for j, op in enumerate(p['opciones']):
                marca = "✅" if j == p['respuesta_idx'] else "  "
                print(f"     {marca} {chr(97+j)}) {op[:100]}")
            print()


if __name__ == "__main__":
    main()