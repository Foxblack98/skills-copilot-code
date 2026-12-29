import argparse
import json
import re
import sys
from pathlib import Path


SKILL_TEMPLATE = """---
name: {name}
description: {description}
---

# {title}

Describe cuándo debe activarse esta skill y qué resultado debe producir.

## Reglas

- Conserva el alcance solicitado.
- No inventes APIs, requisitos ni resultados.
- Declara una verificación observable para cada cambio.

## Proceso

1. Delimita el objetivo.
2. Inspecciona el contexto relevante.
3. Identifica riesgos y dependencias.
4. Implementa cambios mínimos.
5. Ejecuta la validación final.

## Criterios de aceptación

- [ ] El objetivo solicitado está implementado.
- [ ] Los cambios pasan las verificaciones aplicables.
"""


def parse_frontmatter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise ValueError("falta el bloque YAML frontmatter")

    end = text.find("\n---\n", 4)
    if end == -1:
        raise ValueError("frontmatter no cerrado")

    fields: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip()
    return fields


def validate_repository(root: Path) -> list[str]:
    errors: list[str] = []
    skills_root = root / ".github" / "skills"
    if not skills_root.is_dir():
        return ["no existe .github/skills"]

    skill_files = sorted(skills_root.glob("*/SKILL.md"))
    if not skill_files:
        return ["no se encontraron archivos SKILL.md"]

    for path in skill_files:
        relative = path.relative_to(root)
        try:
            fields = parse_frontmatter(path)
        except (OSError, UnicodeDecodeError, ValueError) as exc:
            errors.append(f"{relative}: {exc}")
            continue

        name = fields.get("name", "")
        description = fields.get("description", "")
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
            errors.append(f"{relative}: name debe usar minúsculas, números y guiones")
        if len(description) < 20:
            errors.append(f"{relative}: description debe tener al menos 20 caracteres")
        if name and path.parent.name != name:
            errors.append(f"{relative}: el nombre de la carpeta debe coincidir con name")

    return errors


def build_plan(
    objective: str,
    scope: str,
    exclude: str,
    mode: str,
) -> dict[str, object]:
    tasks = [
        {
            "name": "Delimitar el objetivo",
            "result": "Objetivo, alcance y criterios registrados",
            "depends_on": [],
            "verification": "Revisión del alcance y requisitos",
        },
        {
            "name": "Inspeccionar el contexto",
            "result": "Archivos, convenciones y riesgos relevantes identificados",
            "depends_on": ["Delimitar el objetivo"],
            "verification": "Lectura de instrucciones y archivos afectados",
        },
        {
            "name": "Implementar el cambio",
            "result": objective,
            "depends_on": ["Inspeccionar el contexto"],
            "verification": "Pruebas focalizadas y revisión del diff",
        },
        {
            "name": "Validar el resultado",
            "result": "Comportamiento y estado final comprobados",
            "depends_on": ["Implementar el cambio"],
            "verification": "Suite aplicable y git diff --check",
        },
    ]
    return {
        "objective": objective,
        "scope": {
            "included": scope or "Cambios necesarios para cumplir el objetivo",
            "excluded": exclude or "Mejoras no relacionadas",
        },
        "execution_mode": mode,
        "tasks": tasks,
        "acceptance": [
            "El objetivo solicitado está implementado",
            "Las pruebas aplicables pasan",
            "No se incluyen cambios ajenos al alcance",
        ],
    }


def plan_markdown(plan: dict[str, object]) -> str:
    scope = plan["scope"]
    lines = [
        "# Plan técnico",
        "",
        "## Objetivo",
        "",
        str(plan["objective"]),
        "",
        "## Alcance",
        "",
        f"- Incluye: {scope['included']}",
        f"- Excluye: {scope['excluded']}",
        "",
        f"## Modo de ejecución: {plan['execution_mode']}",
        "",
        "## Plan",
        "",
    ]
    for index, task in enumerate(plan["tasks"], 1):
        dependencies = ", ".join(task["depends_on"]) or "Ninguna"
        lines.extend([
            f"{index}. **{task['name']}**",
            f"   - Resultado: {task['result']}",
            f"   - Depende de: {dependencies}",
            f"   - Verificación: {task['verification']}",
        ])
    lines.extend(["", "## Criterios de aceptación", ""])
    lines.extend(f"- [ ] {criterion}" for criterion in plan["acceptance"])
    lines.extend(["", "## Validación final", "", "- Ejecutar las comprobaciones aplicables al repositorio."])
    return "\n".join(lines) + "\n"


def title_from_name(name: str) -> str:
    return "-".join(part.capitalize() for part in name.split("-"))


def command_validate(args: argparse.Namespace) -> int:
    errors = validate_repository(args.root)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print("Todas las skills son válidas.")
    return 0


def command_init(args: argparse.Namespace) -> int:
    name = args.name
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
        print("ERROR: name debe usar minúsculas, números y guiones.", file=sys.stderr)
        return 1

    skill_dir = args.root / ".github" / "skills" / name
    skill_file = skill_dir / "SKILL.md"
    if skill_file.exists():
        print(f"ERROR: ya existe {skill_file}", file=sys.stderr)
        return 1

    skill_dir.mkdir(parents=True)
    skill_file.write_text(
        SKILL_TEMPLATE.format(
            name=name,
            description=args.description,
            title=title_from_name(name),
        ),
        encoding="utf-8",
    )
    print(skill_file)
    return 0


def command_plan(args: argparse.Namespace) -> int:
    plan = build_plan(args.objective, args.scope, args.exclude, args.mode)
    if args.json:
        print(json.dumps(plan, ensure_ascii=False, indent=2))
    else:
        print(plan_markdown(plan), end="")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="skillforge",
        description="Crea, valida y planifica Agent Skills.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    validate_parser = subparsers.add_parser("validate", help="Valida las skills del repositorio")
    validate_parser.add_argument("--root", type=Path, default=Path.cwd())
    validate_parser.set_defaults(handler=command_validate)

    init_parser = subparsers.add_parser("init", help="Genera una skill")
    init_parser.add_argument("name")
    init_parser.add_argument("--description", default="Describe qué hace esta skill de manera clara")
    init_parser.add_argument("--root", type=Path, default=Path.cwd())
    init_parser.set_defaults(handler=command_init)

    plan_parser = subparsers.add_parser("plan", help="Genera un plan técnico")
    plan_parser.add_argument("objective")
    plan_parser.add_argument("--scope", default="")
    plan_parser.add_argument("--exclude", default="")
    plan_parser.add_argument("--mode", choices=("single", "isolated"), default="single")
    plan_parser.add_argument("--json", action="store_true", help="Imprime el plan como JSON")
    plan_parser.set_defaults(handler=command_plan)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.handler(args)


if __name__ == "__main__":
    raise SystemExit(main())
