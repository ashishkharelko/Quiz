# rows = [row for index, row in enumerate(reader) if index < 20]
import csv
import time
import random
import re
from django.core.management.base import BaseCommand
from duckduckgo_search import DDGS
from django.conf import settings

# Letter ↔ Option mapping
letter_to_option = {
    'A': 'option_a',
    'B': 'option_b',
    'C': 'option_c',
    'D': 'option_d'
}
option_to_letter = {v: k for k, v in letter_to_option.items()}


# Function to search the web using DuckDuckGo and filter exact answers
def search_answer(question):
    with DDGS() as ddgs:
        results = ddgs.text(question, max_results=1)
        time.sleep(2)  # Avoid rate limiting, sleep for 2 seconds
        for r in results:
            answer = r['body']
            
            # Try to extract an exact, concise answer that fits the question's context
            relevant_answer = extract_relevant_answer(answer)
            if relevant_answer:
                return relevant_answer
    return None


def extract_relevant_answer(text):
    # Match dates (4 digits for years, e.g., 1992) or proper nouns (like places or names)
    # We will try to capture specific keywords relevant to the question.
    # Example for "What is the capital of Monaco?" → Extract "Monaco"
    matches = re.findall(r'\b(?:[A-Z][a-z]+(?: [A-Z][a-z]+)?|\d{4})\b', text)

    # Limiting the result to only the most relevant words: 1 to 3 words
    if matches:
        concise_answer = " ".join(matches[:3])  # Keep the first 1-3 words

        # Additional filter: Remove generic terms like "city", "state", "country" if they appear with the answer
        filtered_answer = re.sub(r'\b(city|state|country|capital)\b', '', concise_answer).strip()
        return filtered_answer
    
    return None


class Command(BaseCommand):
    help = 'Update quiz answers based on web search'

    def add_arguments(self, parser):
        # Allow the user to specify the CSV file path
        parser.add_argument('csv_file', type=str)

    def handle(self, *args, **kwargs):
        csv_file_path = kwargs['csv_file']
        
        # Reading the CSV file
        with open(csv_file_path, mode='r', newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            # rows = list(reader)
            rows = [row for index, row in enumerate(reader) if index < 10]

        # Processing each row to search for the correct answer
        for row in rows:
            question = row['question_text']
            correct_answer = search_answer(question)
            
            if not correct_answer:
                self.stdout.write(self.style.WARNING(f'No answer found for question: "{question}"'))
                row['correct_option'] = 'Not Found'
            else:
                matched = False
                for letter, opt_col in letter_to_option.items():
                    if correct_answer.strip().lower() == row[opt_col].strip().lower():
                        row['correct_option'] = letter
                        matched = True
                        break

                if not matched:
                    # If no match, insert the answer randomly in one of the options
                    chosen_col = random.choice(list(letter_to_option.values()))
                    row[chosen_col] = correct_answer.strip()
                    row['correct_option'] = option_to_letter[chosen_col]

                self.stdout.write(self.style.SUCCESS(f'Answer for "{question}" updated successfully.'))

        # Write updated data to a new CSV
        updated_csv_file = 'updated_answers.csv'
        with open(updated_csv_file, mode='w', newline='', encoding='utf-8') as file:
            fieldnames = rows[0].keys()
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

        self.stdout.write(self.style.SUCCESS(f'CSV updated successfully. New file: {updated_csv_file}'))
