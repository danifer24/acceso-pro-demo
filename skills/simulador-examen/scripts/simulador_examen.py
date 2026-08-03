#!/usr/bin/env python3
"""
AccesoPro - Simulador de Examen

Genera un examen completo con preguntas variadas del temario,
con control de tiempo, corrección automática y nota final.

Uso:
  python3 scripts/simulador_examen.py "Grado Superior"                # examen de una prueba
  python3 scripts/simulador_examen.py --prueba "Universidad" --n 10   # 10 preguntas
  python3 scripts/simulador_examen.py --variado --n 15                # mezcla de todas las pruebas
  python3 scripts/simulador_examen.py --interactivo                   # modo paso a paso
"""

import json
import math
import re
import sys
import os
import random
import time
from dataclasses import dataclass, field
from datetime import datetime, timedelta

# ─── Cargar temario ───

def cargar_temario(path: str = None) -> dict:
    if path is None:
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "data", "temario.json")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# ─── Reutilizar generador de preguntas test ───

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "..", "generador-preguntas-test", "scripts"))
from generador_preguntas import (
    cargar_temario as ct_data,
    extraer_frases_clave,
    generar_alternativas,
    generar_pregunta_desde_oracion
)

# ─── Constantes ───

TIEMPO_MINUTO_PREGUNTA = 1.5  # minutos por pregunta (estándar: 90s)
NOTA_MAXIMA = 10.0


# ─── Lógica del examen ───

@dataclass
class PreguntaExamen:
    enunciado: str
    opciones: list[str]
    respuesta: str
    respuesta_idx: int
    tema_id: str
    tema_titulo: str
    asignatura: str


@dataclass
class Examen:
    prueba: str
    preguntas: list[PreguntaExamen]
    respuestas_usuario: list[int | None] = field(default_factory=list)
    
    @property
    def total_preguntas(self) -> int:
        return len(self.preguntas)
    
    @property
    def tiempo_limite(self) -> timedelta:
        return timedelta(minutes=len(self.preguntas) * TIEMPO_MINUTO_PREGUNTA)
    
    def corregir(self, respuestas: list[int]) -> tuple[float, list[bool]]:
        """Corrige el examen y devuelve (nota, aciertos)."""
        aciertos = []
        for i, p in enumerate(self.preguntas):
            if i < len(respuestas) and respuestas[i] == p.respuesta_idx:
                aciertos.append(True)
            else:
                aciertos.append(False)
        
        nota = (sum(aciertos) / len(self.preguntas)) * NOTA_MAXIMA if self.preguntas else 0
        return round(nota, 2), aciertos


def generar_examen(temas: list[dict], todos: list[dict], num_preguntas: int = 10) -> Examen:
    """Genera un examen completo con preguntas variadas."""
    random.shuffle(temas)
    preguntas = []
    
    for tema in temas:
        if len(preguntas) >= num_preguntas:
            break
        frases = extraer_frases_clave(tema["contenido"], n=num_preguntas)
        random.shuffle(frases)
        for frase in frases:
            if len(preguntas) >= num_preguntas:
                break
            p = generar_pregunta_desde_oracion(frase, tema, todos)
            if p:
                preguntas.append(PreguntaExamen(
                    enunciado=p["enunciado"],
                    opciones=p["opciones"],
                    respuesta=p["respuesta"],
                    respuesta_idx=p["respuesta_idx"],
                    tema_id=p["tema_id"],
                    tema_titulo=tema["titulo"],
                    asignatura=tema["asignatura"]
                ))
    
    # Agrupar info de prueba
    pruebas = set(t["prueba"] for t in temas)
    prueba_str = ", ".join(sorted(pruebas))
    
    return Examen(prueba=prueba_str, preguntas=preguntas)


# ─── CLI ───

