from django.db import models
from users.models import CustomUser
from exams.models import Exam

class Result(models.Model):
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE)
    score = models.FloatField()  # allow decimal scores like 9.5
    total_marks = models.FloatField(default=0)
    evaluated = models.BooleanField(default=False)
    submitted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.username} - {self.exam.title} - {self.score}/{self.total_marks}"
