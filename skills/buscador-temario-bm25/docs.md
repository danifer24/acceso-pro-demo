# Buscador de Temario BM25 — Documentación

## Descripción

Sistema de búsqueda por relevancia sobre el temario de AccesoPro basado en el algoritmo **Okapi BM25**, el estándar clásico en recuperación de información. No requiere ninguna dependencia externa: implementación pura en Python con `math` y `collections` de la stdlib.

## Arquitectura

```
consulta → tokenización → BM25 scoring → ranking → resultados
                    ↑
            temario.json (35 temas)
```

### BM25

El algoritmo BM25 asigna una puntuación a cada documento según la consulta usando:

- **TF** (term frequency): cuántas veces aparece el término en el documento
- **IDF** (inverse document frequency): qué tan raro es el término en el conjunto total
- **k1, b**: parámetros de saturación y normalización por longitud (valores estándar: 1.5 y 0.75)

## Uso

### Desde terminal

```bash
# Búsqueda simple
python3 scripts/buscador_temario.py "fracciones"

# Con filtros
python3 scripts/buscador_temario.py "guerra civil" --limite 3 --prueba "Universidad"

# Solo una asignatura
python3 scripts/buscador_temario.py "derivadas" --asignatura "Matemáticas"

# Salida JSON (para integrar con otras herramientas)
python3 scripts/buscador_temario.py "verbos" --json
```

### Parámetros

| Argumento | Alias | Default | Descripción |
|-----------|-------|---------|-------------|
| `consulta` | (posicional) | obligatorio | Términos de búsqueda |
| `--limite` | `-l` | 5 | Número máximo de resultados |
| `--prueba` | `-p` | None | Filtrar por prueba (ej: "Grado Superior", "Universidad") |
| `--asignatura` | `-a` | None | Filtrar por asignatura (ej: "Matemáticas", "Historia") |
| `--json` | | False | Salida en JSON en lugar de texto formateado |

### Desde Python (como librería)

```python
from scripts.buscador_temario import BM25, cargar_temario

docs = cargar_temario()
bm25 = BM25()
bm25.fit(docs)

resultados = bm25.search("ecuaciones segundo grado", top_k=3)
for doc, score in resultados:
    print(f"{doc.titulo} — {score:.4f}")
```

## Datos

El temario se encuentra en `data/temario.json` con 35 temas distribuidos:

- **Acceso a Grado Medio**: 4 temas (Lengua, Matemáticas)
- **Acceso a Grado Superior**: 5 temas (Lengua, Matemáticas, Inglés)
- **Acceso a la Universidad (+25/+45)**: 6 temas (Comentario de Texto, Matemáticas, Historia)

Cada tema incluye: id, prueba, asignatura, título, contenido, palabras_clave y dificultad.

## Limitaciones conocidas

- **No hay stemming/lematización**: "fracción" y "fracciones" se tokenizan como palabras distintas.
- **No hay embeddings**: funciona por coincidencia de términos, no por significado semántico.
- **Mock data**: el temario es ilustrativo, no un temario oficial completo.

## Próximos pasos (hoja de ruta)

1. Stemming en español para mejorar recall.
2. Migrar a RAG con embeddings (sentence-transformers + vector store) cuando el volumen lo requiera.
3. Indexación de documentos más largos (temarios completos en PDF).