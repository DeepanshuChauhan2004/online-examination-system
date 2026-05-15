from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Exam, Question, StudentAnswer
from results.models import Result
from .forms import ExamForm, QuestionForm
from users.models import CustomUser
from users.decorators import teacher_required
from users.decorators import student_required
from django.http import HttpResponse
from django.views.decorators.http import require_POST

# ---------------- Exams ----------------

@login_required
def teacher_exams(request):
    exams = Exam.objects.filter(teacher=request.user)
    print("Logged-in teacher:", request.user.username)
    print("Teacher exam count:", exams.count())
    for exam in exams:
        print("Exam:", exam.title, "| Teacher:", exam.teacher.username)
    return render(request, 'exam/teacher_exams.html', {'exams': exams})

@login_required
def create_exam(request):
    if request.method == 'POST':
        form = ExamForm(request.POST)
        if form.is_valid():
            exam = form.save(commit=False)
            exam.teacher = request.user
            exam.save()
            return redirect('teacher_exams')
    else:
        form = ExamForm()
    return render(request, 'exam/create_exam.html', {'form': form})

@login_required
@teacher_required
def edit_exam(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)
    if request.method == 'POST':
        form = ExamForm(request.POST, instance=exam)
        if form.is_valid():
            form.save()
            return redirect('teacher_exams')
    else:
        form = ExamForm(instance=exam)
    return render(request, 'exam/edit_exam.html', {'form': form, 'exam': exam})

@login_required
@teacher_required
def delete_exam(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)
    if request.method == 'POST':
        exam.delete()
        return redirect('teacher_exams')
    return render(request, 'exam/confirm_delete.html', {'exam': exam})

# ---------------- Questions ----------------

@login_required
@teacher_required
def exam_questions(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id, teacher=request.user)
    questions = Question.objects.filter(exam=exam)
    return render(request, 'exam/exam_questions.html', {'exam': exam, 'questions': questions})

@login_required
@teacher_required
def add_question(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id, teacher=request.user)
    if request.method == 'POST':
        form = QuestionForm(request.POST)
        if form.is_valid():
            question = form.save(commit=False)
            question.exam = exam
            question.save()
            return redirect('exam_questions', exam_id=exam.id)
    else:
        form = QuestionForm()
    return render(request, 'exam/add_question.html', {'form': form, 'exam': exam})

@login_required
@teacher_required
def edit_question(request, question_id):
    question = get_object_or_404(Question, id=question_id, exam__teacher=request.user)
    if request.method == 'POST':
        form = QuestionForm(request.POST, instance=question)
        if form.is_valid():
            form.save()
            return redirect('exam_questions', exam_id=question.exam.id)
    else:
        form = QuestionForm(instance=question)
    return render(request, 'exam/edit_question.html', {'form': form, 'question': question})

@login_required
@teacher_required
def delete_question(request, question_id):
    question = get_object_or_404(Question, id=question_id, exam__teacher=request.user)
    if request.method == 'POST':
        exam_id = question.exam.id
        question.delete()
        return redirect('exam_questions', exam_id=exam_id)
    return render(request, 'exam/confirm_delete_question.html', {'question': question})
# ⭐ Student can view all available exams
@login_required
@student_required
def student_exam_list(request):
    exams = Exam.objects.all()
    return render(request, 'exam/student_exam_list.html', {'exams': exams})

