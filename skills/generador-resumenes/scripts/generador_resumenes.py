#!/usr/bin/env python3
"""
AccesoPro - Generador de Resúmenes

Extrae lo esencial de cada tema del temario y genera resúmenes
estructurados, esquemas visuales y fichas de estudio.

Uso:
  python3 scripts/generador_resumenes.py
  python3 scripts/generador_resumenes.py "Ecuaciones"
  python3 scripts/generador_resumenes.py --asignatura "Matemáticas"
  python3 scripts/generador_resumenes.py --prueba "Grado Superior"
  python3 scripts/generador_resumenes.py "Funciones" --formato esquema
  python3 scripts/generador_resumenes.py "Historia" --fichas
"""

import json
import math
import re
import sys
import os
import random
from dataclasses import dataclass, field
from datetime import datetime, date


# ─── Cargar temario ───

def cargar_temario(path: str = None) -> dict:
    if path is None:
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "data", "temario.json")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# ─── Datos de resumen ───

@dataclass
class FichaEstudio:
    titulo: str
    tipo: str  # "definicion", "formula", "fecha", "regla", "concepto"
    contenido: str


@dataclass
class ResumenTema:
    tema_id: str
    titulo: str
    asignatura: str
    prueba: str
    dificultad: str
    ideas_principales: list[str]
    conceptos_clave: list[dict[str, str]]  # [{"termino": ..., "definicion": ...}]
    formulas: list[str]
    fechas_clave: list[dict[str, str]]
    fichas: list[FichaEstudio]
    palabras_clave: list[str]


# ─── Procesamiento del temario ───

def extraer_oraciones(texto: str) -> list[str]:
    """Divide el contenido en oraciones significativas."""
    # Limpiar
    texto = re.sub(r'\s+', ' ', texto).strip()
    # Separar por puntos seguidos de mayúscula o salto
    oraciones = re.split(r'(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÜ])', texto)
    # También partir por puntos y aparte
    oraciones = [o.strip() for o in oraciones if len(o.strip()) > 20]
    return oraciones


def extraer_conceptos_clave(texto: str) -> list[dict[str, str]]:
    """Identifica patrones de definiciones: 'X es Y' o 'X son Y'."""
    conceptos = []
    
    # Patrón: "X es/son Y" o "X se define como Y"
    patrones = [
        r'([A-ZÁÉÍÓÚ][a-záéíóú]+(?:\s+[a-záéíóú]+){0,5})\s+es\s+(.+?)(?:\.|;)',
        r'([A-ZÁÉÍÓÚ][a-záéíóú]+(?:\s+[a-záéíóú]+){0,5})\s+son\s+(.+?)(?:\.|;)',
        r'([A-ZÁÉÍÓÚ][a-záéíóú]+(?:\s+[a-záéíóú]+){0,5})\s+se\s+(?:define|conoce|entiende|denomina)\s+(?:como\s+)?(.+?)(?:\.|;)',
        r'(?:el|la|los|las)\s+([a-záéíóú]+(?:\s+[a-záéíóú]+){1,4})\s+(?:es|son)\s+(.+?)(?:\.|;)'
    ]
    
    for patron in patrones:
        for match in re.finditer(patron, texto, re.IGNORECASE):
            termino = match.group(1).strip().lower().capitalize()
            definicion = match.group(2).strip()
            if len(termino) > 2 and len(definicion) > 10:
                conceptos.append({"termino": termino, "definicion": definicion})
    
    return conceptos


def extraer_formulas(texto: str) -> list[str]:
    """Identifica posibles fórmulas o expresiones matemáticas."""
    formulas = []
    
    # Patrones de fórmulas
    patrones = [
        r'[a-z]\s*=\s*[a-z\s\d+\-*/^√()]+(?:\s*[+\-*/]\s*[a-z\s\d]+)*',
        r'[A-Z]\s*=\s*[A-Z\s\d+\-*/^√()]+',
        r'f\([a-z]\)\s*=',
        r'x\s*=',
        r'y\s*=\s*mx',
        r'[a-z]²',
        r'√\(?[a-z0-9]',
        r'[a-z]\s*\+\s*[a-z]\s*=\s*[a-z]',
        r'Δ\s*=\s*b²',
        r'[a-z]\s*/\s*[a-z]',
        r'\d+\s*[+\-*/×÷]\s*\d+'
    ]
    
    for patron in patrones:
        for match in re.finditer(patron, texto, re.IGNORECASE):
            formula = match.group(0).strip()
            if 5 < len(formula) < 80:
                formulas.append(formula)
    
    return formulas[:5]


