import random
import json
from django.shortcuts import render
from .models import Question
from .forms import QuestionForm
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages

def delete_question(request, pk):
    question = get_object_or_404(Question, pk=pk)
    question.delete()
    messages.success(request, "Question deleted successfully.")
    return redirect('quiz:question_list')  # Make sure this name exists in your URLconf

def question_list(request):
    query = request.GET.get('q', '')
    questions = Question.objects.all()

    if query:
        questions = questions.filter(
            Q(question_text__icontains=query) |
            Q(id__icontains=query)
        )

    return render(request, 'quizapp/question_list.html', {
        'questions': questions,
        'query': query
    })

def edit_question(request, pk):
    question = get_object_or_404(Question, pk=pk)
    if request.method == 'POST':
        form = QuestionForm(request.POST, instance=question)
        if form.is_valid():
            form.save()
            return redirect('quiz:question_list')
    else:
        form = QuestionForm(instance=question)
    return render(request, 'quizapp/edit_question.html', {'form': form, 'question': question})

def quiz_view(request):
    selected_questions = []

    for level in range(1, 16):
        questions = list(Question.objects.filter(difficulty=level))
        if questions:
            selected_questions.append(random.choice(questions))  # Pick 1 random per difficulty

    # Sort by difficulty
    selected_questions.sort(key=lambda x: x.difficulty)

    serialized = [
        {
            'question_text': q.question_text,
            'option_a': q.option_a,
            'option_b': q.option_b,
            'option_c': q.option_c,
            'option_d': q.option_d,
            'correct_option': q.correct_option
        } for q in selected_questions
    ]

    return render(request, 'quizapp/question.html', {
        'questions': json.dumps(serialized)
    })


def quiz_result(request):
    if request.method == 'POST':
        user_answers = json.loads(request.POST.get('user_answers', '[]'))
        return render(request, 'quizapp/result.html', {'results': user_answers})

def add_question(request):
    if request.method == 'POST':
        form = QuestionForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('question_success')  # redirect to a success page or question list
    else:
        form = QuestionForm()
    return render(request, 'quizapp/add_question.html', {'form': form})

def question_success(request):
    return render(request, 'quizapp/question_success.html')