#!/usr/bin/env python3
"""
AccesoPro - Analizador de Progreso

Evalúa resultados de exámenes, identifica puntos débiles y
recomienda qué temas repasar.

Uso:
  python3 scripts/analizador_progreso.py --resultados '{"p1":true,"p2":false,"p3":true}' --temas gm-001,gm-002,gm-003
  python3 scripts/analizador_progreso.py --simular "Grado Superior" --aciertos 7 --fallos 3
  python3 scripts/analizador_progreso.py --historial resultados.json
  python3 scripts/analizador_progreso.py "Grado Medio" --guiado
"""

import json
import math
import sys
import os
import random
from datetime import datetime, date
from dataclasses import dataclass, field


# ─── Cargar temario ───

def cargar_temario(path: str = None) -> dict:
    if path is None:
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "data", "temario.json")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# ─── Modelos ───

@dataclass
class ResultadoTema:
    tema_id: str
    titulo: str
    asignatura: str
    prueba: str
    dificultad: str
    aciertos: int = 0
    fallos: int = 0
    total_preguntas: int = 0
    
    @property
    def ratio_acierto(self) -> float:
        if self.total_preguntas == 0:
            return 0.0
        return round(self.aciertos / self.total_preguntas, 2)
    
    @property
    def nivel(self) -> str:
        r = self.ratio_acierto
        if r >= 0.9:
            return "dominado"
        elif r >= 0.7:
            return "sólido"
        elif r >= 0.5:
            return "en_progreso"
        elif r >= 0.3:
            return "débil"
        else:
            return "crítico"


@dataclass
class AnalisisProgreso:
    prueba: str
    total_temas: int
    temas_evaluados: int
    temas_sin_evaluar: list[str]
    resultados: list[ResultadoTema]
    fecha_analisis: str = field(default_factory=lambda: date.today().isoformat())
    
    @property
    def global_ratio(self) -> float:
        total_a = sum(r.aciertos for r in self.resultados)
        total_p = sum(r.total_preguntas for r in self.resultados)
        return round(total_a / total_p if total_p > 0 else 0.0, 2)
    
    @property
    def temas_criticos(self) -> list[ResultadoTema]:
        return [r for r in self.resultados if r.nivel in ("crítico", "débil")]
    
    @property
    def temas_dominados(self) -> list[ResultadoTema]:
        return [r for r in self.resultados if r.nivel == "dominado"]
    
    def recomendar_estudio(self) -> list[dict]:
        """Genera recomendaciones de estudio ordenadas por prioridad."""
        prioridad = {"crítico": 0, "débil": 1, "en_progreso": 2, "sólido": 3, "dominado": 4}
        ordenados = sorted(self.resultados, key=lambda r: (prioridad.get(r.nivel, 5), r.ratio_acierto))
        
        recomendaciones = []
        for r in ordenados:
            if r.nivel in ("crítico", "débil"):
                recomendaciones.append({
                    "tema": r.titulo,
                    "asignatura": r.asignatura,
                    "nivel": r.nivel,
                    "ratio": r.ratio_acierto,
                    "accion": "Repasar desde cero + practicar ejercicios"
                })
            elif r.nivel == "en_progreso":
                recomendaciones.append({
                    "tema": r.titulo,
                    "asignatura": r.asignatura,
                    "nivel": r.nivel,
                    "ratio": r.ratio_acierto,
                    "accion": "Practicar más ejercicios y repasar dudas"
                })
        
        return recomendaciones


# ─── Funciones de análisis ───

