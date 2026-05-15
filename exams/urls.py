from django.urls import path
from . import views

urlpatterns = [
    # Exam URLs
    path('create/', views.create_exam, name='create_exam'),
    path('teacher/', views.teacher_exams, name='teacher_exams'),
    path('edit/<int:exam_id>/', views.edit_exam, name='edit_exam'),
    path('delete/<int:exam_id>/', views.delete_exam, name='delete_exam'),

    # Question URLs
    path('<int:exam_id>/questions/', views.exam_questions, name='exam_questions'),
    path('<int:exam_id>/questions/add/', views.add_question, name='add_question'),
    path('questions/<int:question_id>/edit/', views.edit_question, name='edit_question'),
    path('questions/<int:question_id>/delete/', views.delete_question, name='delete_question'),
   
    # New for students
    path('student/exams/', views.student_exam_list, name='student_exam_list'),
    path('student/exam/<int:exam_id>/', views.start_exam, name='start_exam'),
    path('exam/<int:exam_id>/review/', views.review_answers, name='review_answers'),
    path('student/exam/<int:exam_id>/answers/', views.view_answers, name='view_answers'),


]
