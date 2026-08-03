# Simulador de Examen — Documentación

## Descripción

Genera exámenes completos a partir del temario de AccesoPro, combinando preguntas tipo test con corrección automática. Ofrece tres modos de uso: simulación (ver las preguntas), interactivo (responder paso a paso) y corrección programática (vía JSON).

## Cómo funciona

1. Se seleccionan los temas según la prueba, asignatura o consulta del usuario.
2. Se generan preguntas tipo test variadas usando el motor del skill `generador-preguntas-test`.
3. Se asigna un tiempo límite estimado (90s por pregunta).
4. El usuario puede responder y obtener corrección automática con nota.

## Uso

### Desde terminal

```bash
# Examen de una prueba específica
python3 scripts/simulador_examen.py "Grado Superior"

# Examen con número de preguntas
python3 scripts/simulador_examen.py --prueba "Universidad" --n 8

# Examen variado (todas las pruebas)
python3 scripts/simulador_examen.py --variado --n 15

# Modo interactivo (responde paso a paso)
python3 scripts/simulador_examen.py --interactivo

# Salida JSON con corrección
python3 scripts/simulador_examen.py "Grado Medio" --n 3 --json --respuestas "1,0,2"
```

### Parámetros

| Argumento | Alias | Default | Descripción |
|-----------|-------|---------|-------------|
| `consulta` | (posicional) | — | Prueba objetivo (Grado Medio/Superior/Universidad) |
| `--prueba` | `-p` | None | Filtrar por tipo de prueba |
| `--asignatura` | `-a` | None | Filtrar por asignatura |
| `--n` | `--num-preguntas` | 10 | Número de preguntas (máx: 25) |
| `--variado` | | False | Mezcla temas de todas las pruebas |
| `--interactivo` | | False | Modo paso a paso con corrección inmediata |
| `--json` | | False | Salida JSON |
| `--respuestas` | | None | Respuestas como string de índices (ej: `"0,2,1,3"`) |

### Corrección de respuestas

Las respuestas se proporcionan como **índices de opción** (0 = a, 1 = b, 2 = c, 3 = d) separados por comas:

```bash
# 5 preguntas: a=0, c=2, b=1, d=3, a=0
python3 scripts/simulador_examen.py "Grado Medio" --n 5 --json --respuestas "0,2,1,3,0"
```

## Características

- ✅ Tiempo límite automático (90s por pregunta)
- ✅ Corrección con nota sobre 10
- ✅ Desglose detalle por pregunta
- ✅ Modo interactivo para práctica guiada
- ✅ Exámenes variados mezclando pruebas
- ✅ Soporte JSON para integración

## Limitaciones

- Solo preguntas tipo test (rellenar palabra clave).
- No hay selección manual de temas concretos.
- El tiempo límite es estimado, no forzado.

## Mejoras futuras

- Temporizador real con alerta al terminar.
- Histórico de notas por usuario.
- Preguntas de desarrollo con corrección semántica.
- Dificultad progresiva según aciertos.