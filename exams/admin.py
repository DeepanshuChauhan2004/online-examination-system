from django.contrib import admin
from .models import Exam, Question, StudentAnswer

admin.site.register(Exam)
admin.site.register(Question)
admin.site.register(StudentAnswer) 