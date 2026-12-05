import json
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from questions.models import Question


class Command(BaseCommand):
    help = "Load the included 100-question English grammar bank into the database."

    @transaction.atomic
    def handle(self, *args, **options):
        data_path = Path(__file__).resolve().parents[2] / "data" / "english_grammar_100.json"
        questions = json.loads(data_path.read_text(encoding="utf-8"))
        User = get_user_model()
        author, created = User.objects.get_or_create(
            username="english_grammar_bank",
            defaults={"email": "english-grammar-bank@localhost.invalid"},
        )
        if created:
            author.set_unusable_password()
            author.save(update_fields=["password"])

        added = 0
        for item in questions:
            _, was_created = Question.objects.get_or_create(
                author=author,
                prompt=item["prompt"],
                defaults={
                    "topic": item["topic"],
                    "options": item["options"],
                    "correct_index": item["correct_index"],
                    "difficulty": item.get("difficulty", "medium"),
                },
            )
            added += int(was_created)

        self.stdout.write(self.style.SUCCESS(
            f"Loaded English grammar bank: {added} added, {len(questions) - added} already present."
        ))