def extraer_fechas(texto: str) -> list[dict[str, str]]:
    """Identifica fechas históricas con su contexto."""
    fechas = []
    
    patron = r'(\d{1,2}\s+de\s+[a-zñ]+(?:\s+de\s+\d{4})?|\d{4})\s*[.,;:]?\s*(.+?)(?:\.|;)'
    
    for match in re.finditer(patron, texto):
        fecha = match.group(1).strip()
        evento = match.group(2).strip()
        if len(evento) > 10:
            fechas.append({"fecha": fecha, "evento": evento})
    
    return fechas[:5]


def extraer_palabras_clave(texto: str, n: int = 10) -> list[str]:
    """Extrae palabras relevantes (aproximación por frecuencia y longitud)."""
    # Limpiar y tokenizar
    palabras = re.findall(r'[a-zA-ZáéíóúñÁÉÍÓÚÑ]{4,}', texto.lower())
    
    # Stopwords españolas básicas
    stopwords = set([
        "para", "como", "entre", "sobre", "forma", "parte", "también",
        "puede", "este", "esta", "cada", "según", "donde", "cuando",
        "tiene", "todo", "tipo", "mismo", "otros", "través", "tanto",
        "serie", "tema", "texto", "suele", "mediante", "además", "paso",
        "general", "embargo", "través", "lugar", "modo", "etc", "vez",
        "ello", "ello", "ello", "ello", "ello", "ello", "ello", "ello",
        "tema", "autor", "partir", "final", "gran", "obra", "obras",
        "tiempo", "torno", "ello", "ello", "ello"
    ])
    
    palabras_filtradas = [p for p in palabras if p not in stopwords and len(p) > 3]
    
    # Frecuencia
    freq = {}
    for p in palabras_filtradas:
        freq[p] = freq.get(p, 0) + 1
    
    # Ordenar por frecuencia y después por longitud (más específicas)
    ordenadas = sorted(freq.items(), key=lambda x: (-x[1], -len(x[0])))
    
    return [p[0] for p in ordenadas[:n]]


def generar_ideas_principales(texto: str, n: int = 5) -> list[str]:
    """Selecciona las oraciones más relevantes como ideas principales."""
    oraciones = extraer_oraciones(texto)
    
    if not oraciones:
        return []
    
    # Puntuar por relevancia (longitud, palabras clave, posición)
    palabras_interes = set([
        "importante", "fundamental", "clave", "principal", "básico",
        "definición", "característica", "consiste", "explica", "describe",
        "también", "además", "es decir", "por tanto", "conclusión",
        "resumen", "finalmente", "primero", "segundo", "último"
    ])
    
    puntuadas = []
    for i, oracion in enumerate(oraciones):
        score = 0
        # Palabras de interés
        for palabra in palabras_interes:
            if palabra in oracion.lower():
                score += 2
        # Puntuación por posición: primeras y últimas suelen ser importantes
        if i < len(oraciones) * 0.2:
            score += 1
        if i >= len(oraciones) * 0.8:
            score += 1.5
        # Longitud adecuada (60-300 caracteres)
        if 60 <= len(oracion) <= 300:
            score += 1
        elif len(oracion) > 300:
            score -= 1
        
        puntuadas.append((score, oracion))
    
    # Seleccionar las mejores, evitando duplicados temáticos
    puntuadas.sort(key=lambda x: -x[0])
    
    seleccionadas = []
    for _, oracion in puntuadas:
        if len(seleccionadas) >= n:
            break
        # Evitar oraciones muy similares
        if not any(extraer_oraciones_diff(oracion, s) < 0.5 for s in seleccionadas):
            seleccionadas.append(oracion)
    
    return seleccionadas[:n]


def extraer_oraciones_diff(a: str, b: str) -> float:
    """Similitud simple entre dos oraciones (proporción de palabras comunes)."""
    pa = set(re.findall(r'[a-záéíóú]{3,}', a.lower()))
    pb = set(re.findall(r'[a-záéíóú]{3,}', b.lower()))
    if not pa or not pb:
        return 1.0
    inter = len(pa & pb)
    union = len(pa | pb)
    return 1.0 - (inter / union if union else 1.0)


