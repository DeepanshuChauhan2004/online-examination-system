from django.contrib.auth.decorators import user_passes_test

def teacher_required(view_func):
    decorated_view_func = user_passes_test(
        lambda u: u.is_authenticated and u.role == 'teacher'  # ✅ Correct field
    )(view_func)
    return decorated_view_func

def student_required(view_func):
    decorated_view_func = user_passes_test(
        lambda u: u.is_authenticated and u.role == 'student'  # ✅ Correct field is 'role'
    )(view_func)
    return decorated_view_func