def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description="AccesoPro - Simulador de Examen",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  python3 simulador_examen.py "Grado Superior"
  python3 simulador_examen.py --prueba "Universidad" --n 8
  python3 simulador_examen.py --variado --n 15
  python3 simulador_examen.py --interactivo
        """
    )
    parser.add_argument("consulta", nargs="?", default=None, help="Prueba objetivo (Grado Medio, Superior, Universidad)")
    parser.add_argument("--prueba", "-p", type=str, default=None, help="Filtrar por tipo de prueba")
    parser.add_argument("--asignatura", "-a", type=str, default=None, help="Filtrar por asignatura")
    parser.add_argument("--n", "--num-preguntas", type=int, default=10, help="Número de preguntas (default: 10)")
    parser.add_argument("--variado", action="store_true", help="Mezcla temas de todas las pruebas")
    parser.add_argument("--interactivo", action="store_true", help="Modo interactivo paso a paso")
    parser.add_argument("--json", action="store_true", help="Salida JSON")
    parser.add_argument("--respuestas", type=str, default=None, help="Respuestas como string de índices (ej: '0,2,1,3')")
    
    args = parser.parse_args()
    
    data = cargar_temario()
    temas = data["temas"]
    
    # Seleccionar temas
    seleccionados = temas[:]
    
    if args.variado:
        # Mezcla todas las pruebas
        pass  # usamos todos
    elif args.consulta:
        seleccionados = [t for t in temas if args.consulta.lower() in t["prueba"].lower()]
    elif args.prueba:
        seleccionados = [t for t in temas if args.prueba.lower() in t["prueba"].lower()]
    elif args.asignatura:
        seleccionados = [t for t in temas if args.asignatura.lower() in t["asignatura"].lower()]
    
    if not seleccionados:
        print(json.dumps({"error": "No hay temas con esos filtros", "examen": None}, ensure_ascii=False))
        sys.exit(0)
    
    # Generar examen
    num_p = min(args.n, len(seleccionados) * 3, 25)  # máximo 25 preguntas
    examen = generar_examen(seleccionados, temas, num_preguntas=num_p)
    tiempo = examen.tiempo_limite
    
    if args.json:
        output = {
            "examen": {
                "prueba": examen.prueba,
                "total_preguntas": examen.total_preguntas,
                "tiempo_limite_minutos": round(tiempo.total_seconds() / 60, 1),
                "preguntas": [
                    {
                        "numero": i + 1,
                        "enunciado": p.enunciado,
                        "opciones": {chr(97+j): op for j, op in enumerate(p.opciones)},
                        "respuesta_correcta": chr(97 + p.respuesta_idx),
                        "tema": p.tema_titulo,
                        "asignatura": p.asignatura
                    }
                    for i, p in enumerate(examen.preguntas)
                ]
            }
        }
        
        # Si se proporcionan respuestas, corregir
        if args.respuestas:
            try:
                resp_indices = [int(r.strip()) for r in args.respuestas.split(",")]
                nota, aciertos = examen.corregir(resp_indices)
                output["resultado"] = {
                    "nota": nota,
                    "max_nota": NOTA_MAXIMA,
                    "aciertos": sum(aciertos),
                    "fallos": len(aciertos) - sum(aciertos),
                    "detalle": [
                        {"pregunta": i+1, "acertada": a, "respuesta_usuario": chr(97+resp_indices[i]) if i < len(resp_indices) else "-"}
                        for i, a in enumerate(aciertos)
                    ]
                }
            except (ValueError, IndexError):
                pass
        
        print(json.dumps(output, ensure_ascii=False, indent=2))
    
    elif args.interactivo:
        # Modo interactivo
        print(f"\n📝 EXAMEN — {examen.prueba}")
        print(f"   {examen.total_preguntas} preguntas · {round(tiempo.total_seconds()/60)} minutos\n")
        
        respuestas = []
        for i, p in enumerate(examen.preguntas, 1):
            print(f"  [{i}/{examen.total_preguntas}] {p.enunciado}")
            for j, op in enumerate(p.opciones):
                print(f"       {chr(97+j)}) {op}")
            print()
            
            valida = False
            while not valida:
                try:
                    r = input(f"  ➤ Tu respuesta (a-d): ").strip().lower()
                    idx = ord(r) - 97
                    if 0 <= idx < len(p.opciones):
                        respuestas.append(idx)
                        valida = True
                    else:
                        print("  ❌ Opción no válida. Elige a, b, c o d.")
                except (ValueError, IndexError):
                    print("  ❌ Introduce a, b, c o d.")
            print()
        
        # Corregir
        nota, aciertos = examen.corregir(respuestas)
        print(f"\n{'='*50}")
        print(f"  📊 RESULTADO: {nota:.2f} / {NOTA_MAXIMA}")
        print(f"  ✅ Aciertos: {sum(aciertos)}/{len(aciertos)}")
        print(f"  ❌ Fallos: {len(aciertos) - sum(aciertos)}")
        print(f"{'='*50}\n")
        
        for i, (p, acertada) in enumerate(zip(examen.preguntas, aciertos)):
            icono = "✅" if acertada else "❌"
            tu_resp = chr(97 + respuestas[i]) if i < len(respuestas) else "-"
            correcta = chr(97 + p.respuesta_idx)
            print(f"  {icono} {i+1}. {p.enunciado}")
            print(f"     Tu respuesta: {tu_resp} | Correcta: {correcta}")
            print()
    
    else:
        # Modo texto simple (simulación)
        print(f"\n📝 SIMULACIÓN DE EXAMEN — {examen.prueba}")
        print(f"   {examen.total_preguntas} preguntas · {round(tiempo.total_seconds()/60)} minutos")
        print(f"   {'='*40}\n")
        
        for i, p in enumerate(examen.preguntas, 1):
            print(f"  [{i}/{examen.total_preguntas}] {p.enunciado}")
            for j, op in enumerate(p.opciones):
                print(f"       {chr(97+j)}) {op}")
            print()
        
        print(f"  ⏱️  Tiempo estimado: {round(tiempo.total_seconds()/60)} minutos")
        print(f"  ℹ️  Usa --interactivo para responder el examen paso a paso")
        print(f"  ℹ️  Usa --json --respuestas '0,1,2,3' para corregir respuestas\n")


if __name__ == "__main__":
    main()