def analizar_examen(respuestas: list[bool], temas_usados: list[dict]) -> AnalisisProgreso:
    """Analiza las respuestas de un examen y genera el progreso."""
    resultados_temas = {}
    
    for i, tema in enumerate(temas_usados):
        tid = tema["id"]
        if tid not in resultados_temas:
            resultados_temas[tid] = ResultadoTema(
                tema_id=tid,
                titulo=tema["titulo"],
                asignatura=tema["asignatura"],
                prueba=tema["prueba"],
                dificultad=tema["dificultad"]
            )
        
        rt = resultados_temas[tid]
        rt.total_preguntas += 1
        if i < len(respuestas) and respuestas[i]:
            rt.aciertos += 1
        else:
            rt.fallos += 1
    
    # Temas del temario completo para saber cuáles no se han evaluado
    todos_temas = {t["id"]: t["titulo"] for t in temas_usados}
    evaluados = set(resultados_temas.keys())
    sin_evaluar = [t for tid, t in todos_temas.items() if tid not in evaluados]
    
    # Determinar prueba
    pruebas = set(r.prueba for r in resultados_temas.values())
    prueba_str = ", ".join(sorted(pruebas))
    
    return AnalisisProgreso(
        prueba=prueba_str or "General",
        total_temas=len(todos_temas),
        temas_evaluados=len(resultados_temas),
        temas_sin_evaluar=sin_evaluar,
        resultados=list(resultados_temas.values())
    )


def simular_resultados(temas: list[dict], aciertos: int, fallos: int) -> list[bool]:
    """Simula un patrón de respuestas para demostración."""
    total = aciertos + fallos
    respuestas = [True] * aciertos + [False] * fallos
    random.shuffle(respuestas)
    return respuestas[:len(temas)]


# ─── Mostrar resultados ───

def mostrar_analisis(analisis: AnalisisProgreso, modo: str = "texto") -> None:
    if modo == "json":
        output = {
            "analisis": {
                "prueba": analisis.prueba,
                "fecha": analisis.fecha_analisis,
                "global_ratio": analisis.global_ratio,
                "total_temas": analisis.total_temas,
                "temas_evaluados": analisis.temas_evaluados,
                "temas_sin_evaluar": analisis.temas_sin_evaluar,
                "resultados": [
                    {
                        "tema": r.titulo,
                        "asignatura": r.asignatura,
                        "aciertos": r.aciertos,
                        "fallos": r.fallos,
                        "ratio": r.ratio_acierto,
                        "nivel": r.nivel
                    }
                    for r in analisis.resultados
                ],
                "recomendaciones": analisis.recomendar_estudio(),
                "resumen": {
                    "temas_dominados": len(analisis.temas_dominados),
                    "temas_criticos": len(analisis.temas_criticos),
                    "estado_general": "bueno" if analisis.global_ratio >= 0.7 else ("regular" if analisis.global_ratio >= 0.5 else "necesita_mejorar")
                }
            }
        }
        print(json.dumps(output, ensure_ascii=False, indent=2))
        return
    
    # Modo texto
    print(f"\n📊 ANÁLISIS DE PROGRESO — {analisis.prueba}")
    print(f"   📅 {analisis.fecha_analisis}")
    print()
    
    # Indicador global
    ratio = analisis.global_ratio
    barra = "█" * int(ratio * 20) + "░" * (20 - int(ratio * 20))
    estado = "🟢" if ratio >= 0.7 else ("🟡" if ratio >= 0.5 else "🔴")
    print(f"  {estado} Global: {barra} {int(ratio*100)}%")
    print(f"  📚 Temas evaluados: {analisis.temas_evaluados}/{analisis.total_temas}")
    print()
    
    # Resultados por tema
    print(f"  ─── Resultados por tema ───")
    nivel_emoji = {
        "dominado": "🟢",
        "sólido": "🔵",
        "en_progreso": "🟡",
        "débil": "🟠",
        "crítico": "🔴"
    }
    
    # Ordenar de peor a mejor
    prioridad = {"crítico": 0, "débil": 1, "en_progreso": 2, "sólido": 3, "dominado": 4}
    ordenados = sorted(analisis.resultados, key=lambda r: (prioridad.get(r.nivel, 5), r.ratio_acierto))
    
    for r in ordenados:
        emoji = nivel_emoji.get(r.nivel, "⚪")
        barrita = "█" * int(r.ratio_acierto * 10) + "░" * (10 - int(r.ratio_acierto * 10))
        print(f"  {emoji} {r.asignatura} — {r.titulo}")
        print(f"      {barrita} {int(r.ratio_acierto*100)}% ({r.aciertos}/{r.total_preguntas}) — {r.nivel}")
    
    print()
    
    # Temas sin evaluar
    if analisis.temas_sin_evaluar:
        print(f"  ⬜ Temas sin evaluar: {len(analisis.temas_sin_evaluar)}")
        for t in analisis.temas_sin_evaluar[:5]:
            print(f"      · {t}")
        if len(analisis.temas_sin_evaluar) > 5:
            print(f"      ... y {len(analisis.temas_sin_evaluar) - 5} más")
        print()
    
    # Recomendaciones
    recomendaciones = analisis.recomendar_estudio()
    if recomendaciones:
        print(f"  ─── Recomendaciones de estudio ───")
        for i, rec in enumerate(recomendaciones[:5], 1):
            print(f"  {i}. 🔴 {rec['asignatura']}: {rec['tema']} ({rec['nivel']})")
            print(f"     ▶ {rec['accion']}")
        print()
    
    # Resumen visual
    dominados = len(analisis.temas_dominados)
    criticos = len(analisis.temas_criticos)
    print(f"  📊 Resumen: {dominados} temas dominados · {criticos} temas críticos")
    
    if ratio >= 0.7:
        print(f"  🎉 ¡Buen trabajo! Sigue así.")
    elif ratio >= 0.5:
        print(f"  💪 Vas bien, pero necesitas reforzar algunos temas.")
    else:
        print(f"  🎯 Toca ponerse las pilas. Céntrate en los temas críticos primero.")


