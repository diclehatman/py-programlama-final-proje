from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class Department(models.Model):
    """Bölüm / Grup Modeli"""
    name = models.CharField("Bölüm Adı", max_length=100)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Bölüm"
        verbose_name_plural = "Bölümler"


class Course(models.Model):
    """Ders Modeli"""
    name = models.CharField("Ders Adı", max_length=100)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Ders"
        verbose_name_plural = "Dersler"


class Quiz(models.Model):
    """Sınav Modeli"""
    course = models.ForeignKey(Course, on_delete=models.CASCADE, verbose_name="Ders")
    title = models.CharField("Quiz Başlığı", max_length=200)
    time_limit = models.IntegerField("Süre (dakika)")
    passing_score = models.IntegerField("Geçme Notu", default=50)
    departments = models.ManyToManyField(
        Department, 
        blank=True, 
        verbose_name="Erişebilecek Bölümler", 
        help_text="Hiçbir bölüm seçilmezse tüm öğrenciler görebilir."
    )

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "Quiz"
        verbose_name_plural = "Quizler"


class Question(models.Model):
    """Soru Modeli"""
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, verbose_name="Quiz")
    text = models.TextField("Soru")

    def __str__(self):
        return self.text

    class Meta:
        verbose_name = "Soru"
        verbose_name_plural = "Sorular"


class Choice(models.Model):
    """Şık Modeli"""
    question = models.ForeignKey(Question, on_delete=models.CASCADE, verbose_name="Soru")
    text = models.CharField("Şık", max_length=200)
    is_correct = models.BooleanField("Doğru cevap mı?", default=False)

    def __str__(self):
        return self.text

    class Meta:
        verbose_name = "Şık"
        verbose_name_plural = "Şıklar"


class Result(models.Model):
    """Sınav Sonuç Modeli"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Kullanıcı")
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, verbose_name="Quiz")
    score = models.IntegerField("Skor")
    total_questions = models.IntegerField("Toplam Soru", default=0)
    correct_answers = models.IntegerField("Doğru Sayısı", default=0)
    wrong_answers = models.IntegerField("Yanlış Sayısı", default=0)
    is_passed = models.BooleanField("Geçti mi?", default=False)
    date = models.DateTimeField("Tarih", auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.quiz}"

    class Meta:
        verbose_name = "Sonuç"
        verbose_name_plural = "Sonuçlar"


class UserAnswer(models.Model):
    """Kullanıcı Cevapları (İnceleme Sistemi İçin)"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_choice = models.ForeignKey(Choice, on_delete=models.CASCADE, null=True, blank=True)
    is_correct = models.BooleanField(default=False)

    class Meta:
        verbose_name = "Kullanıcı Cevabı"
        verbose_name_plural = "Kullanıcı Cevapları"


class Profile(models.Model):
    """Kullanıcı Profil Modeli"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name="Kullanıcı")
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Bölüm")
    phone = models.CharField("Telefon", max_length=20, blank=True, null=True)
    email = models.EmailField("E-posta", max_length=200, blank=True, null=True)
    total_score = models.IntegerField("Toplam Puan", default=0)

    def __str__(self):
        return f"{self.user.username} Profili"

    class Meta:
        verbose_name = "Profil"
        verbose_name_plural = "Profiller"


class Badge(models.Model):
    """Rozet Modeli"""
    name = models.CharField("Rozet Adı", max_length=100)
    description = models.TextField("Açıklama")
    icon = models.CharField("İkon (Emoji)", max_length=10)
    requirement_type = models.CharField("Gereksinim Türü", max_length=50, choices=[
        ('quiz_count', 'Belirli Sayıda Quiz Bitirme'),
        ('perfect_score', 'Tam Puan Alma'),
        ('total_score', 'Belirli Toplam Puana Ulaşma'),
    ])
    requirement_value = models.IntegerField("Gereksinim Değeri")

    def __str__(self):
        return f"{self.icon} {self.name}"

    class Meta:
        verbose_name = "Rozet"
        verbose_name_plural = "Rozetler"


class EarnedBadge(models.Model):
    """Kazanılan Rozetler"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Kullanıcı")
    badge = models.ForeignKey(Badge, on_delete=models.CASCADE, verbose_name="Rozet")
    date_earned = models.DateTimeField("Kazanılma Tarihi", auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.badge.name}"

    class Meta:
        verbose_name = "Kazanılan Rozet"
        verbose_name_plural = "Kazanılan Rozetler"
        unique_together = ('user', 'badge')


class Student(User):
    """Öğrenci (Proxy Model - Admin panelinde ayrı görmek için)"""
    class Meta:
        proxy = True
        verbose_name = "Öğrenci"
        verbose_name_plural = "Öğrenciler"


class ChatMessage(models.Model):
    """Sohbet Mesajı Modeli"""
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, verbose_name="Quiz")
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Kullanıcı")
    message = models.TextField("Mesaj")
    date = models.DateTimeField("Tarih", auto_now_add=True)

    def __str__(self):
        return f"{self.user.username}: {self.message[:50]}"

    class Meta:
        verbose_name = "Mesaj"
        verbose_name_plural = "Mesajlar"
        ordering = ['date']


@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    """Profil otomatik oluştur"""
    if created:
        Profile.objects.create(user=instance)