# ⭐ Student can start an exam (view questions)
@login_required
@student_required
def start_exam(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)

    # Check if student has already attempted
    already_attempted = StudentAnswer.objects.filter(
        exam=exam,
        student=request.user
    ).exists()

    # ✅ If exam was updated after attempt, reset their submission
    if already_attempted:
        result = Result.objects.filter(student=request.user, exam=exam).first()
        if exam.updated_at > result.created_at:
            StudentAnswer.objects.filter(exam=exam, student=request.user).delete()
            Result.objects.filter(student=request.user, exam=exam).delete()
            already_attempted = False  # ✅ Reset flag

    if already_attempted:
        return HttpResponse("You have already attempted this exam.", status=403)

    questions = exam.questions.all()

    if request.method == 'POST':
        score = 0
        total = 0

        for question in questions:
            answer_text = request.POST.get(f'question_{question.id}', '').strip()
            StudentAnswer.objects.create(
                student=request.user,
                exam=exam,
                question=question,
                answer_text=answer_text
            )
            if question.question_type == "MCQ":
                total += question.max_marks
                if answer_text == question.correct_option:
                    score += question.max_marks

        has_descriptive = questions.filter(question_type__iexact="Descriptive").exists()

        Result.objects.create(
            student=request.user,
            exam=exam,
            score=score,
            total_marks=exam.total_marks,
            evaluated=not has_descriptive,
            submitted=True
        )

        return render(request, 'exam/result.html', {
            'exam': exam,
            'message': "Your answers have been submitted successfully.",
            'score': score,
            'total': exam.total_marks
        })

    return render(request, 'exam/start_exam.html', {
        'exam': exam,
        'questions': questions
    })

from django.contrib import messages

@login_required
@teacher_required
def review_answers(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id, teacher=request.user)

    answers = StudentAnswer.objects.filter(
        exam=exam,
        question__question_type__iexact="Descriptive"
    ).select_related('student', 'question')

    if request.method == "POST":
        has_error = False

        for answer in answers:
            marks = request.POST.get(f'marks_{answer.id}')
            if marks is None or marks.strip() == '':
                has_error = True
                messages.error(request, f"Marks for student '{answer.student.username}' - question '{answer.question.text[:30]}...' is required.")
                continue

            try:
                answer.marks_awarded = float(marks)
                if answer.marks_awarded > (answer.question.max_marks or 0):
                    messages.error(request, f"Marks cannot exceed max ({answer.question.max_marks}) for question '{answer.question.text[:30]}...'.")
                    has_error = True
                    continue
                answer.is_checked = True
                answer.save()
            except ValueError:
                has_error = True
                messages.error(request, f"Invalid marks for student '{answer.student.username}'.")

        if has_error:
            return render(request, 'exam/review_answers.html', {
                'exam': exam,
                'answers': answers,
            })

        unique_students = answers.values_list('student', flat=True).distinct()
        for student_id in unique_students:
            student_answers = StudentAnswer.objects.filter(student_id=student_id, exam=exam)

            mcq_score = 0
            descriptive_awarded = 0
            descriptive_possible = 0

            for ans in student_answers:
                if ans.question.question_type == "MCQ":
                    if ans.answer_text == ans.question.correct_option:
                        mcq_score += 1
                elif ans.question.question_type == "DESCRIPTIVE" and ans.is_checked:
                    descriptive_awarded += ans.marks_awarded or 0
                    descriptive_possible += ans.question.max_marks or 0

            mcq_total = exam.questions.filter(question_type="MCQ").count()
            descriptive_total_weight = exam.total_marks - mcq_total

            scaled_descriptive_score = (
                (descriptive_awarded / descriptive_possible) * descriptive_total_weight
                if descriptive_possible > 0 else 0
            )

            total_score = mcq_score + scaled_descriptive_score

            result, _ = Result.objects.get_or_create(student_id=student_id, exam=exam)
            result.score = round(total_score, 2)
            result.total_marks = exam.total_marks
            result.evaluated = True
            result.save()

        messages.success(request, "Marks submitted and results updated successfully.")
        return redirect('review_answers', exam_id=exam.id)

    return render(request, 'exam/review_answers.html', {
        'exam': exam,
        'answers': answers,
    })


@login_required
@student_required
def view_answers(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)
    answers = StudentAnswer.objects.filter(student=request.user, exam=exam).select_related("question")
    result = Result.objects.filter(student=request.user, exam=exam).first()

    return render(request, 'exam/view_answers.html', {
        'exam': exam,
        'answers': answers,
        'result': result
    })
