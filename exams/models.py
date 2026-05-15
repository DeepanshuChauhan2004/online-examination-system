# exams/models.py
from django.db import models
from users.models import CustomUser

class Exam(models.Model):
    title = models.CharField(max_length=200)
    teacher = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'teacher'}
    )
    time_limit = models.IntegerField(help_text="Time in minutes")
    total_marks = models.IntegerField()
    instructions = models.TextField(blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)  

    def __str__(self):
        return self.title


class Question(models.Model):
    QUESTION_TYPES = (
        ('MCQ', 'Multiple Choice'),
        ('DESCRIPTIVE', 'Descriptive'),
    )

    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name="questions")
    question_type = models.CharField(max_length=15, choices=QUESTION_TYPES, default='MCQ')
    text = models.TextField()

    # Fields for MCQ only
    option_a = models.CharField(max_length=200, blank=True, null=True)
    option_b = models.CharField(max_length=200, blank=True, null=True)
    option_c = models.CharField(max_length=200, blank=True, null=True)
    option_d = models.CharField(max_length=200, blank=True, null=True)
    correct_option = models.CharField(
        max_length=1,
        choices=[('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D')],
        blank=True, null=True
    )

    max_marks = models.FloatField(default=1)  

    def __str__(self):
        return self.text

class StudentAnswer(models.Model):
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE, limit_choices_to={'role': 'student'})
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    answer_text = models.TextField()
    submitted_at = models.DateTimeField(auto_now_add=True)

    is_checked = models.BooleanField(default=False)
    marks_awarded = models.FloatField(blank=True, null=True)

    def __str__(self):
        return f"{self.student.username} - {self.question.text[:50]}"
