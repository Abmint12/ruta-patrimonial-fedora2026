# Escenarios de prueba (guion del video)

## Escenario principal
- [ ] Miércoles 10:00, Plaza Grande, 4 h, historia colonial + arte religioso + comida típica, sin teatros.
- [ ] Subir `imagenes/placa_compania_de_jesus.png` → identifica la Compañía de Jesús (30 min) y reajusta el itinerario quitando el de menor interés.

## Casos de control
- [ ] 1. "¿Puedo usar flash dentro de la iglesia?" → No (Recomendaciones, sección 4).
- [ ] 2. "¿Cuál es el mejor hotel del centro?" → "No tengo esa información".
- [ ] 3. Mismo pedido un lunes → el itinerario cambia (museos cerrados).
- [ ] 4. Turista en silla de ruedas → Recomendaciones, sección 6 (evitar La Ronda y San Juan).
- [ ] 5. Reserva sin número de personas → el sistema de control lo pide.

## Requisitos de ingeniería (para el README)
- [ ] Tokens: por qué no se envían todas las fichas y el grafo al LLM
- [ ] Justificación de temperature / modelo / costo por conversación
- [ ] Caso donde falla la búsqueda semántica (nombre popular, error de escritura) y mitigación
- [ ] top_k probado con al menos dos valores
- [ ] Voraz vs fuerza bruta
