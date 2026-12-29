# skills-copilot-code

Herramienta CLI única para crear, validar y planificar Agent Skills de GitHub Copilot.

## Instalación

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e .
```

## Uso

### Validar las skills

```bash
skillforge validate
```

### Crear una skill

```bash
skillforge init example-skill --description "Describe qué hace esta skill"
```

### Crear un plan

```bash
skillforge plan "Añadir autenticación" --scope "API y pruebas" --exclude "UI"
```

El plan se puede exportar como JSON:

```bash
skillforge plan "Añadir autenticación" --json
```

## Habilidades incluidas

- **swarm-planning**: convierte solicitudes complejas en planes técnicos con alcance, riesgos, dependencias y criterios de aceptación.

## Estructura

```text
src/skillforge/       Implementación de la CLI
tests/                Pruebas de la herramienta
.github/skills/       Skills cargables por Copilot
schema/               Esquemas JSON de los formatos
```
