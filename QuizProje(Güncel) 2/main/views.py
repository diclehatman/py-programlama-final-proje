from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import authenticate, login, update_session_auth_hash
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.db.models import Sum, Count, Q
from django import forms
from django.contrib import messages
from django.db import transaction

from .models import Course, Quiz, Question, Choice, Result, Profile, ChatMessage, Department, UserAnswer, Badge, EarnedBadge


class BulkQuestionUploadForm(forms.Form):
    quiz = forms.ModelChoiceField(queryset=Quiz.objects.all(), label="Hedef Quiz", widget=forms.Select(attrs={'class': 'form-control'}))
    data = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 15, 'placeholder': 'Soru: Soru Metni...\n* Doğru Şık\n- Yanlış Şık...'}),
        label="Sorular ve Şıklar",
        help_text="Her soru 'Soru:' ile başlamalıdır. Doğru şıklar '*', yanlış şıklar '-' ile başlamalıdır."
    )


@user_passes_test(lambda u: u.is_staff)
def bulk_upload_questions(request):
    """Toplu soru yükleme ve Soru Havuzu mantığı"""
    questions_pool = Question.objects.all().select_related('quiz', 'quiz__course').order_by('-id')
    
    if request.method == "POST":
        action = request.POST.get('action')
        form = BulkQuestionUploadForm(request.POST)
        
        if action == "text_upload":
            if form.is_valid():
                quiz = form.cleaned_data['quiz']
                raw_data = form.cleaned_data['data']
                lines = raw_data.split('\n')
                current_question = None
                questions_created = 0
                choices_created = 0
                
                try:
                    with transaction.atomic():
                        for line in lines:
                            line = line.strip()
                            if not line: continue
                            if line.lower().startswith('soru:'):
                                current_question = Question.objects.create(quiz=quiz, text=line[5:].strip())
                                questions_created += 1
                            elif line.startswith('*') or line.startswith('-'):
                                if current_question:
                                    Choice.objects.create(
                                        question=current_question, 
                                        text=line[1:].strip(), 
                                        is_correct=line.startswith('*')
                                    )
                                    choices_created += 1
                    messages.success(request, f"Metinden başarıyla {questions_created} soru ve {choices_created} şık eklendi.")
                except Exception as e:
                    messages.error(request, f"Hata: {str(e)}")
                return redirect('admin:main_question_changelist')

        elif action == "pool_upload":
            target_quiz_id = request.POST.get('target_quiz')
            selected_question_ids = request.POST.getlist('question_ids')
            
            if not target_quiz_id:
                messages.error(request, "Lütfen bir hedef sınav seçin.")
            elif not selected_question_ids:
                messages.error(request, "Lütfen havuzdan en az bir soru seçin.")
            else:
                try:
                    target_quiz = Quiz.objects.get(id=target_quiz_id)
                    questions_to_clone = Question.objects.filter(id__in=selected_question_ids)
                    
                    with transaction.atomic():
                        for original_q in questions_to_clone:
                            # Soruyu klonla
                            new_q = Question.objects.create(quiz=target_quiz, text=original_q.text)
                            # Şıkları klonla
                            original_choices = Choice.objects.filter(question=original_q)
                            for c in original_choices:
                                Choice.objects.create(question=new_q, text=c.text, is_correct=c.is_correct)
                    
                    messages.success(request, f"Havuzdan seçilen {questions_to_clone.count()} soru başarıyla '{target_quiz.title}' sınavına kopyalandı.")
                    return redirect('admin:main_question_changelist')
                except Exception as e:
                    messages.error(request, f"Kopyalama sırasında hata oluştu: {str(e)}")
    
    else:
        form = BulkQuestionUploadForm()
        
    quizzes = Quiz.objects.all().select_related('course')
    return render(request, 'admin/bulk_upload.html', {
        'form': form, 
        'title': 'Toplu Soru İşlemleri',
        'questions_pool': questions_pool,
        'quizzes': quizzes
    })


def login_choice(request):
    """Giriş seçim ekranı"""
    return render(request, 'login_choice.html')


def user_login(request):
    """Kullanıcı girişi"""
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('/admin/')
        return redirect('/home/')

    error = None
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            if user.is_staff:
                error = "Admin girişi için Admin Panelini kullanın."
            else:
                login(request, user)
                return redirect('/home/')
        else:
            error = "Kullanıcı adı veya şifre hatalı."

    return render(request, 'login.html', {'error': error})


