from django import forms
from .models import Exam, Question

class ExamForm(forms.ModelForm):
    class Meta:
        model = Exam
        fields = ['title', 'time_limit', 'total_marks', 'instructions']

class QuestionForm(forms.ModelForm):
    class Meta:
        model = Question
        fields = [
            'question_type',
            'text',
            'option_a',
            'option_b',
            'option_c',
            'option_d',
            'correct_option',
            'max_marks'
        ]

    def clean(self):
        cleaned_data = super().clean()
        qtype = cleaned_data.get("question_type")

        if qtype == 'MCQ':
            required = ['option_a', 'option_b', 'option_c', 'option_d', 'correct_option']
            for field in required:
                if not cleaned_data.get(field):
                    self.add_error(field, "This field is required for MCQ.")
        elif qtype == 'DESCRIPTIVE':
            if not cleaned_data.get('max_marks'):
                self.add_error('max_marks', "Max marks are required for descriptive questions.")