# ─── CLI ───

def guardar_historial(analisis: AnalisisProgreso, filepath: str = "historial.json") -> None:
    """Guarda un análisis en el historial."""
    datos = []
    if os.path.exists(filepath):
        with open(filepath, "r") as f:
            datos = json.load(f)
    
    datos.append({
        "fecha": analisis.fecha_analisis,
        "prueba": analisis.prueba,
        "global_ratio": analisis.global_ratio,
        "temas_evaluados": analisis.temas_evaluados,
        "resultados": [r.__dict__ for r in analisis.resultados]
    })
    
    with open(filepath, "w") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)


def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description="AccesoPro - Analizador de Progreso",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  python3 analizador_progreso.py --simular "Grado Superior" --aciertos 7 --fallos 3
  python3 analizador_progreso.py --resultados '{"p1":true,"p2":false}' --temas gm-001,gm-002
  python3 analizador_progreso.py --historial resultados_anteriores.json
  python3 analizador_progreso.py "Grado Medio" --guiado
        """
    )
    parser.add_argument("consulta", nargs="?", default=None, help="Prueba a analizar")
    parser.add_argument("--simular", "-s", type=str, default=None, help="Simular resultados para una prueba")
    parser.add_argument("--aciertos", type=int, default=0, help="Número de aciertos (simulación)")
    parser.add_argument("--fallos", type=int, default=0, help="Número de fallos (simulación)")
    parser.add_argument("--resultados", "-r", type=str, default=None, help="JSON con resultados {p1:bool,p2:bool,...}")
    parser.add_argument("--temas", "-t", type=str, default=None, help="IDs de temas separados por coma")
    parser.add_argument("--historial", type=str, default=None, help="Archivo JSON con historial previo")
    parser.add_argument("--guiado", action="store_true", help="Modo interactivo guiado")
    parser.add_argument("--guardar", type=str, default=None, help="Guardar análisis en archivo")
    parser.add_argument("--json", action="store_true", help="Salida JSON")
    
    args = parser.parse_args()
    
    data = cargar_temario()
    temas = data["temas"]
    
    analisis = None
    
    if args.historial:
        # Cargar historial y resumir
        if os.path.exists(args.historial):
            with open(args.historial, "r") as f:
                historial = json.load(f)
            
            if not historial:
                print(json.dumps({"error": "Historial vacío"}, ensure_ascii=False))
                sys.exit(0)
            
            # Último análisis
            ultimo = historial[-1]
            if args.json:
                print(json.dumps({"historial": historial}, ensure_ascii=False, indent=2))
            else:
                print(f"\n📚 HISTORIAL DE PROGRESO")
                print(f"   Total registros: {len(historial)}")
                print()
                for h in historial:
                    estado = "🟢" if h["global_ratio"] >= 0.7 else ("🟡" if h["global_ratio"] >= 0.5 else "🔴")
                    print(f"  {estado} {h['fecha']} — {h['prueba']}: {int(h['global_ratio']*100)}% ({h['temas_evaluados']} temas)")
            return
        else:
            print(json.dumps({"error": f"Archivo {args.historial} no encontrado"}, ensure_ascii=False))
            sys.exit(0)
    
    elif args.resultados:
        # Resultados desde JSON
        try:
            resp_dict = json.loads(args.resultados)
            respuestas = list(resp_dict.values())
        except json.JSONDecodeError:
            print(json.dumps({"error": "JSON de resultados inválido"}, ensure_ascii=False))
            sys.exit(0)
        
        # IDs de temas
        if args.temas:
            tema_ids = [t.strip() for t in args.temas.split(",")]
            temas_usados = [t for t in temas if t["id"] in tema_ids]
        else:
            temas_usados = temas[:len(respuestas)]
        
        analisis = analizar_examen(respuestas, temas_usados)
    
    elif args.simular:
        # Simulación (útil para demo)
        prueba = args.simular
        temas_filtrados = [t for t in temas if prueba.lower() in t["prueba"].lower()]
        if not temas_filtrados:
            temas_filtrados = temas
        
        # Limitar al número de preguntas
        num_preguntas = args.aciertos + args.fallos
        temas_usados = temas_filtrados[:min(num_preguntas, len(temas_filtrados))]
        
        respuestas = [True] * args.aciertos + [False] * args.fallos
        random.shuffle(respuestas)
        # Ajustar longitud
        respuestas = respuestas[:len(temas_usados)]
        
        analisis = analizar_examen(respuestas, temas_usados)
    
    elif args.consulta:
        # Análisis guiado de una prueba completa (simula)
        prueba = args.consulta
        temas_filtrados = [t for t in temas if prueba.lower() in t["prueba"].lower()]
        if not temas_filtrados:
            temas_filtrados = temas
        
        num_temas = min(len(temas_filtrados), 8)
        temas_usados = temas_filtrados[:num_temas]
        
        # Pedir resultados
        if args.guiado:
            print(f"\n📝 EVALUACIÓN DE TEMAS — {prueba}")
            print(f"   Responde por cada tema si lo dominas (s/n):\n")
            
            respuestas = []
            for t in temas_usados:
                while True:
                    r = input(f"  ¿{t['titulo']}? (s/n): ").strip().lower()
                    if r in ("s", "n", "si", "no"):
                        respuestas.append(r in ("s", "si"))
                        break
                    print("  Responde s o n")
            
            analisis = analizar_examen(respuestas, temas_usados)
        else:
            # Simulación automática
            respuestas = simular_resultados(temas_usados, max(3, num_temas // 2), max(1, num_temas // 3))
            analisis = analizar_examen(respuestas, temas_usados)
    
    else:
        # Sin args: demo con Grado Medio
        temas_filtrados = [t for t in temas if "Grado Medio" in t["prueba"]]
        temas_usados = temas_filtrados[:6]
        respuestas = [True, True, False, True, False, False]
        analisis = analizar_examen(respuestas, temas_usados)
    
    if not analisis:
        print(json.dumps({"error": "No se pudo generar el análisis"}, ensure_ascii=False))
        sys.exit(0)
    
    # Guardar si se pidió
    if args.guardar:
        guardar_historial(analisis, args.guardar)
    
    mostrar_analisis(analisis, modo="json" if args.json else "texto")


if __name__ == "__main__":
    main()