def generar_fichas(conceptos: list[dict], formulas: list[str], fechas: list[dict]) -> list[FichaEstudio]:
    """Genera fichas de estudio a partir de los datos extraídos."""
    fichas = []
    
    for c in conceptos:
        fichas.append(FichaEstudio(
            titulo=c["termino"],
            tipo="definicion",
            contenido=c["definicion"]
        ))
    
    for f in formulas[:3]:
        fichas.append(FichaEstudio(
            titulo=f"Fórmula: {f[:30]}...",
            tipo="formula",
            contenido=f
        ))
    
    for f in fechas[:3]:
        fichas.append(FichaEstudio(
            titulo=f["fecha"],
            tipo="fecha",
            contenido=f["evento"]
        ))
    
    return fichas[:10]


# ─── Generar resumen ───

def generar_resumen(tema: dict) -> ResumenTema:
    """Genera un resumen completo de un tema."""
    contenido = tema.get("contenido", "")
    
    conceptos = extraer_conceptos_clave(contenido)
    formulas = extraer_formulas(contenido)
    fechas = extraer_fechas(contenido)
    ideas = generar_ideas_principales(contenido)
    palabras = extraer_palabras_clave(contenido)
    
    return ResumenTema(
        tema_id=tema["id"],
        titulo=tema["titulo"],
        asignatura=tema["asignatura"],
        prueba=tema["prueba"],
        dificultad=tema["dificultad"],
        ideas_principales=ideas,
        conceptos_clave=conceptos,
        formulas=formulas,
        fechas_clave=fechas,
        fichas=generar_fichas(conceptos, formulas, fechas),
        palabras_clave=palabras
    )


# ─── Formatear salida ───

def formatear_resumen_texto(resumen: ResumenTema, formato: str = "completo") -> str:
    """Da formato legible al resumen."""
    lineas = []
    
    lineas.append(f"\n📚 {resumen.titulo.upper()}")
    lineas.append(f"   {resumen.asignatura} · {resumen.prueba} ({resumen.dificultad})")
    lineas.append(f"   {'='*40}")
    
    if formato in ("completo", "ideas"):
        lineas.append(f"\n  📌 IDEAS PRINCIPALES:")
        for i, idea in enumerate(resumen.ideas_principales, 1):
            lineas.append(f"  {i}. {idea}")
    
    if formato in ("completo", "conceptos"):
        if resumen.conceptos_clave:
            lineas.append(f"\n  🎯 CONCEPTOS CLAVE:")
            for c in resumen.conceptos_clave[:6]:
                lineas.append(f"  ▸ {c['termino']}: {c['definicion']}")
    
    if formato in ("completo", "formulas") and resumen.formulas:
        lineas.append(f"\n  📐 FÓRMULAS:")
        for f in resumen.formulas:
            lineas.append(f"  ▸ {f}")
    
    if formato in ("completo", "fechas") and resumen.fechas_clave:
        lineas.append(f"\n  📅 FECHAS CLAVE:")
        for f in resumen.fechas_clave:
            lineas.append(f"  ▸ {f['fecha']}: {f['evento']}")
    
    if formato in ("completo", "palabras"):
        lineas.append(f"\n  🔑 PALABRAS CLAVE:")
        # Mostrar en grupos de 5
        pcs = resumen.palabras_clave[:15]
        for i in range(0, len(pcs), 5):
            grupo = pcs[i:i+5]
            lineas.append(f"     {' · '.join(grupo)}")
    
    if formato == "esquema":
        lineas = [f"\n📋 ESQUEMA — {resumen.titulo}", f"   {'='*40}"]
        for i, idea in enumerate(resumen.ideas_principales[:4], 1):
            lineas.append(f"\n  {i}. {idea[:60]}...")
            # Sub-puntos con conceptos relacionados
            rel = [c["termino"] for c in resumen.conceptos_clave if any(p in c["definicion"].lower() for p in idea.lower().split()[:3])]
            if rel:
                for r in rel[:3]:
                    lineas.append(f"     └ {r}")
    
    if formato == "fichas":
        lineas = [f"\n🃏 FICHAS DE ESTUDIO — {resumen.titulo}", f"   {'='*40}"]
        for i, ficha in enumerate(resumen.fichas[:8], 1):
            emoji = {"definicion": "📖", "formula": "📐", "fecha": "📅", "regla": "⚡", "concepto": "💡"}
            lineas.append(f"\n  {emoji.get(ficha.tipo, '📌')} Ficha {i}: {ficha.titulo}")
            lineas.append(f"     {ficha.contenido}")
    
    return "\n".join(lineas)


