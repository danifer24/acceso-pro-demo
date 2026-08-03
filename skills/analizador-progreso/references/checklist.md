# Acceptance Checklist — Análisis de progreso

Antes de entregar el análisis al usuario, verificar:

- [ ] Se ha procesado al menos 1 resultado de tema.
- [ ] Cada tema evaluado tiene: aciertos, fallos y ratio de acierto calculado.
- [ ] El ratio global está calculado y visible.
- [ ] Los temas se muestran ordenados de peor a mejor nivel.
- [ ] Hay al menos 1 recomendación si existen temas débiles/críticos.
- [ ] Las recomendaciones incluyen acción concreta ("repasar", "practicar", etc.).
- [ ] Se muestran los temas no evaluados para que el usuario sepa qué falta.
- [ ] En modo JSON: la estructura incluye `resultados`, `recomendaciones` y `resumen`.
- [ ] El `estado_general` del resumen es coherente con el ratio global.
- [ ] Si se guardó historial: se confirma la operación.

## Criterio de aceptación

El resultado se entrega si cumple **todos** los puntos anteriores. Si no hay datos suficientes, se informa al usuario y se sugiere hacer un examen o autoevaluación primero.