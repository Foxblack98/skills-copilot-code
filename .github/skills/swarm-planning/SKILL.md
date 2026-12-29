---
name: swarm-planning
description: Produce planes de ejecución técnicos, verificables y seguros para tareas complejas de ingeniería de software.
---

# Planificación Swarm

Usa esta habilidad antes de implementar una solicitud que tenga varias decisiones, archivos o fases. Su propósito es reducir la ambigüedad sin bloquear trabajo sencillo.

## Cuando activarse

- Solicitudes con alcance medio o alto.
- Cambios que afectan varias partes del repositorio.
- Migraciones, refactors, correcciones difíciles o requisitos poco definidos.
- Trabajo donde una planificación incorrecta tendría retrabajo costoso.

No uses esta habilidad como reemplazo de la implementación para tareas pequeñas y mecánicas.

## Límites

- Nunca inventes requisitos, APIs, comandos o resultados.
- Conserva el alcance solicitado; no agregues mejoras no relacionadas.
- No declares una tarea terminada sin una verificación observable.
- No uses subagentes como sustituto de una lectura continua si el flujo es uno solo.
- Distingue claramente hechos establecidos, suposiciones y decisiones pendientes.
- Prioriza el camino más pequeño que pueda cumplir los requisitos.

## Proceso de planificación

### 1. Delimitar el objetivo

Resume la solicitud en una sola línea y registra:

- Resultado observable esperado.
- Requisitos explícitos.
- Usuarios o sistemas afectados.
- Restricciones conocidas.
- Qué queda fuera de alcance.

### 2. Revisar el contexto

Inspecciona primero la documentación e instrucciones locales del repositorio. Después identifica:

- Punto de entrada y flujo actual.
- Archivos y superficies que podrían cambiar.
- Convenciones de nombres, pruebas y estilo.
- Dependencias existentes.
- Estado sucio o cambios ajenos que deban preservarse.

### 3. Analizar riesgos

Antes de diseñar el plan, clasifica las incertidumbres:

- **Bloqueante:** impide elegir una implementación segura.
- **Importante:** puede cambiar el diseño, pero no impide explorar.
- **Mitigable:** puede resolverse durante la implementación con una verificación.

Haz preguntas solo por bloqueantes o decisiones que alteren significativamente el enfoque.

### 4. Diseñar las tareas

Construye una secuencia con dependencias reales:

1. Descubrimiento y lectura del contexto.
2. Cambios mínimos de la infraestructura o modelo.
3. Implementación del comportamiento principal.
4. Integración de superficies dependientes.
5. Pruebas focalizadas.
6. Validación final y revisión de cambios.

Cada tarea debe incluir:

- Resultado concreto.
- Archivos o componentes afectados.
- Dependencias previas.
- Verificación medible.

### 5. Definir aceptación

Los criterios deben permitir decidir si el trabajo terminó sin interpretación libre. Incluyen:

- Comportamiento observable.
- Archivos creados o modificados.
- Pruebas existentes o nuevas que pasan.
- Errores conocidos que quedan fuera de alcance.
- Estado final del repositorio o commit esperado.

## Modos de ejecución

Selecciona un modo según la complejidad y el riesgo de la tarea.

### Modo 1: un solo LLM

Usa este modo como fallback o para trabajo acotado:

- Asume los roles de planificación, implementación y revisión.
- Aplica reglas mecánicas y estructura el trabajo rápidamente.
- Conserva el mismo contexto entre diseño y ejecución.
- Es apropiado cuando el costo de coordinación supera el beneficio de aislar contexto.

Limitación principal: puede conservar y reforzar los sesgos y supuestos del plan original. No lo uses para cuestionar premisas críticas sin una revisión independiente.

### Modo 2: habilidades o subagentes aislados

Usa este modo para tareas complejas o de alto impacto:

- Asigna a cada unidad un contexto delimitado y una responsabilidad concreta.
- Entrega al revisor el plan final como entrada fría, sin el razonamiento que lo justificó.
- Permite que el revisor detecte puntos ciegos arquitectónicos y cuestione supuestos.
- Es apropiado para diseño de sistemas, migraciones, seguridad y cambios con retrabajo costoso.

Limitaciones principales: añade latencia y consumo de tokens por cada llamada adicional. No lances agentes para tareas donde una lectura continua sea suficiente.

### Criterio de selección

- Elige **Modo 1** si la tarea es reversible, pequeña y presenta baja incertidumbre.
- Elige **Modo 2** si la arquitectura tiene incertidumbre alta, la corrección es difícil de revertir o el plan necesita desafío independiente.
- Cuando no haya certeza suficiente, comienza con el Modo 1 para acotar el problema y escala al Modo 2 solo si aparece una decisión crítica.

## Formato obligatorio

```text
## Objetivo

<resultado exacto esperado>

## Alcance

- Incluye:
- Excluye:

## Contexto relevante

- ...

## Supuestos y riesgos

- Supuesto: ...
- Riesgo bloqueante: ...
- Riesgo mitigable: ...

## Decisiones pendientes

- Ninguna.

## Plan

1. **<nombre de tarea>**
   - Resultado:
   - Archivos/superficies:
   - Depende de:
   - Verificación:

## Criterios de aceptación

- [ ] ...
- [ ] ...

## Validación final

- Comando o comprobación:
- Resultado esperado:
```
