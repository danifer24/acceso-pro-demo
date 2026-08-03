#!/usr/bin/env python3
"""
AccesoPro - Planificador de Estudio

Crea planes de estudio personalizados según la prueba objetivo,
los días disponibles y las horas diarias que el estudiante puede dedicar.

Uso:
  python3 scripts/planificador_estudio.py "Grado Superior"
  python3 scripts/planificador_estudio.py "Universidad" --dias 30 --horas-diarias 2
  python3 scripts/planificador_estudio.py --prueba "Grado Medio" --detallado
  python3 scripts/planificador_estudio.py "Universidad" --json
"""

import json
import math
import sys
import os
import random
from datetime import datetime, date, timedelta
from dataclasses import dataclass, field


# ─── Cargar temario ───

def cargar_temario(path: str = None) -> dict:
    if path is None:
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "data", "temario.json")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# ─── Configuración por prueba ───

PRUEBA_CONFIG = {
    "Grado Medio": {
        "dificultad_base": "básico",
        "asignaturas_principales": ["Lengua Castellana", "Matemáticas"],
        "temas_por_semana": 2,
        "revision_semanal": True
    },
    "Grado Superior": {
        "dificultad_base": "intermedio",
        "asignaturas_principales": ["Lengua", "Matemáticas", "Inglés"],
        "temas_por_semana": 3,
        "revision_semanal": True
    },
    "Universidad": {
        "dificultad_base": "avanzado",
        "asignaturas_principales": ["Comentario de Texto", "Matemáticas Aplicadas", "Historia"],
        "temas_por_semana": 2,
        "revision_semanal": True
    }
}

DIAS_SEMANA = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]


@dataclass
class BloqueEstudio:
    tema_id: str
    titulo: str
    asignatura: str
    dificultad: str
    dia: str
    fecha: str
    duracion_minutos: int
    tipo: str  # "teoría", "práctica", "repaso"


@dataclass
class PlanSemana:
    num_semana: int
    inicio: str
    fin: str
    bloques: list[BloqueEstudio]


@dataclass
class PlanEstudio:
    prueba: str
    fecha_inicio: str
    fecha_examen: str
    total_dias: int
    horas_diarias: int
    semanas: list[PlanSemana]
    temas: list[dict]


# ─── Generador del plan ───

