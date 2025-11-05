import json
from pathlib import Path

from django.core.management.base import BaseCommand

from apps.quizzes.models import Chapter, Question


CHAPTERS = [
    ("p-block", "P-Block"),
    ("thermodynamics", "Thermodynamics"),
    ("gaseous-state", "Gaseous State"),
    ("mole-concept", "Mole Concept"),
]


class Command(BaseCommand):
    help = "Load questions from JSON files into the database"

    def handle(self, *args, **options):
        base = Path(__file__).resolve().parents[3] / "quizzes" / "question_bank"
        if not base.exists():
            self.stdout.write(self.style.ERROR(f"question_bank not found: {base}"))
            return

        slug_to_chapter = {}
        for slug, name in CHAPTERS:
            chapter, _ = Chapter.objects.get_or_create(slug=slug, defaults={"name": name})
            slug_to_chapter[slug] = chapter
            self.stdout.write(self.style.SUCCESS(f"Ensured chapter: {slug}"))

        for slug, _ in CHAPTERS:
            chapter = slug_to_chapter[slug]
            file_path = base / f"{slug.replace('-', '_')}.json"
            alt = base / f"{slug}.json"
            path = file_path if file_path.exists() else alt
            if not path.exists():
                self.stdout.write(self.style.WARNING(f"Missing JSON: {path}"))
                continue
            with open(path, "r", encoding="utf-8") as f:
                items = json.load(f)
            created = 0
            for it in items:
                q, made = Question.objects.update_or_create(
                    chapter=chapter,
                    external_id=it.get("external_id"),
                    defaults={
                        "text": it["text"],
                        "options": it["options"],
                        "correct_option_index": it["correct_option_index"],
                        "explanation": it.get("explanation", ""),
                        "difficulty": it["difficulty"],
                        "is_active": True,
                    },
                )
                created += 1 if made else 0
            self.stdout.write(self.style.SUCCESS(f"{slug}: upserted {len(items)} (created {created})"))


