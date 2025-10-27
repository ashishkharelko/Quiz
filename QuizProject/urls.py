from django.urls import path
from quizapp import views
# app_name = 'quiz' 
urlpatterns = [
    path('', views.quiz_view, name='quiz_view'),  # Main quiz page
    path('result/', views.quiz_result, name='quiz_result'),  # Result page
    path('questions/', views.question_list, name='question_list'),
    path('questions/<int:pk>/edit/', views.edit_question, name='edit_question'),
    path('questions/<int:pk>/delete/', views.delete_question, name='delete_question'),
    path('add-question/', views.add_question, name='add_question'),
    path('question-success/', views.question_success, name='question_success'),  # optional
]
