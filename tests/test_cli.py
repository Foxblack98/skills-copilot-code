import tempfile
import unittest
from pathlib import Path

from skillforge.cli import build_plan, plan_markdown, validate_repository


class SkillForgeTests(unittest.TestCase):
    def test_valid_skill_passes_validation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            skill = root / ".github" / "skills" / "example-skill"
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text(
                "---\n"
                "name: example-skill\n"
                "description: Una descripción suficientemente larga para esta skill de prueba.\n"
                "---\n"
                "\n"
                "# Example Skill\n",
                encoding="utf-8",
            )
            self.assertEqual(validate_repository(root), [])

    def test_folder_name_must_match_skill_name(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            skill = root / ".github" / "skills" / "wrong-folder"
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text(
                "---\n"
                "name: different-name\n"
                "description: Una descripción suficientemente larga para esta skill de prueba.\n"
                "---\n",
                encoding="utf-8",
            )
            errors = validate_repository(root)
            self.assertTrue(any("coincidir" in error for error in errors))

    def test_plan_contains_acceptance_criteria(self):
        plan = build_plan("Implementar login", "", "", "isolated")
        markdown = plan_markdown(plan)
        self.assertIn("## Objetivo", markdown)
        self.assertIn("Implementar login", markdown)
        self.assertIn("## Criterios de aceptación", markdown)


if __name__ == "__main__":
    unittest.main()
