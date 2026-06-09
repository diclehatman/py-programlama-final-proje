from django.contrib import admin
from django.db import models
from django.db.models import Count
from django.utils.safestring import mark_safe
from django.utils.html import conditional_escape, format_html
from django.urls import reverse
from .models import Course, Quiz, Question, Choice, Result, Student, Department, Profile, UserAnswer

# --- 1. Department Admin ---
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'ogrenci_sayisi')
    
    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            _ogrenci_sayisi=Count('profile')
        )

    def ogrenci_sayisi(self, obj):
        return obj._ogrenci_sayisi
    ogrenci_sayisi.short_description = "Öğrenci Sayısı"
    ogrenci_sayisi.admin_order_field = '_ogrenci_sayisi'


# --- 2. Profile Inline ---
class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    verbose_name_plural = 'Ek Bilgiler (Bölüm, Telefon vb.)'


# --- 3. Student Admin ---
class StudentAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'get_department', 'quick_department', 'get_phone', 'date_joined')
    search_fields = ('username', 'email', 'profile__phone')
    list_filter = ('profile__department', 'is_active')
    ordering = ('-date_joined',)
    inlines = [ProfileInline]
    list_select_related = ('profile', 'profile__department')
    list_per_page = 30 # Sayfa başına veri sınırla

    def get_queryset(self, request):
        return super().get_queryset(request).filter(is_superuser=False)

    def get_phone(self, obj):
        return obj.profile.phone if hasattr(obj, 'profile') else "-"
    get_phone.short_description = 'Telefon'

    def get_department(self, obj):
        return obj.profile.department if hasattr(obj, 'profile') else "-"
    get_department.short_description = 'Bölüm'

    def quick_department(self, obj):
        # Önbellekleme hatası giderildi: Artık her istekte güncel bölümler çekiliyor.
        departments = Department.objects.all()
        
        current_dept_id = obj.profile.department_id if hasattr(obj, 'profile') else None
        options = ['<option value="">--- Seç ---</option>']
        for dept in departments:
            selected = 'selected' if dept.id == current_dept_id else ''
            options.append(f'<option value="{dept.id}" {selected}>{conditional_escape(dept.name)}</option>')
        
        select_html = f'''
            <select onchange="changeDept(this, {obj.id})" style="padding:2px; border:1px solid #ccc; font-size:0.75rem;">
                {''.join(options)}
            </select>
            <script>
                if (!window.changeDept) {{
                    window.changeDept = function(el, studentId) {{
                        const deptId = el.value;
                        if (!deptId) return;
                        fetch('/set-student-dept/' + studentId + '/' + deptId + '/').then(r => r.ok ? window.location.reload() : alert('Hata'));
                    }};
                }}
            </script>
        '''
        return mark_safe(select_html)
    quick_department.short_description = 'Hızlı Bölüm'


# --- 4. Choice Inline ---
class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 4 # Kullanıcıların hızlıca ekleyebilmesi için 4'e çıkardık


# --- 5. Question Admin (KRİTİK DÜZELTME) ---
class QuestionAdmin(admin.ModelAdmin):
    inlines = [ChoiceInline]
    list_display = ('text', 'quiz')
    search_fields = ('text',)
    # list_filter içindeki 'quiz' büyük veride kilitlenmeye neden olur. 
    # Bunu 'RelatedOnlyFieldListFilter' ile değiştiriyoruz.
    list_filter = (('quiz', admin.RelatedOnlyFieldListFilter),)
    list_select_related = ('quiz',)
    raw_id_fields = ('quiz',) # Quiz seçerken dropdown yerine büyüteçli arama açar (HIZLI)
    list_per_page = 20
    show_full_result_count = False # Toplam veri sayısını hesaplamayı kapatır (KİLİDİ ÇÖZER)


# --- 6. Quiz Admin ---
class QuizAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'passing_score', 'time_limit', 'soru_sayisi')
    list_filter = ('course',)
    search_fields = ('title',)
    filter_horizontal = ('departments',)
    list_select_related = ('course',)
    list_per_page = 20

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            _soru_sayisi=Count('question', distinct=True)
        )

    def soru_sayisi(self, obj):
        return obj._soru_sayisi
    soru_sayisi.short_description = 'Soru'
    soru_sayisi.admin_order_field = '_soru_sayisi'


# --- 7. Result Admin (KRİTİK DÜZELTME) ---
class ResultAdmin(admin.ModelAdmin):
    list_display = ('user', 'quiz', 'score', 'is_passed', 'date', 'view_details_link')
    list_filter = ('is_passed', ('quiz', admin.RelatedOnlyFieldListFilter))
    search_fields = ('user__username', 'quiz__title')
    readonly_fields = ('user', 'quiz', 'score', 'total_questions', 'correct_answers', 'wrong_answers', 'is_passed', 'date', 'display_answers')
    list_select_related = ('user', 'quiz')
    list_per_page = 20
    show_full_result_count = False

    def view_details_link(self, obj):
        return format_html('<a class="button" href="{}">Detaylı İncele</a>', 
                           reverse('admin:main_result_change', args=[obj.pk]))
    view_details_link.short_description = 'Detaylar'

    def display_answers(self, obj):
        answers = UserAnswer.objects.filter(user=obj.user, quiz=obj.quiz).select_related('question', 'selected_choice')
        if not answers.exists():
            return "Cevap verisi bulunamadı."
        
        html = '<table style="width:100%; border-collapse:collapse; border:1px solid #ddd;">'
        html += '<tr style="background:#f4f4f4;">' \
                '<th style="padding:10px; border:1px solid #ddd;">Soru</th>' \
                '<th style="padding:10px; border:1px solid #ddd;">Verilen Cevap</th>' \
                '<th style="padding:10px; border:1px solid #ddd;">Durum</th></tr>'
        
        for ans in answers:
            color = "#d4edda" if ans.is_correct else "#f8d7da"
            status = "✅ Doğru" if ans.is_correct else "❌ Yanlış"
            choice_text = ans.selected_choice.text if ans.selected_choice else "Boş Bırakıldı"
            
            html += f'<tr style="background:{color};">'
            html += f'<td style="padding:10px; border:1px solid #ddd;">{ans.question.text}</td>'
            html += f'<td style="padding:10px; border:1px solid #ddd;">{choice_text}</td>'
            html += f'<td style="padding:10px; border:1px solid #ddd;">{status}</td></tr>'
        
        html += '</table>'
        return mark_safe(html)
    display_answers.short_description = "Soru Bazlı Analiz"


# --- 8. Kayıtlar ---
admin.site.register(Course)
admin.site.register(Quiz, QuizAdmin)
admin.site.register(Question, QuestionAdmin)
admin.site.register(Result, ResultAdmin)
admin.site.register(Department, DepartmentAdmin)
admin.site.register(Student, StudentAdmin)

admin.site.site_header = 'Quiz Yönetim Paneli'