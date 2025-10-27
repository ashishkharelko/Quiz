# Run Syntax :
# python manage.py import_questions sample_kbc_questions.csv

# kbc_quiz/management/commands/import_questions.py
# python manage.py import_questions c:\users\ashish\Downloads\sample_kbc_questions_5000.csv

import csv
from django.core.management.base import BaseCommand
from quiz.models import Question

class Command(BaseCommand):
    help = 'Import KBC questions from a CSV file'

    def add_arguments(self, parser):
        parser.add_argument('csv_file', type=str, help='Path to the CSV file')

    def handle(self, *args, **kwargs):
        csv_file = kwargs['csv_file']

        with open(csv_file, newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            count = 0
            for row in reader:
                Question.objects.create(
                    question_text=row['question_text'],
                    option_a=row['option_a'],
                    option_b=row['option_b'],
                    option_c=row['option_c'],
                    option_d=row['option_d'],
                    correct_option=row['correct_option'],
                    difficulty=int(row['difficulty'])
                )
                count += 1
            self.stdout.write(self.style.SUCCESS(f'Successfully imported {count} questions!'))
