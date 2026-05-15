from django.shortcuts import get_object_or_404, render, redirect
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import HttpResponse
from django.contrib import messages
from .models import CustomUser
from .forms import CustomUserCreationForm
from exams.models import Exam
from users.decorators import teacher_required
from results.models import Result
# -------------------------------
# ✅ Role Check Functions
# -------------------------------

def is_teacher(user):
    print(f"Checking user: {user}")
    return user.is_authenticated and user.role == 'teacher'

def is_student(user):
    return user.is_authenticated and user.role == "student"

def is_admin(user):
    return user.is_superuser
# -------------------------------
# ✅ Registration View
# -------------------------------

def register(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = form.cleaned_data['role']  # Assign role from form
            user.save()
            login(request, user)
            return redirect('/')
    else:
        form = CustomUserCreationForm()
    return render(request, 'users/register.html', {'form': form})

# -------------------------------
# ✅ Custom Login View
# -------------------------------

def user_login(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            print(f"Checking user: {user.username}")
            print(f"User Authenticated: {user.is_authenticated}")
            print(f"Is Superuser: {user.is_superuser}")

            if user.is_superuser:
                print("Redirecting to Django admin")
                return redirect("/admin/")

            role = getattr(user, "role", None)
            print(f"User Role: {role}")

            if role == "teacher":
                return redirect("teacher_dashboard")
            elif role == "student":
                return redirect("student_dashboard")
            else:
                return HttpResponse("Invalid role or role not set.")
        else:
            print("Invalid credentials")
            messages.error(request, "Invalid username or password.")
            return redirect("login")

    return render(request, "users/login.html")

# -------------------------------
# ✅ Dashboards
# -------------------------------

# Student Dashboard View
@login_required
@user_passes_test(is_student)
def student_dashboard(request):
    exams = Exam.objects.all()
    results = Result.objects.filter(student=request.user)
    return render(request, "users/student_dashboard.html", {
        "exams": exams,
        "results": results
    })
# Teacher Dashboard View
@login_required
@teacher_required
def teacher_dashboard(request):
    exams = Exam.objects.filter(teacher=request.user)
    return render(request, 'users/teacher_dashboard.html', {'exams': exams})

# Admin Dashboard View (if needed)
@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    total_users = CustomUser.objects.count()
    total_students = CustomUser.objects.filter(role="student").count()
    total_teachers = CustomUser.objects.filter(role="teacher").count()
    total_exams = Exam.objects.count()

    return render(request, "users/admin_dashboard.html", {
        "total_users": total_users,
        "total_students": total_students,
        "total_teachers": total_teachers,
        "total_exams": total_exams,
    })

@login_required
@user_passes_test(is_admin)
def manage_users(request):
    users = CustomUser.objects.all()
    return render(request, "users/manage_users.html", {"users": users})

@login_required
@user_passes_test(is_admin)
def delete_user(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    if not user.is_superuser:
        user.delete()
    return redirect("manage_users")
