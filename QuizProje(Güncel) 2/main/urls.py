from django.urls import path
from django.contrib.auth import views as auth_views
from .views import (
    home,
    course_detail,
    quiz_detail,
    quiz_review,
    register,
    user_login,
    login_choice,
    results,
    profile,
    chat,
    chat_admin,
    set_student_dept,
)

urlpatterns = [
    path('', login_choice, name='login_choice'),
    path('user-login/', user_login, name='user_login'),
    path('register/', register, name='register'),
    path('logout/', auth_views.LogoutView.as_view(next_page='/', http_method_names=['get', 'post']), name='logout'),
    path('home/', home, name='home'),
    path('results/', results, name='results'),
    path('profile/', profile, name='profile'),
    path('course/<int:course_id>/', course_detail, name='course_detail'),
    path('quiz/<int:quiz_id>/', quiz_detail, name='quiz_detail'),
    path('quiz-review/<int:quiz_id>/', quiz_review, name='quiz_review'),
    path('chat/<int:quiz_id>/', chat, name='chat'),
    path('chat-admin/', chat_admin, name='chat_admin'),
    path('set-student-dept/<int:student_id>/<int:dept_id>/', set_student_dept, name='set_student_dept'),

    # Password Reset
    path('password-reset/', auth_views.PasswordResetView.as_view(template_name='password_reset.html'), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='password_reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='password_reset_confirm.html'), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(template_name='password_reset_complete.html'), name='password_reset_complete'),
]