def distribuir_temas(temas: list[dict], dias_disponibles: int, horas_diarias: int) -> list[PlanSemana]:
    """Distribuye los temas en bloques de estudio por semanas."""
    # Ordenar temas por dificultad (básico -> intermedio -> avanzado)
    orden_dificultad = {"básico": 0, "intermedio": 1, "avanzado": 2}
    temas_ordenados = sorted(temas, key=lambda t: (orden_dificultad.get(t["dificultad"], 1), t["asignatura"]))
    
    # Calcular bloques disponibles
    minutos_diarios = horas_diarias * 60
    minutos_por_bloque = 45  # bloques de 45 min (tiempo de atención recomendado)
    bloques_por_dia = max(1, minutos_diarios // minutos_por_bloque)
    
    # Distribuir por semanas
    temas_restantes = temas_ordenados.copy()
    random.shuffle(temas_restantes)
    
    dias_en_semana = min(7, dias_disponibles)
    bloques_totales = dias_disponibles * bloques_por_dia
    
    # Construir sesiones: teoría + práctica + repaso
    temas_a_cubrir = []
    for t in temas_restantes:
        temas_a_cubrir.append({"tema": t, "tipo": "teoría"})
        temas_a_cubrir.append({"tema": t, "tipo": "práctica"})
    
    # Añadir sesiones de repaso cada 3-4 temas
    for i in range(0, len(temas_restantes), 3):
        if i + 1 < len(temas_restantes):
            temas_a_cubrir.append({"tema": temas_restantes[i], "tipo": "repaso"})
    
    # Intercalar teoría y práctica
    sesiones_teoria = [s for s in temas_a_cubrir if s["tipo"] == "teoría"]
    sesiones_practica = [s for s in temas_a_cubrir if s["tipo"] == "práctica"]
    sesiones_repaso = [s for s in temas_a_cubrir if s["tipo"] == "repaso"]
    
    sesiones_planificadas = []
    for i in range(max(len(sesiones_teoria), len(sesiones_practica))):
        if i < len(sesiones_teoria):
            sesiones_planificadas.append(sesiones_teoria[i])
        if i < len(sesiones_practica):
            sesiones_planificadas.append(sesiones_practica[i])
    sesiones_planificadas.extend(sesiones_repaso)
    
    # Limitar a bloques disponibles
    sesiones_planificadas = sesiones_planificadas[:bloques_totales]
    
    # Asignar fechas
    hoy = date.today()
    fecha_actual = hoy
    
    semanas = []
    for i, sesion in enumerate(sesiones_planificadas):
        dia_idx = i // bloques_por_dia
        if dia_idx >= dias_disponibles:
            break
        
        dia_fecha = fecha_actual + timedelta(days=dia_idx)
        dia_nombre = DIAS_SEMANA[dia_fecha.weekday()]
        
        bloque = BloqueEstudio(
            tema_id=sesion["tema"]["id"],
            titulo=sesion["tema"]["titulo"],
            asignatura=sesion["tema"]["asignatura"],
            dificultad=sesion["tema"]["dificultad"],
            dia=dia_nombre,
            fecha=dia_fecha.isoformat(),
            duracion_minutos=minutos_por_bloque,
            tipo=sesion["tipo"]
        )
        
        num_semana = (dia_idx // 7) + 1
        while len(semanas) < num_semana:
            semanas.append(PlanSemana(
                num_semana=len(semanas) + 1,
                inicio="",
                fin="",
                bloques=[]
            ))
        
        semanas[num_semana - 1].bloques.append(bloque)
    
    # Poner fechas a las semanas
    for semana in semanas:
        inicio_semana = fecha_actual + timedelta(days=(semana.num_semana - 1) * 7)
        fin_semana = inicio_semana + timedelta(days=6)
        semana.inicio = inicio_semana.isoformat()
        semana.fin = fin_semana.isoformat()
    
    return semanas


# ─── CLI ───

def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description="AccesoPro - Planificador de Estudio",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  python3 planificador_estudio.py "Grado Superior"
  python3 planificador_estudio.py "Universidad" --dias 30 --horas-diarias 2
  python3 planificador_estudio.py --prueba "Grado Medio" --detallado
  python3 planificador_estudio.py "Grado Superior" --json
        """
    )
    parser.add_argument("consulta", nargs="?", default=None, help="Prueba objetivo")
    parser.add_argument("--prueba", "-p", type=str, default=None, help="Tipo de prueba")
    parser.add_argument("--dias", type=int, default=30, help="Días hasta el examen (default: 30)")
    parser.add_argument("--horas-diarias", type=float, default=1.5, help="Horas de estudio al día (default: 1.5)")
    parser.add_argument("--detallado", action="store_true", help="Mostrar plan día a día")
    parser.add_argument("--json", action="store_true", help="Salida JSON")
    
    args = parser.parse_args()
    
    data = cargar_temario()
    temas = data["temas"]
    
    # Determinar prueba
    prueba = args.prueba or args.consulta or "variado"
    
    if prueba.lower() != "variado":
        filtrados = [t for t in temas if prueba.lower() in t["prueba"].lower()]
        if not filtrados:
            for key in PRUEBA_CONFIG:
                if key.lower() in prueba.lower():
                    filtrados = [t for t in temas if key.lower() in t["prueba"].lower()]
                    prueba = key
                    break
        if not filtrados:
            filtrados = temas
    else:
        filtrados = temas
    
    config = PRUEBA_CONFIG.get(prueba, {
        "dificultad_base": "variado",
        "asignaturas_principales": list(set(t["asignatura"] for t in filtrados)),
        "temas_por_semana": 2,
        "revision_semanal": True
    })
    
    semanas = distribuir_temas(filtrados, args.dias, int(args.horas_diarias))
    
    if not semanas:
        print(json.dumps({"error": "No se pudo generar el plan", "plan": None}, ensure_ascii=False))
        sys.exit(0)
    
    # Estadísticas
    total_sesiones = sum(len(s.bloques) for s in semanas)
    horas_totales = total_sesiones * 45 / 60
    
    if args.json:
        output = {
            "plan": {
                "prueba": prueba,
                "fecha_inicio": date.today().isoformat(),
                "dias_disponibles": args.dias,
                "horas_diarias": args.horas_diarias,
                "total_horas_planificadas": round(horas_totales, 1),
                "total_sesiones": total_sesiones,
                "semanas": [
                    {
                        "num_semana": s.num_semana,
                        "inicio": s.inicio,
                        "fin": s.fin,
                        "bloques": [
                            {
                                "fecha": b.fecha,
                                "dia": b.dia,
                                "asignatura": b.asignatura,
                                "tema": b.titulo,
                                "tipo": b.tipo,
                                "duracion_minutos": b.duracion_minutos
                            }
                            for b in s.bloques
                        ]
                    }
                    for s in semanas
                ]
            }
        }
        print(json.dumps(output, ensure_ascii=False, indent=2))
    
    else:
        print(f"\n📅 PLAN DE ESTUDIO — {prueba}")
        print(f"   🎯 {args.dias} días · {args.horas_diarias}h/día")
        print(f"   📊 Total: {total_sesiones} sesiones (~{round(horas_totales, 1)} horas)")
        print()
        
        for semana in semanas:
            print(f"  ─── Semana {semana.num_semana} ({semana.inicio} → {semana.fin}) ───")
            
            teoria = [b for b in semana.bloques if b.tipo == "teoría"]
            practica = [b for b in semana.bloques if b.tipo == "práctica"]
            repaso = [b for b in semana.bloques if b.tipo == "repaso"]
            
            if teoria:
                print(f"\n  📖 TEORÍA:")
                for b in teoria:
                    print(f"    ▸ {b.fecha} ({b.dia}) · {b.asignatura}: {b.titulo} ({b.duracion_minutos} min)")
            
            if practica:
                print(f"\n  ✏️  PRÁCTICA:")
                for b in practica:
                    print(f"    ▸ {b.fecha} ({b.dia}) · {b.asignatura}: ejercicios de {b.titulo} ({b.duracion_minutos} min)")
            
            if repaso:
                print(f"\n  🔁 REPASO:")
                for b in repaso:
                    print(f"    ▸ {b.fecha} ({b.dia}) · {b.asignatura}: repaso {b.titulo} ({b.duracion_minutos} min)")
            
            horas_semana = len(semana.bloques) * 45 / 60
            print(f"\n  ⏱️  Total semana: {round(horas_semana, 1)} horas\n")


if __name__ == "__main__":
    main()