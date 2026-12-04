---
description: Mejora visual de una pantalla concreta con ui-designer y ux-reviewer, sin cambiar su lógica.
argument-hint: <ruta o nombre de la pantalla>
---

Pantalla a pulir: $ARGUMENTS

1. **qa-tester**: toma capturas actuales en 390×844 y 1440×900, claro y oscuro.
2. **ui-designer**: carga la skill frontend-design si está disponible, analiza las capturas frente a docs/04-diseno.md y propone 5-10 mejoras concretas (jerarquía, espaciado, color, tipografía, estados vacíos, microinteracciones). Muéstramelas y espera aprobación.
3. **ui-designer**: aplica las mejoras aprobadas sin tocar la lógica de datos.
4. **ux-reviewer**: revisa textos y accesibilidad.
5. **qa-tester**: capturas nuevas "antes / después" y ejecución de las pruebas E2E de esa pantalla.
