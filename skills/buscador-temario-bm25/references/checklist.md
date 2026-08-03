# Acceptance Checklist — Resultado de búsqueda

Antes de entregar el resultado al usuario, verificar:

- [ ] Los resultados tienen una puntuación de relevancia > 0.
- [ ] El primer resultado es claramente el más afín a la consulta.
- [ ] Si hay varios resultados, están ordenados del más al menos relevante.
- [ ] Cada resultado muestra: título, asignatura, prueba y nivel de dificultad.
- [ ] El contenido mostrado es suficientemente informativo para responder la consulta.
- [ ] Si no hay resultados, se informa amablemente al usuario y se sugiere reformular.
- [ ] Si se aplicaron filtros, el usuario sabe qué filtros se usaron.
- [ ] La respuesta está en un formato legible, no como JSON plano.

## Criterio de aceptación

El resultado se entrega si cumple **todos** los puntos anteriores. Si no, se repite la búsqueda ajustando la consulta o los filtros.