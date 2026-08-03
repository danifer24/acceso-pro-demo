# Planificador de Estudio — Documentación

## Descripción

Genera planes de estudio personalizados a partir del temario de AccesoPro. Distribuye los temas disponibles en bloques de 45 minutos, alternando teoría y práctica, con sesiones de repaso incorporadas.

## Cómo funciona

1. Se determina la prueba objetivo del usuario.
2. Se seleccionan los temas correspondientes.
3. Se crean sesiones de teoría + práctica para cada tema, más repasos cada 3 temas.
4. Se distribuyen en los días disponibles según las horas diarias.
5. Se agrupan por semanas.

## Uso

### Desde terminal

```bash
# Plan básico (30 días, 1.5h/día)
python3 scripts/planificador_estudio.py "Grado Superior"

# Plan con parámetros personalizados
python3 scripts/planificador_estudio.py "Universidad" --dias 30 --horas-diarias 2

# Salida JSON
python3 scripts/planificador_estudio.py "Grado Medio" --json
```

### Parámetros

| Argumento | Alias | Default | Descripción |
|-----------|-------|---------|-------------|
| `consulta` | (posicional) | — | Prueba objetivo |
| `--prueba` | `-p` | None | Tipo de prueba |
| `--dias` | | 30 | Días hasta el examen |
| `--horas-diarias` | | 1.5 | Horas de estudio al día |
| `--json` | | False | Salida JSON |

## Características

- ✅ Distribución inteligente (básico → intermedio → avanzado)
- ✅ Bloques de 45 min (recomendación pedagógica)
- ✅ Alternancia teoría / práctica
- ✅ Repasos integrados cada 3 temas
- ✅ Plan semanal con fechas reales

## Mejoras futuras

- Preguntar asignaturas a priorizar.
- Días libres (no estudiar fines de semana).
- Ritmo personalizado (más/menos intensivo).
- Replanificación dinámica según progreso.