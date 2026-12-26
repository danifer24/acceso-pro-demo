# 🎓 AccesoPro — Asistente de IA para Pruebas de Acceso

Sistema agéntico modular construido sobre **OpenClaw** bajo el patrón **Agent Skills**, diseñado para una academia de preparación de pruebas de acceso (Grado Medio, Grado Superior y Universidad +25/+45).

Combina orquestación conversacional en lenguaje natural con herramientas deterministas en **Python 3 puro** (sin dependencias externas) sobre una base de conocimiento de 35 temas.

---

## ⚡ Capacidades Operativas (6 Skills)

### 1. 🔍 Buscador de Temario (`buscador-temario-bm25`)
Indexa los 35 temas del temario mediante el algoritmo **Okapi BM25 implementado desde cero** en Python estándar. Devuelve los temas más relevantes ordenados por puntuación junto con fragmentos contextuales y su asignatura.
> *Ejemplo:* El alumno consulta *"ecuaciones de segundo grado"* y obtiene los temas ordenados por relevancia real.

### 2. 🧪 Generador de Preguntas (`generador-preguntas-test`)
Genera ejercicios tipo *fill-the-blank* con 4 opciones a partir del contenido del temario. Los distractores (opciones incorrectas) se extraen del mismo dominio temático para mantener coherencia y evitar respuestas descartables por absurdo.
> *Ejemplo:* Solicitar 5 preguntas de Historia genera un test listo para practicar anclado al temario.

### 3. 📝 Simulador de Examen (`simulador-examen`)
Prueba interactiva cronometrada con selección aleatoria de preguntas del temario. Al finalizar dentro del tiempo límite, calcula la nota y entrega la corrección explicada pregunta por pregunta.
> *Ejemplo:* Simulacro de Grado Superior de 10 preguntas con control de tiempo y feedback final.

### 4. 📅 Planificador de Estudio (`planificador-estudio`)
Calcula un calendario personalizado que equilibra teoría, práctica y repasos en función de los días restantes hasta el examen y las horas diarias disponibles del alumno.
> *Ejemplo:* Con 30 días y 2 horas/día, devuelve una planificación estructurada semana a semana.

### 5. 📊 Analizador de Progreso (`analizador-progreso`)
Evalúa el histórico de aciertos y fallos por tema, clasifica cada bloque según su estado (*crítico*, *necesita refuerzo*, *dominado*) y prioriza qué repasar primero.
> *Ejemplo:* A partir de los resultados de varios tests, identifica los 3 temas críticos a reforzar.

### 6. 📚 Generador de Resúmenes (`generador-resumenes`)
Extrae ideas principales, conceptos clave, fórmulas y palabras clave de cualquier tema en **6 formatos de salida** distintos (completo, esquema, fichas de estudio, solo conceptos, etc.), validados mediante checklist.

---

## 🏗️ Arquitectura del Sistema

El proyecto separa la **capa de control y personalidad del agente** (workspace de OpenClaw) de la **capa de ejecución determinista** (scripts autocontenidos en Python):

```text
workspace-acceso-universidad/
├── data/
│   └── temario.json                  # Base de conocimiento (35 temas: GM, GS, Univ. +25/+45)
├── skills/                           # 6 capacidades autocontenidas
│   ├── buscador-temario-bm25/
│   │   ├── SKILL.md                  # Disparadores de intención y workflow
│   │   ├── docs.md                   # Documentación técnica
│   │   ├── scripts/
│   │   │   └── buscador_temario.py   # Implementación Okapi BM25 sin dependencias
│   │   └── references/
│   │       └── checklist.md          # Checklist de validación de salida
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
├── AGENTS.md                         # Reglas de orquestación y uso de skills
├── SOUL.md                           # Personalidad y tono pedagógico del agente
├── IDENTITY.md                       # Identidad del asistente
├── TOOLS.md                          # Registro de herramientas del workspace
├── HEARTBEAT.md                      # Seguimiento proactivo
├── USER.md                           # Perfil y contexto del alumno
└── README.md
