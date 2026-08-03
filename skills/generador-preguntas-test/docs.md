# Generador de Preguntas Test — Documentación

## Descripción

Genera preguntas tipo test con 4 opciones a partir del contenido real del temario de AccesoPro. El sistema analiza el contenido del tema seleccionado, extrae frases clave y convierte cada una en una pregunta de opción múltiple donde se oculta un concepto importante.

## Cómo funciona

1. El usuario proporciona una consulta o un ID de tema.
2. Si es una consulta, se usa el buscador BM25 (skill `buscador-temario-bm25`) para encontrar el tema más relevante.
3. Se extraen frases del contenido del tema.
4. Por cada frase, se oculta una palabra clave y se generan 3 alternativas falsas a partir de otros temas del temario.
5. Se muestran las preguntas con opciones y la respuesta correcta marcada.

## Uso

### Desde terminal

```bash
# Por consulta (usa BM25 para encontrar el tema)
python3 scripts/generador_preguntas.py "fracciones" --cantidad 3

# Por ID de tema directamente
python3 scripts/generador_preguntas.py --tema-id gm-001

# Filtrar por asignatura
python3 scripts/generador_preguntas.py "matemáticas" --asignatura "Matemáticas"

# Salida JSON
python3 scripts/generador_preguntas.py "historia" --json
```

### Parámetros

| Argumento | Alias | Default | Descripción |
|-----------|-------|---------|-------------|
| `consulta` | (posicional) | — | Tema sobre el que generar preguntas |
| `--tema-id` | | None | ID exacto del tema (ej: "gs-003") |
| `--cantidad` | `-n` | 3 | Número de preguntas a generar |
| `--asignatura` | `-a` | None | Filtrar por asignatura |
| `--prueba` | `-p` | None | Filtrar por tipo de prueba |
| `--json` | | False | Salida JSON en lugar de texto |

## Limitaciones

- Las alternativas se generan automáticamente desde otros temas, pueden ser demasiado obvias o largas.
- No hay control de dificultad de las preguntas.
- Las preguntas se basan en palabras clave literales, no en comprensión.

## Mejoras futuras

- Generar preguntas de comprensión (no solo de rellenar palabra).
- Control de dificultad progresivo.
- Preguntas de verdadero/falso y desarrollo.
- Integración con LLM para preguntas más sofisticadas.