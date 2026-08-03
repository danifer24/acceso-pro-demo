# Acceptance Checklist — Examen generado

Antes de entregar el examen al usuario, verificar:

- [ ] El examen corresponde a la prueba/asignatura solicitada.
- [ ] El número de preguntas es el solicitado (o el default si no se especificó).
- [ ] Cada pregunta tiene **4 opciones** y la respuesta correcta está identificada.
- [ ] No hay preguntas duplicadas o demasiado similares entre sí.
- [ ] Las preguntas cubren distintos temas (no todas del mismo tema).
- [ ] Se muestra el tiempo estimado para completar el examen.
- [ ] En modo interactivo: el flujo de respuesta es claro y guiado.
- [ ] En modo corrección: la nota y el desglose son correctos y claros.
- [ ] En modo JSON: la estructura es válida y el campo `respuesta_correcta` está presente en cada pregunta.
- [ ] Si no hay suficientes temas, se informa y se reduce el número de preguntas.

## Criterio de aceptación

El resultado se entrega si cumple **todos** los puntos anteriores. Si en modo interactivo el usuario se salta una pregunta, se registra como `None` y se cuenta como fallo en la corrección.