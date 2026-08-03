# Analizador de Progreso — Documentación

## Descripción

Analiza resultados de exámenes o autoevaluaciones, identifica los puntos débiles del estudiante y genera recomendaciones de estudio priorizadas. Incluye historial para seguimiento temporal del progreso.

## Cómo funciona

1. Se introducen los resultados del estudiante (aciertos/fallos por tema).
2. El sistema calcula el ratio de acierto por tema y asigna un nivel (dominado → crítico).
3. Clasifica los temas de peor a mejor y genera recomendaciones.
4. Si hay historial, compara con resultados anteriores.

## Niveles de dominio

| Nivel | Ratio | Indicador | Acción recomendada |
|-------|-------|-----------|-------------------|
| 🔴 Crítico | < 30% | Muy bajo | Repasar desde cero + ejercicios |
| 🟠 Débil | 30-49% | Bajo | Repasar teoría + mucha práctica |
| 🟡 En progreso | 50-69% | Medio | Practicar más, repasar dudas |
| 🔵 Sólido | 70-89% | Bueno | Mantener con repasos ligeros |
| 🟢 Dominado | ≥ 90% | Excelente | Revisión ocasional |

## Uso

### Desde terminal

```bash
# Simulación rápida
python3 scripts/analizador_progreso.py --simular "Grado Superior" --aciertos 7 --fallos 3

# Resultados precisos (de un examen real)
python3 scripts/analizador_progreso.py --resultados '{"p1":true,"p2":false,"p3":true}' --temas gm-001,gm-002,gm-003

# Modo guiado interactivo
python3 scripts/analizador_progreso.py "Grado Medio" --guiado

# Ver historial guardado
python3 scripts/analizador_progreso.py --historial historial.json

# Guardar análisis para seguimiento
python3 scripts/analizador_progreso.py --simular "Universidad" --aciertos 5 --fallos 5 --guardar historial.json

# Salida JSON
python3 scripts/analizador_progreso.py --simular "Grado Superior" --aciertos 8 --fallos 2 --json
```

### Parámetros

| Argumento | Alias | Default | Descripción |
|-----------|-------|---------|-------------|
| `consulta` | (posicional) | — | Prueba a analizar |
| `--simular` | `-s` | None | Simular resultados para una prueba |
| `--aciertos` | | 0 | Aciertos (simulación) |
| `--fallos` | | 0 | Fallos (simulación) |
| `--resultados` | `-r` | None | JSON con resultados `{"id":bool,...}` |
| `--temas` | `-t` | None | IDs de temas separados por coma |
| `--historial` | | None | Ver historial guardado |
| `--guiado` | | False | Modo interactivo pregunta por pregunta |
| `--guardar` | | None | Guardar en archivo de historial |
| `--json` | | False | Salida JSON |

## Características

- ✅ 5 niveles de dominio con código de colores
- ✅ Recomendaciones de estudio priorizadas
- ✅ Historial para seguimiento temporal
- ✅ Modo guiado interactivo
- ✅ Salida JSON para integración

## Mejoras futuras

- Predicción de nota final según progreso.
- Detección de estancamiento o mejora.
- Comparativa entre pruebas (Grado Medio vs Superior).
- Sugerencias de horario según debilidades detectadas.