@login_required(login_url='/')
def home(request):
    """Ana sayfa"""
    if request.user.is_staff:
        return redirect('/admin/')
    
    user_dept = request.user.profile.department if hasattr(request.user, 'profile') else None
    
    # Sadece kullanıcının bölümüne ait veya herkese açık quizi olan dersleri getir
    courses = Course.objects.filter(
        Q(quiz__departments=user_dept) | Q(quiz__departments__isnull=True)
    ).distinct()

    search_query = request.GET.get('q', '')
    if search_query:
        courses = courses.filter(name__icontains=search_query)

    user_results = Result.objects.filter(user=request.user)
    
    # Optimizasyon: Aggregate kullanımı
    stats = user_results.aggregate(
        total_quiz=Count('id'),
        total_correct=Sum('correct_answers'),
        total_qs=Sum('total_questions')
    )
    
    total_quiz = stats['total_quiz'] or 0
    total_correct = stats['total_correct'] or 0
    total_questions = stats['total_qs'] or 0
    basari_orani = int((total_correct / total_questions) * 100) if total_questions > 0 else 0

    # Liderboard Filtreleme (Profile.total_score üzerinden hızlı çekim)
    rank_type = request.GET.get('rank', 'dept')
    leaderboard_qs = Profile.objects.select_related('user').order_by('-total_score')
    
    if rank_type == 'dept':
        user_dept = request.user.profile.department if hasattr(request.user, 'profile') else None
        if user_dept:
            leaderboard_qs = leaderboard_qs.filter(department=user_dept)

    leaderboard = leaderboard_qs[:10]

    # Kazanılan Rozetler
    earned_badges = EarnedBadge.objects.filter(user=request.user).select_related('badge')

    return render(request, 'home.html', {
        'courses': courses,
        'total_quiz': total_quiz,
        'total_correct': total_correct,
        'basari_orani': basari_orani,
        'leaderboard': leaderboard,
        'rank_type': rank_type,
        'earned_badges': earned_badges,
    })


@login_required(login_url='/')
def course_detail(request, course_id):
    """Ders detay ve quiz listesi"""
    course = get_object_or_404(Course, id=course_id)
    user_dept = request.user.profile.department if hasattr(request.user, 'profile') else None
    
    quizzes = Quiz.objects.filter(course=course).filter(
        Q(departments=user_dept) | Q(departments__isnull=True)
    ).distinct()

    done_quiz_ids = Result.objects.filter(
        user=request.user
    ).values_list('quiz_id', flat=True)

    return render(request, 'course_detail.html', {
        'course': course,
        'quizzes': quizzes,
        'done_quiz_ids': done_quiz_ids,
    })


@login_required(login_url='/')
def quiz_detail(request, quiz_id):
    """Sınav çözme ekranı"""
    quiz = get_object_or_404(Quiz, id=quiz_id)
    questions = Question.objects.filter(quiz=quiz)

    already_done = Result.objects.filter(
        user=request.user,
        quiz=quiz
    ).exists()

    if already_done:
        return render(request, 'already_done.html', {'quiz': quiz})

    if request.method == "POST":
        correct_count = 0
        total_questions = questions.count()

        for question in questions:
            selected_choice_id = request.POST.get(f"q{question.id}")
            selected_choice = None
            is_correct = False

            if selected_choice_id:
                try:
                    selected_choice = Choice.objects.get(id=selected_choice_id)
                    if selected_choice.is_correct:
                        is_correct = True
                        correct_count += 1
                except Choice.DoesNotExist:
                    pass

            UserAnswer.objects.create(
                user=request.user,
                quiz=quiz,
                question=question,
                selected_choice=selected_choice,
                is_correct=is_correct
            )

        score = int((correct_count / total_questions) * 100) if total_questions > 0 else 0
        is_passed = score >= quiz.passing_score

        Result.objects.create(
            user=request.user,
            quiz=quiz,
            score=score,
            total_questions=total_questions,
            correct_answers=correct_count,
            wrong_answers=total_questions - correct_count,
            is_passed=is_passed
        )

        # PROFİL PUANINI GÜNCELLE VE ROZETLERİ KONTROL ET
        profile = request.user.profile
        profile.total_score += score
        profile.save()

        # Rozet Kontrolleri
        badges = Badge.objects.all()
        for badge in badges:
            earned = False
            if badge.requirement_type == 'quiz_count':
                if Result.objects.filter(user=request.user).count() >= badge.requirement_value:
                    earned = True
            elif badge.requirement_type == 'perfect_score':
                if score == 100:
                    earned = True
            elif badge.requirement_type == 'total_score':
                if profile.total_score >= badge.requirement_value:
                    earned = True
            
            if earned:
                EarnedBadge.objects.get_or_create(user=request.user, badge=badge)

        return render(request, 'result.html', {
            'quiz': quiz,
            'score': score,
            'total': total_questions,
            'correct': correct_count,
            'wrong': total_questions - correct_count,
            'is_passed': is_passed
        })

    return render(request, 'quiz_detail.html', {
        'quiz': quiz,
        'questions': questions
    })


