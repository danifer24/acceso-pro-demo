# 🚀 AccesoPro — Producto

---

## 📋 Resumen

Un asistente de inteligencia artificial con **6 capacidades operativas** para una academia de preparación de pruebas de acceso (Grado Medio, Grado Superior y Universidad +25/+45). Está montado sobre **OpenClaw**, una plataforma de agentes de IA.

El asistente entiende el temario completo (35 temas), genera preguntas, examina a los alumnos, organiza el estudio, analiza el progreso y hace resúmenes. Todo el código es Python 3 puro, sin dependencias externas.

---

## 🧠 Capacidades

### 1. 🔍 Buscador de Temario

Indexa los 35 temas del temario usando el algoritmo BM25 (Okapi BM25) implementado desde cero. El alumno escribe lo que necesita y obtiene los temas más relevantes ordenados por puntuación, con fragmentos del contenido y la asignatura a la que pertenecen.

> *Ejemplo: el alumno escribe "ecuaciones de segundo grado" y el sistema devuelve los temas relacionados ordenados por relevancia.*

---

### 2. 🧪 Generador de Preguntas

Genera preguntas tipo fill-the-blank con 4 opciones a partir del contenido real del temario. Las opciones incorrectas se extraen del mismo temario, lo que mantiene la coherencia temática y evita distracciones absurdas.

> *Ejemplo: el alumno pide 5 preguntas de Historia y recibe ejercicios listos para practicar.*

---

### 3. 📝 Simulador de Examen

Examen cronometrado con preguntas aleatorias del temario. El alumno responde una a una en modo interactivo y al final recibe su nota con las respuestas corregidas y explicadas.

> *Ejemplo: el alumno inicia un simulacro de Grado Superior con 10 preguntas y completa la prueba con tiempo límite.*

---

### 4. 📅 Planificador de Estudio

Genera un plan personalizado que distribuye teoría, práctica y repasos según los días disponibles y las horas que el alumno pueda dedicar cada día. Ideal para quienes no saben por dónde empezar.

> *Ejemplo: el alumno indica que tiene 30 días y 2 horas diarias, y el sistema le genera un plan semana a semana.*

---

### 5. 📊 Analizador de Progreso

Evalúa los resultados del alumno por tema y le asigna un nivel (crítico, necesita refuerzo, dominado). Genera recomendaciones priorizadas para centrar el estudio donde más falta hace.

> *Ejemplo: el alumno introduce sus aciertos y fallos, y el sistema identifica los 3 temas que debe repasar urgentemente.*

---

### 6. 📚 Generador de Resúmenes

Extrae las ideas principales, conceptos clave, fórmulas y palabras clave de cualquier tema. Soporta 6 formatos de salida (completo, esquema, fichas, solo conceptos, etc.).

> *Ejemplo: el alumno pide un resumen en formato esquema de todo el temario de Historia y lo obtiene en segundos.*

---

## 🏗️ Arquitectura

```
workspace-acceso-universidad/
├── data/
│   └── temario.json              ← 35 temas (Grado Medio, Superior, Universidad)
├── skills/                        ← 6 capacidades autocontenidas
│   ├── buscador-temario-bm25/
│   │   ├── SKILL.md              ← Disparadores y workflow
│   │   ├── docs.md               ← Documentación técnica
│   │   ├── scripts/
│   │   │   └── buscador_temario.py
│   │   └── references/
│   │       └── checklist.md      ← Validación de resultado
│   ├── generador-preguntas-test/
│   │   ├── SKILL.md
│   │   ├── docs.md
│   │   ├── scripts/
│   │   │   └── generador_preguntas.py
│   │   └── references/checklist.md
│   ├── simulador-examen/
│   ├── planificador-estudio/
│   ├── analizador-progreso/
│   └── generador-resumenes/
├── SOUL.md                        ← Personalidad del agente
├── USER.md                        ← Perfil del usuario (alumno)
├── TOOLS.md                       ← Herramientas del workspace
├── AGENTS.md                      ← Rol del agente
└── README.md
```

Cada capacidad es un módulo independiente con su propio script, documentación y checklist de validación. La plataforma OpenClaw gestiona los disparadores en lenguaje natural y la ejecución de cada skill.

---

> **AccesoPro** — Asistente de IA para pruebas de acceso. Python puro, sin dependencias, listo para funcionar.