def formatear_resumen_json(resumen: ResumenTema) -> dict:
    """Devuelve el resumen como dict para JSON."""
    return {
        "tema_id": resumen.tema_id,
        "titulo": resumen.titulo,
        "asignatura": resumen.asignatura,
        "prueba": resumen.prueba,
        "dificultad": resumen.dificultad,
        "ideas_principales": resumen.ideas_principales,
        "conceptos_clave": resumen.conceptos_clave,
        "formulas": resumen.formulas,
        "fechas_clave": resumen.fechas_clave,
        "palabras_clave": resumen.palabras_clave,
        "fichas": [
            {"titulo": f.titulo, "tipo": f.tipo, "contenido": f.contenido}
            for f in resumen.fichas
        ]
    }


# ─── CLI ───

def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description="AccesoPro - Generador de Resúmenes",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  python3 generador_resumenes.py                  # todos los temas
  python3 generador_resumenes.py "Ecuaciones"      # buscar por título
  python3 generador_resumenes.py --asignatura "Matemáticas"
  python3 generador_resumenes.py --prueba "Grado Superior"
  python3 generador_resumenes.py "Historia" --formato esquema
  python3 generador_resumenes.py "Inglés" --fichas
  python3 generador_resumenes.py --asignatura "Lengua" --json --guardar resumen.json
        """
    )
    parser.add_argument("consulta", nargs="?", default=None, help="Título del tema a resumir")
    parser.add_argument("--asignatura", "-a", type=str, default=None, help="Filtrar por asignatura")
    parser.add_argument("--prueba", "-p", type=str, default=None, help="Filtrar por prueba")
    parser.add_argument("--formato", "-f", type=str, default="completo",
                        choices=["completo", "ideas", "conceptos", "esquema", "fichas", "palabras"],
                        help="Formato de salida (default: completo)")
    parser.add_argument("--fichas", action="store_true", help="Atajo para --formato fichas")
    parser.add_argument("--esquema", action="store_true", help="Atajo para --formato esquema")
    parser.add_argument("--json", action="store_true", help="Salida JSON")
    parser.add_argument("--guardar", type=str, default=None, help="Guardar en archivo JSON")
    
    args = parser.parse_args()
    
    # Resolver atajos de formato
    if args.fichas:
        args.formato = "fichas"
    if args.esquema:
        args.formato = "esquema"
    
    data = cargar_temario()
    temas = data["temas"]
    
    # Filtrar temas
    seleccionados = temas[:]
    
    if args.consulta:
        consulta = args.consulta.lower()
        seleccionados = [t for t in temas if consulta in t["titulo"].lower() or consulta in t["contenido"].lower()]
    
    if args.asignatura:
        asig = args.asignatura.lower()
        seleccionados = [t for t in seleccionados if asig in t["asignatura"].lower()]
    
    if args.prueba:
        pr = args.prueba.lower()
        seleccionados = [t for t in seleccionados if pr in t["prueba"].lower()]
    
    if not seleccionados:
        # Fallback: mostrar algunos
        print(json.dumps({"error": "No hay temas con esos filtros", "resumenes": []}, ensure_ascii=False))
        sys.exit(0)
    
    # Generar resúmenes
    resumenes = [generar_resumen(t) for t in seleccionados]
    
    if args.json:
        output = {
            "total": len(resumenes),
            "resumenes": [formatear_resumen_json(r) for r in resumenes]
        }
        print(json.dumps(output, ensure_ascii=False, indent=2))
        
        if args.guardar:
            with open(args.guardar, "w", encoding="utf-8") as f:
                json.dump(output, f, ensure_ascii=False, indent=2)
            print(f"\n  💾 Guardado en {args.guardar}")
    
    else:
        print(f"\n📚 RESUMENES GENERADOS — {len(resumenes)} temas")
        print(f"   Formato: {args.formato}")
        print()
        
        for resumen in resumenes:
            print(formatear_resumen_texto(resumen, args.formato))
            print()
        
        if args.guardar:
            output = {
                "total": len(resumenes),
                "resumenes": [formatear_resumen_json(r) for r in resumenes]
            }
            with open(args.guardar, "w", encoding="utf-8") as f:
                json.dump(output, f, ensure_ascii=False, indent=2)
            print(f"\n  💾 Guardado en {args.guardar}")


if __name__ == "__main__":
    main()