@login_required(login_url='/')
def quiz_review(request, quiz_id):
    """Sınav inceleme"""
    quiz = get_object_or_404(Quiz, id=quiz_id)
    answers = UserAnswer.objects.filter(user=request.user, quiz=quiz).select_related('question', 'selected_choice')
    
    result = Result.objects.filter(user=request.user, quiz=quiz).first()
    
    if not answers.exists():
        return redirect('home')

    return render(request, 'quiz_review.html', {
        'quiz': quiz,
        'answers': answers,
        'result': result
    })


@login_required(login_url='/')
def results(request):
    """Kullanıcının tüm sonuçları"""
    user_results = Result.objects.filter(
        user=request.user
    ).select_related('quiz').order_by('-date')
    return render(request, 'results.html', {'results': user_results})


@login_required(login_url='/')
def profile(request):
    """Kullanıcı profil sayfası"""
    profile, _ = Profile.objects.get_or_create(user=request.user)
    departments = Department.objects.all()
    success = None
    error = None

    if request.method == "POST":
        action = request.POST.get('action')

        if action == 'update_info':
            email = request.POST.get('email', '').strip()
            phone = request.POST.get('phone', '').strip()
            dept_id = request.POST.get('department')
            
            profile.email = email
            profile.phone = phone
            if dept_id:
                profile.department_id = dept_id
            profile.save()
            
            request.user.email = email
            request.user.save()
            success = "Bilgiler güncellendi."

        elif action == 'update_password':
            current = request.POST.get('current_password')
            new1 = request.POST.get('new_password1')
            new2 = request.POST.get('new_password2')

            if not request.user.check_password(current):
                error = "Mevcut şifre hatalı."
            elif new1 != new2:
                error = "Yeni şifreler eşleşmiyor."
            elif len(new1) < 8:
                error = "Şifre en az 8 karakter olmalı."
            else:
                request.user.set_password(new1)
                request.user.save()
                update_session_auth_hash(request, request.user)
                success = "Şifre güncellendi."

    return render(request, 'profile.html', {
        'profile': profile,
        'departments': departments,
        'success': success,
        'error': error,
    })


@login_required(login_url='/')
def chat(request, quiz_id):
    """Sohbet odası"""
    quiz = get_object_or_404(Quiz, id=quiz_id)
    messages = ChatMessage.objects.filter(quiz=quiz).select_related('user').order_by('date')
    return render(request, 'chat.html', {
        'quiz': quiz,
        'messages': messages,
    })


def register(request):
    """Kayıt sayfası"""
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('/admin/')
        return redirect('/home/')

    departments = Department.objects.all()
    form = UserCreationForm()
    
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        dept_id = request.POST.get('department')
        
        if form.is_valid():
            user = form.save()
            # Profil otomatik oluşuyor (signal ile), onu güncelleyelim
            profile, _ = Profile.objects.get_or_create(user=user)
            if dept_id:
                profile.department_id = dept_id
                profile.save()
            
            return redirect('user_login')

    return render(request, 'register.html', {'form': form, 'departments': departments})


def handler404(request, exception):
    """404 hata sayfası"""
    return render(request, '404.html', status=404)


@login_required(login_url='/')
def chat_admin(request):
    """Admin sohbet listesi"""
    if not request.user.is_staff:
        return redirect('home')
    quizzes = Quiz.objects.all().select_related('course').order_by('course')
    return render(request, 'chat_admin.html', {'quizzes': quizzes})


@login_required(login_url='/')
def set_student_dept(request, student_id, dept_id):
    """Öğrenci bölümünü hızlı değiştir (Admin)"""
    if not request.user.is_staff:
        return redirect('home')

    from django.http import HttpResponse
    # Güvenlik Notu: Bu view POST ile çalışmalı ve CSRF korumalı olmalı.
    # Şimdilik mevcut yapıyı koruyarak sadece admin kontrolü eklendi.
    student = get_object_or_404(User, id=student_id)
    department = get_object_or_404(Department, id=dept_id)

    profile, _ = Profile.objects.get_or_create(user=student)
    profile.department = department
    profile.save()

    return HttpResponse("OK")
