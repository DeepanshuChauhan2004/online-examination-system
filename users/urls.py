from django.contrib.auth.views import LogoutView
from django.urls import path
from .views import (
    teacher_dashboard,
    student_dashboard,
    register,
    admin_dashboard,
    user_login,
    manage_users,
    delete_user,
)

urlpatterns = [
    path('teacher-dashboard/', teacher_dashboard, name='teacher_dashboard'),
    path('student-dashboard/', student_dashboard, name='student_dashboard'),
    path('register/', register, name='register'),
    path('login/', user_login, name='login'),  # 🔥 Your custom login view
    path('logout/', LogoutView.as_view(), name='logout'),
    path("admin-dashboard/", admin_dashboard, name="admin-dashboard"),
    path("admin/manage-users/", manage_users, name="manage_users"),
    path("admin/delete-user/<int:user_id>/", delete_user, name="delete_user"),  # Optional delete
]
