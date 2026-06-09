# QuizPro — Çevrimiçi Sınav Platformu Proje Raporu

---

## 1. Hafta: Problem Tanımı ve Sistem Tasarımı (20P)

---

### 1.1. Proje Amacının Tanımlanması

**QuizPro**, öğretmenlerin (admin) çevrimiçi sınavlar oluşturmasını ve öğrencilerin bu sınavlara katılarak anlık sonuç almasını sağlayan **web tabanlı bir sınav/quiz platformudur**.

#### Çözülen Kullanıcı İhtiyaçları

| Kullanıcı | İhtiyaç | Projede Nasıl Çözüldü |
|---|---|---|
| **Öğretmen/Admin** | Sınavları dijital ortamda oluşturmak, yönetmek ve öğrenci performansını takip etmek | Django Admin paneli ile ders, quiz, soru ve şık yönetimi; sonuç detay analizi |
| **Öğrenci** | Sınavlara her yerden erişmek, süre takibi ile çözmek ve anında sonuç görmek | Web arayüzü üzerinden quiz çözme, otomatik not hesaplama, sonuç inceleme |
| **Kurum** | Bölüm bazlı erişim kontrolü ve genel performans değerlendirmesi | Bölüm sistemi, liderboard, rozet mekanizması |

Proje, geleneksel kâğıt tabanlı sınavların dijitalleştirilmesi ihtiyacına yanıt vermektedir. Sınavların oluşturulması, dağıtılması, değerlendirilmesi ve sonuçların analiz edilmesi süreçlerinin tamamını tek bir platform üzerinden yönetmeyi amaçlar.

---

### 1.2. Proje Türü ve Kapsamı

| Özellik | Detay |
|---|---|
| **Proje Türü** | Web Uygulaması |
| **Framework** | Django 5.x (Python) |
| **Mimari** | Monolitik MVC (Model-View-Template) |
| **Veritabanı** | SQLite3 |
| **Gerçek Zamanlı** | Django Channels + WebSocket (Sohbet Modülü) |
| **ASGI Sunucu** | Daphne |
| **Arka Plan İşlemleri** | Django-Q (Görev kuyruğu) |
| **Admin Paneli** | Jazzmin (Özelleştirilmiş Django Admin) |
| **Dil** | Türkçe (Tüm arayüz ve admin paneli) |

**Kapsam:**
- Kullanıcı yönetimi (kayıt, giriş, profil, şifre sıfırlama)
- Ders ve sınav yönetimi (CRUD)
- Çoktan seçmeli sınav çözme sistemi (zamanlayıcılı)
- Sonuç analizi ve inceleme
- Bölüm bazlı erişim kontrolü
- Liderboard (bölüm ve genel sıralama)
- Rozet/gamification sistemi
- Gerçek zamanlı sohbet (quiz bazlı)
- Toplu soru yükleme ve soru havuzu

---

### 1.3. Sistem Bileşenleri ve Akış

#### Sistem Mimarisi

```mermaid
graph TD
    subgraph "İstemci Katmanı"
        A["Öğrenci Tarayıcı"]
        B["Admin Tarayıcı"]
    end

    subgraph "Sunum Katmanı"
        C["Django Templates<br/>(base.html + sayfa şablonları)"]
        D["Jazzmin Admin Panel"]
        E["WebSocket<br/>(Chat)"]
    end

    subgraph "İş Mantığı Katmanı"
        F["Views<br/>(views.py - 445 satır)"]
        G["Consumers<br/>(consumers.py)"]
        H["Admin<br/>(admin.py)"]
    end

    subgraph "Veri Katmanı"
        I["Django ORM<br/>(models.py - 11 Model)"]
        J["SQLite3<br/>(db.sqlite3)"]
    end

    A --> C
    B --> D
    A --> E
    C --> F
    D --> H
    E --> G
    F --> I
    G --> I
    H --> I
    I --> J
```

#### Kullanıcı Akış Diyagramı

```mermaid
flowchart TD
    START(["Kullanıcı Siteye Girer"]) --> CHOICE{"Giriş Seçimi"}
    CHOICE -->|Yeni Kullanıcı| REG["Kayıt Ol<br/>(register)"]
    CHOICE -->|Mevcut Kullanıcı| LOGIN["Giriş Yap<br/>(user_login)"]
    CHOICE -->|Admin| ADMIN["Admin Panel<br/>(/admin/)"]

    REG --> LOGIN
    LOGIN --> HOME["Ana Sayfa<br/>(home)"]

    HOME --> COURSE["Ders Detayı<br/>(course_detail)"]
    HOME --> RESULTS["Sonuçlarım<br/>(results)"]
    HOME --> PROFILE["Profilim<br/>(profile)"]
    HOME --> LEADERBOARD["Liderboard<br/>(Bölüm/Genel)"]

    COURSE --> QUIZ["Quiz Çöz<br/>(quiz_detail)"]
    COURSE --> CHAT["Sohbet Odası<br/>(chat)"]
    QUIZ --> RESULT["Sonuç Ekranı<br/>(result)"]
    RESULT --> REVIEW["Detaylı İnceleme<br/>(quiz_review)"]

    ADMIN --> MANAGE_QUIZ["Quiz Yönet"]
    ADMIN --> MANAGE_STUDENT["Öğrenci Yönet"]
    ADMIN --> BULK_UPLOAD["Toplu Soru Yükle"]
    ADMIN --> VIEW_RESULTS["Sonuç Analizi"]
```

#### Sistem Bileşenleri

| Bileşen | Dosya(lar) | Açıklama |
|---|---|---|
| **Veri Modeli** | `main/models.py` | 11 model sınıfı (Department, Course, Quiz, Question, Choice, Result, UserAnswer, Profile, Badge, EarnedBadge, ChatMessage) |
| **İş Mantığı** | `main/views.py` | 12 view fonksiyonu — giriş, kayıt, quiz çözme, sonuç, profil, chat vb. |
| **URL Yönlendirme** | `main/urls.py` | 15 URL pattern tanımı |
| **Admin Paneli** | `main/admin.py` | 8 özelleştirilmiş admin sınıfı |
| **Gerçek Zamanlı** | `main/consumers.py` | WebSocket ChatConsumer (async) |
| **Şablonlar** | `templates/` | 20+ HTML şablonu (base.html kalıtım yapısı) |
| **Statik Dosyalar** | `static/css/` | Özelleştirilmiş admin CSS |
| **Yapılandırma** | `config/settings.py` | Django ayarları, Jazzmin, Channels, güvenlik |
| **Fixture** | `main/fixtures/` | `sorular.json`, `yeni_dersler.json` (test verileri) |

---

### 1.4. Temel Özelliklerin Belirlenmesi

Projede bulunan ana fonksiyonlar:

| # | Fonksiyon | Durum | Açıklama |
|---|---|---|---|
| 1 | **Kullanıcı Kaydı** | ✅ | Bölüm seçimli kayıt formu |
| 2 | **Giriş / Çıkış** | ✅ | Öğrenci ve admin ayrımı olan giriş sistemi |
| 3 | **Şifre Sıfırlama** | ✅ | E-posta tabanlı şifre sıfırlama akışı |
| 4 | **Ders Listeleme** | ✅ | Bölüm bazlı filtrelenmiş ders kartları |
| 5 | **Ders Arama** | ✅ | İsme göre ders arama |
| 6 | **Quiz Çözme** | ✅ | Zamanlayıcılı çoktan seçmeli sınav |
| 7 | **Otomatik Not Hesaplama** | ✅ | Doğru/yanlış sayısı ve yüzde puanlama |
| 8 | **Sonuç Görüntüleme** | ✅ | Geçmiş sınav sonuçları listesi |
| 9 | **Quiz İnceleme** | ✅ | Soru bazlı doğru/yanlış detay analizi |
| 10 | **Profil Yönetimi** | ✅ | E-posta, telefon, bölüm güncelleme + şifre değiştirme |
| 11 | **Liderboard** | ✅ | Bölüm ve genel sıralama tablosu |
| 12 | **Rozet Sistemi** | ✅ | quiz_count, perfect_score, total_score bazlı otomatik rozet |
| 13 | **Gerçek Zamanlı Sohbet** | ✅ | WebSocket tabanlı quiz bazlı sohbet odaları |
| 14 | **Admin Paneli** | ✅ | Jazzmin ile özelleştirilmiş CRUD yönetimi |
| 15 | **Toplu Soru Yükleme** | ✅ | Metin tabanlı toplu soru ekleme + soru havuzu |
| 16 | **Dark/Light Tema** | ✅ | localStorage ile kalıcı tema tercihi |
| 17 | **Hata Sayfaları** | ✅ | Özel 404 ve 500 hata sayfaları |

---

## 2. Hafta: Temel Fonksiyonların Geliştirilmesi (20P)

---

### 2.1. Veri Yapısının Kurulması

#### Kullanılan Veri Yapıları

| Yapı | Kullanım | Örnek |
|---|---|---|
| **Django ORM Modelleri** | İlişkisel veritabanı soyutlaması | `Quiz`, `Question`, `Choice` modelleri |
| **SQLite3 Veritabanı** | Kalıcı veri depolama | `db.sqlite3` |
| **JSON Fixture Dosyaları** | Test/başlangıç verileri | `sorular.json` (17.9 KB), `yeni_dersler.json` (72.9 KB) |
| **Python Dict/List** | View fonksiyonlarında geçici veri işleme | `context` sözlükleri, queryset'ler |
| **QuerySet Aggregation** | İstatistiksel sorgular | `Sum`, `Count`, `Q` objeleri |

#### Veritabanı Şeması (ER Diyagramı)

```mermaid
erDiagram
    User ||--o| Profile : has
    User ||--o{ Result : takes
    User ||--o{ UserAnswer : answers
    User ||--o{ EarnedBadge : earns
    User ||--o{ ChatMessage : sends

    Department ||--o{ Profile : contains
    Department }o--o{ Quiz : accessible_by

    Course ||--o{ Quiz : contains
    Quiz ||--o{ Question : has
    Quiz ||--o{ Result : produces
    Quiz ||--o{ ChatMessage : discussed_in

    Question ||--o{ Choice : has
    Question ||--o{ UserAnswer : answered_in

    Choice ||--o{ UserAnswer : selected_in
    Badge ||--o{ EarnedBadge : awarded_as

    User {
        int id PK
        string username
        string email
        string password
        bool is_staff
    }

    Department {
        int id PK
        string name
    }

    Course {
        int id PK
        string name
    }

    Quiz {
        int id PK
        int course_id FK
        string title
        int time_limit
        int passing_score
    }

    Question {
        int id PK
        int quiz_id FK
        text text
    }

    Choice {
        int id PK
        int question_id FK
        string text
        bool is_correct
    }

    Result {
        int id PK
        int user_id FK
        int quiz_id FK
        int score
        int total_questions
        int correct_answers
        int wrong_answers
        bool is_passed
        datetime date
    }

    Profile {
        int id PK
        int user_id FK
        int department_id FK
        string phone
        string email
        int total_score
    }

    Badge {
        int id PK
        string name
        text description
        string icon
        string requirement_type
        int requirement_value
    }
```

#### Veri Kaydı Yaklaşımı

- **Birincil depolama:** SQLite3 veritabanı (`db.sqlite3` — 340 KB)
- **Fixture'lar:** JSON formatında test verileri (`main/fixtures/`)
- **Log'lar:** `django_errors.log` — hata kaydı
- **Ortam değişkenleri:** `.env` dosyası ile hassas bilgilerin yönetimi

---

### 2.2. CRUD İşlemleri

CRUD işlemleri projenin en kritik bileşenlerindendir. Aşağıda her bir operasyonun detaylı uygulanış biçimi verilmiştir:

#### Create (Ekleme)

| İşlem | Nerede | Nasıl |
|---|---|---|
| Kullanıcı kaydı | `views.py → register()` | `UserCreationForm` + `Profile.objects.create()` |
| Quiz sonucu kaydetme | `views.py → quiz_detail()` | `Result.objects.create(...)` |
| Kullanıcı cevabı kaydetme | `views.py → quiz_detail()` | `UserAnswer.objects.create(...)` |
| Rozet kazanma | `views.py → quiz_detail()` | `EarnedBadge.objects.get_or_create(...)` |
| Sohbet mesajı | `consumers.py → save_message()` | `ChatMessage.objects.create(...)` |
| Toplu soru ekleme | `views.py → bulk_upload_questions()` | `Question.objects.create()` + `Choice.objects.create()` döngüsü |
| Admin CRUD | `admin.py` | Django Admin arayüzü ile ders, quiz, soru, şık, bölüm ekleme |

```python
# Örnek: Kullanıcı cevabı ve sonuç kaydı (views.py, satır 240-259)
UserAnswer.objects.create(
    user=request.user,
    quiz=quiz,
    question=question,
    selected_choice=selected_choice,
    is_correct=is_correct
)

Result.objects.create(
    user=request.user,
    quiz=quiz,
    score=score,
    total_questions=total_questions,
    correct_answers=correct_count,
    wrong_answers=total_questions - correct_count,
    is_passed=is_passed
)
```

#### Read (Görüntüleme)

| İşlem | Nerede | Nasıl |
|---|---|---|
| Ders listesi | `views.py → home()` | `Course.objects.filter(Q(...)).distinct()` |
| Quiz soruları | `views.py → quiz_detail()` | `Question.objects.filter(quiz=quiz)` |
| Sonuç listesi | `views.py → results()` | `Result.objects.filter(user=request.user).select_related('quiz')` |
| Liderboard | `views.py → home()` | `Profile.objects.select_related('user').order_by('-total_score')[:10]` |
| Soru inceleme | `views.py → quiz_review()` | `UserAnswer.objects.filter(...).select_related(...)` |
| Sohbet geçmişi | `consumers.py → get_old_messages()` | `ChatMessage.objects.filter(...).values(...).order_by('date')[:50]` |

#### Update (Güncelleme)

| İşlem | Nerede | Nasıl |
|---|---|---|
| Profil güncelleme | `views.py → profile()` | `profile.email = email; profile.save()` |
| Şifre değiştirme | `views.py → profile()` | `request.user.set_password(new1); update_session_auth_hash(...)` |
| Toplam puan güncelleme | `views.py → quiz_detail()` | `profile.total_score += score; profile.save()` |
| Öğrenci bölüm değiştirme | `views.py → set_student_dept()` | `profile.department = department; profile.save()` |
| Admin üzerinden güncelleme | `admin.py` | Django Admin arayüzünde tüm modellerin düzenlenebilmesi |

#### Delete (Silme)

| İşlem | Nerede | Nasıl |
|---|---|---|
| Cascade silme | `models.py` | `on_delete=models.CASCADE` — ilişkili kayıtlar otomatik silinir |
| Bölüm silindiğinde profil korunması | `models.py` | `on_delete=models.SET_NULL` — profil bölümü `null` olur |
| Admin üzerinden silme | `admin.py` | Django Admin panelinden tüm modellerde silme işlemi |

---

### 2.3. Temel İşlevlerin Çalışması

#### Quiz Çözme Akışı (Ana İşlev)

```mermaid
sequenceDiagram
    participant Ö as Öğrenci
    participant V as Views (quiz_detail)
    participant DB as Veritabanı

    Ö->>V: GET /quiz/<id>/
    V->>DB: Quiz ve soruları getir
    V-->>Ö: Quiz formu + zamanlayıcı

    Note over Ö: Süre boyunca soruları çözer

    Ö->>V: POST /quiz/<id>/ (cevaplar)
    V->>DB: Her soru için UserAnswer kaydet
    V->>DB: Result kaydet (skor hesaplanır)
    V->>DB: Profil puanını güncelle
    V->>DB: Rozet kontrolü yap
    V-->>Ö: Sonuç ekranı
```

#### Not Hesaplama Mantığı
```python
# views.py, satır 248-249
score = int((correct_count / total_questions) * 100) if total_questions > 0 else 0
is_passed = score >= quiz.passing_score
```

- Puan, doğru cevap oranına göre yüzde olarak hesaplanır
- Her quiz'in kendine ait bir `passing_score` (geçme notu) değeri vardır
- Sıfıra bölünme kontrolü yapılır (`if total_questions > 0`)

#### Zamanlayıcı (Timer)
- JavaScript ile istemci tarafında çalışır (`quiz_detail.html`, satır 77-102)
- Süre dolduğunda form otomatik olarak submit edilir
- Son 60 saniyede zamanlayıcı rengi kırmızıya döner (görsel uyarı)

---

### 2.4. Hata Kontrolleri

#### Sunucu Tarafı Hata Kontrolleri

| Kontrol | Dosya/Satır | Açıklama |
|---|---|---|
| Kimlik doğrulama | `views.py` | `@login_required` dekoratörü tüm korumalı view'larda |
| Yetki kontrolü | `views.py` | `@user_passes_test(lambda u: u.is_staff)` — admin fonksiyonları |
| Tekrar quiz çözme engeli | `views.py:214-220` | `Result.objects.filter(...).exists()` → `already_done.html` |
| Geçersiz şifre kontrolü | `views.py:356` | `request.user.check_password(current)` |
| Şifre eşleşme kontrolü | `views.py:358` | `new1 != new2` → hata mesajı |
| Minimum şifre uzunluğu | `views.py:360` | `len(new1) < 8` → hata mesajı |
| 404 hata sayfası | `views.py:414` | Özel `handler404` fonksiyonu |
| Nesne bulunamadı | `views.py` | `get_object_or_404()` kullanımı |
| Sıfıra bölünme | `views.py:160,248` | `if total_questions > 0 else 0` kontrolü |

#### Try-Except Kullanımı

```python
# views.py, satır 41-59: Toplu soru yükleme
try:
    with transaction.atomic():
        for line in lines:
            # ... soru ve şık oluşturma
    messages.success(request, f"... {questions_created} soru ... eklendi.")
except Exception as e:
    messages.error(request, f"Hata: {str(e)}")

# views.py, satır 232-238: Geçersiz şık kontrolü
try:
    selected_choice = Choice.objects.get(id=selected_choice_id)
except Choice.DoesNotExist:
    pass
```

#### Django Yerleşik Güvenlik Kontrolleri

| Güvenlik | Uygulama |
|---|---|
| CSRF Koruması | `CsrfViewMiddleware` + `{% csrf_token %}` tüm formlarda |
| XSS Koruması | `SECURE_BROWSER_XSS_FILTER = True` |
| Clickjacking Koruması | `X_FRAME_OPTIONS = "DENY"` |
| Şifre Doğrulama | 4 farklı Django password validator |
| SSL Yönlendirme | Prodüksiyonda `SECURE_SSL_REDIRECT = True` |
| Session Güvenliği | Prodüksiyonda `SESSION_COOKIE_SECURE = True` |
| Veritabanı İşlem Bütünlüğü | `transaction.atomic()` ile toplu işlemlerde |

---

## 3. Hafta: Gelişmiş Özellikler ve Proje Zenginleştirme (20P)

---

### 3.1. Projeye Özgü Gelişmiş Özellikler

#### 🏆 Liderboard Sistemi (Sıralama)

Ana sayfada (`home.html`) yer alan liderboard iki modda çalışır:

| Mod | Açıklama | Filtre |
|---|---|---|
| **Bölümüm** | Kullanıcının kendi bölümündeki sıralama | `leaderboard_qs.filter(department=user_dept)` |
| **Genel** | Tüm kullanıcılar arası sıralama | Filtresiz sıralama |

- İlk 3 sıra emoji madalya ile gösterilir (🥇🥈🥉)
- Aktif kullanıcının satırı vurgulanır ("Sen" etiketi)
- `Profile.total_score` üzerinden performans optimizasyonlu sıralama

#### 🎖️ Rozet/Gamification Sistemi

```python
# models.py: Badge modeli — 3 farklı rozet türü
requirement_type = models.CharField(choices=[
    ('quiz_count', 'Belirli Sayıda Quiz Bitirme'),
    ('perfect_score', 'Tam Puan Alma'),
    ('total_score', 'Belirli Toplam Puana Ulaşma'),
])
```

Her quiz çözümünden sonra otomatik rozet kontrolü yapılır (`views.py`, satır 267-281). Kazanılan rozetler ana sayfada ve profilde emoji ikonlarla gösterilir.

#### 💬 Gerçek Zamanlı Sohbet (WebSocket)

- **Teknoloji:** Django Channels + ASGI (Daphne sunucu)
- **Mimari:** `AsyncWebsocketConsumer` tabanlı
- **Kapsam:** Her quiz için ayrı sohbet odası (`chat_quiz_{quiz_id}`)
- **Özellikler:**
  - Bağlantı açıldığında son 50 mesajı yükler
  - Mesajlar veritabanına kalıcı olarak kaydedilir
  - Admin mesajları farklı stilde gösterilir (altın renk çerçeve)
  - Kullanıcının kendi mesajları sağda, diğerleri solda gösterilir

#### 📤 Toplu Soru Yükleme ve Soru Havuzu

Admin panelinde iki farklı toplu soru işleme yöntemi:

1. **Metin Tabanlı Yükleme:** Özel format ile soru ve şıklar tek seferde eklenir
   ```
   Soru: Soru metni...
   * Doğru Şık
   - Yanlış Şık
   - Yanlış Şık
   ```

2. **Soru Havuzu:** Mevcut soruların başka quiz'lere klonlanması — `transaction.atomic()` ile güvenli kopyalama

#### 🔍 Ders Arama ve Filtreleme

- Ana sayfada anlık ders arama (`name__icontains`)
- Bölüm bazlı quiz erişim kontrolü (`Q(quiz__departments=user_dept) | Q(quiz__departments__isnull=True)`)
- Admin panelinde gelişmiş filtreleme ve arama (`search_fields`, `list_filter`)

#### 📊 İstatistik Dashboard

Ana sayfa üzerinde 3 kartlık mini dashboard:
- **Quiz Çözüldü:** Toplam tamamlanan quiz sayısı
- **Doğru Cevap:** Toplam doğru cevap sayısı
- **Başarı Oranı:** Yüzdelik genel başarı oranı

> İstatistikler `aggregate()` ile optimize edilmiş tek sorgu ile hesaplanır.

---

### 3.2. Kullanıcı Deneyimi (UI/UX)

#### Modern ve Profesyonel Arayüz

- **Tema Desteği:** Light/Dark mod geçişi (`localStorage` ile kalıcı)
- **Tipografi:** Google Fonts — *Plus Jakarta Sans* (400-800 ağırlıkları)
- **Renk Paleti:**
  - Light: Krem tonlu arka plan (`#f8f7f2`), lacivert vurgu (`#1e3a5f`), altın aksanlar (`#d4a017`)
  - Dark: Koyu mavi-gri tonlar (`#1a1f2e`), altın vurgular
- **CSS Değişkenleri:** 14 tema değişkeni ile tutarlı renk sistemi
- **Geçişler:** Tüm etkileşimlerde `transition` animasyonları
- **Hover efektleri:** Kartlarda `translateY(-4px)` + gölge animasyonu
- **Responsive tasarım:** CSS Grid ile `auto-fill, minmax(280px, 1fr)` düzeni

#### Menü ve Navigasyon Yapısı

| Bileşen | Açıklama |
|---|---|
| **Navbar** | Sticky üst bar — logo, navigasyon butonları, dropdown menü |
| **Breadcrumb** | Quiz ve inceleme sayfalarında konum göstergesi |
| **Dropdown Menü** | Profil ve çıkış seçenekleri (tıklama ile açılır/kapanır) |
| **Hero Banner** | Ana sayfa karşılama alanı (dekoratif daireler, gradient) |
| **Kartlar** | İçerik gruplamada tutarlı kart bileşeni (`.card`) |
| **Butonlar** | 6 farklı buton stili (primary, ghost, user, gold, danger, chat-nav) |
| **Alert Mesajları** | Başarı/hata mesajları (yeşil/kırmızı) |

---

### 3.3. Modüler Kod Yapısı

#### Fonksiyonel Ayrım

```
QuizProje/
├── config/                     # Proje yapılandırması
│   ├── settings.py             # Django ayarları (368 satır)
│   ├── urls.py                 # Ana URL yönlendirme
│   ├── asgi.py                 # ASGI yapılandırması
│   ├── wsgi.py                 # WSGI yapılandırması
│   └── q_config.py             # Django-Q kuyruğu ayarları
│
├── main/                       # Ana uygulama modülü
│   ├── models.py               # 11 ORM model sınıfı (191 satır)
│   ├── views.py                # 12 view fonksiyonu (445 satır)
│   ├── admin.py                # 8 admin sınıfı (169 satır)
│   ├── consumers.py            # WebSocket consumer (65 satır)
│   ├── urls.py                 # 15 URL pattern (39 satır)
│   ├── routing.py              # WebSocket URL (6 satır)
│   ├── apps.py                 # Uygulama yapılandırması (61 satır)
│   ├── tests.py                # Test sınıfları (21 satır)
│   └── fixtures/               # JSON test verileri
│
├── templates/                  # 20+ HTML şablonu
│   ├── base.html               # Ana şablon (285 satır)
│   ├── admin/                  # Admin özel şablonları
│   └── [sayfa şablonları]
│
└── static/
    └── css/custom_admin.css    # Admin paneli CSS (9.5 KB)
```

#### Class (Sınıf) Kullanımı — OOP

Projede OOP prensipleri yaygın şekilde kullanılmaktadır:

| OOP Kullanımı | Dosya | Örnek |
|---|---|---|
| **Django Model Sınıfları** | `models.py` | `class Quiz(models.Model)`, `class Profile(models.Model)` — 11 sınıf |
| **Proxy Model** | `models.py` | `class Student(User)` — admin panelinde ayrı gösterim |
| **Form Sınıfı** | `views.py` | `class BulkQuestionUploadForm(forms.Form)` |
| **Admin Sınıfları** | `admin.py` | `class QuizAdmin(admin.ModelAdmin)`, `class ResultAdmin(...)` — 8 sınıf |
| **Inline Sınıfları** | `admin.py` | `class ChoiceInline(admin.TabularInline)`, `class ProfileInline(...)` |
| **WebSocket Consumer** | `consumers.py` | `class ChatConsumer(AsyncWebsocketConsumer)` — kalıtım |
| **Sinyal Mekanizması** | `models.py` | `@receiver(post_save, sender=User)` — profil otomatik oluşturma |
| **App Config** | `apps.py` | `class MainConfig(AppConfig)` — Türkçeleştirme |

#### Template Kalıtım Yapısı

```
base.html (Ana şablon — 285 satır)
├── home.html (extends)
├── login.html (extends)
├── register.html (extends)
├── course_detail.html (extends)
├── quiz_detail.html (extends)
├── result.html (extends)
├── results.html (extends)
├── quiz_review.html (extends)
├── profile.html (extends)
├── chat.html (extends)
└── ... (diğer sayfalar)
```

---

### 3.4. Performans ve Temizlik

#### Veritabanı Optimizasyonları

| Optimizasyon | Kullanıldığı Yer | Açıklama |
|---|---|---|
| `select_related()` | `views.py`, `admin.py` | ForeignKey ilişkilerinde N+1 sorgu problemi çözümü |
| `aggregate()` | `views.py:151-155` | Tek sorgu ile toplam istatistik hesabı |
| `list_select_related` | `admin.py` | Admin listelerde ilişkili verilerin tek sorguda çekilmesi |
| `list_per_page` | `admin.py` | Sayfa başına veri sınırlaması (20-30 kayıt) |
| `show_full_result_count = False` | `admin.py` | Toplam sayım sorgusunu devre dışı bırakma |
| `raw_id_fields` | `admin.py:95` | Dropdown yerine büyüteçli arama (büyük veride) |
| `RelatedOnlyFieldListFilter` | `admin.py:93` | Sadece ilişkili kayıtları filtre seçeneklerinde gösterme |
| `annotate()` | `admin.py` | Soru/öğrenci sayılarını queryset seviyesinde hesaplama |
| `values().order_by()[:50]` | `consumers.py:63-65` | Sohbet geçmişi için sınırlı sorgu |

#### Kod Okunabilirliği

- **Türkçe yorum satırları:** Tüm fonksiyonlarda açıklayıcı docstring'ler
- **Tutarlı isimlendirme:** `verbose_name` ile Türkçe model/alan adları
- **Bölüm ayırıcılar:** Admin dosyasında `# --- 1. Department Admin ---` formatı
- **Settings organizasyonu:** Her ayar grubu `# ====` ile ayrılmış bloklar
- **Gereksiz tekrar yok:** Ortak CSS, `base.html`'de tanımlı; sayfalarda kalıtım ile kullanılır

---

## 4. Hafta: Test, Senaryolar ve Değerlendirme (20P)

---

### 4.1. Senaryo Tabanlı Testler

#### Senaryo 1: Yeni Öğrenci Kaydı ve İlk Quiz Çözümü

| Adım | İşlem | Beklenen Sonuç |
|---|---|---|
| 1 | `/register/` sayfasına git | Kayıt formu gösterilir |
| 2 | Kullanıcı adı, şifre ve bölüm seç | Form doğrulanır |
| 3 | Kayıt ol | Kullanıcı + Profil otomatik oluşur (signal) |
| 4 | `/user-login/` ile giriş yap | Ana sayfaya yönlendirilir |
| 5 | Ders listesinden bir ders seç | İlgili quiz'ler listelenir |
| 6 | Bir quiz'e tıkla | Zamanlayıcı başlar, sorular gösterilir |
| 7 | Soruları cevapla ve gönder | Skor hesaplanır, sonuç ekranı gösterilir |
| 8 | Aynı quiz'e tekrar tıkla | `already_done.html` gösterilir (engel) |

#### Senaryo 2: Admin Quiz Yönetimi

| Adım | İşlem | Beklenen Sonuç |
|---|---|---|
| 1 | `/admin/` paneline giriş | Jazzmin admin dashboard açılır |
| 2 | Yeni ders ekle | Ders oluşturulur |
| 3 | Yeni quiz ekle (ders, süre, geçme notu) | Quiz oluşturulur |
| 4 | Quiz'e bölüm atanabilir | Sadece o bölümdeki öğrenciler görebilir |
| 5 | Soru ve şıkları inline olarak ekle | 4 şıklık seçenek alanları hazır gelir |
| 6 | Toplu soru yükleme sayfası | Metin formatında veya havuzdan soru eklenir |
| 7 | Sonuçları görüntüle | Soru bazlı analiz tablosu (doğru/yanlış) |

#### Senaryo 3: Gerçek Zamanlı Sohbet

| Adım | İşlem | Beklenen Sonuç |
|---|---|---|
| 1 | Quiz'e ait sohbet odasına gir | Son 50 mesaj yüklenir |
| 2 | Mesaj yaz ve gönder | WebSocket ile anında iletilir |
| 3 | Başka bir kullanıcı mesaj gönderir | Sayfayı yenilemeden görüntülenir |
| 4 | Admin mesaj gönderir | Altın çerçeveli özel stil ile görüntülenir |

#### Senaryo 4: Profil Yönetimi ve Şifre Değiştirme

| Adım | İşlem | Beklenen Sonuç |
|---|---|---|
| 1 | `/profile/` sayfasına git | Mevcut bilgiler (e-posta, telefon, bölüm) gösterilir |
| 2 | E-posta ve telefon güncelle | "Bilgiler güncellendi" mesajı |
| 3 | Yanlış mevcut şifre ile değiştirmeyi dene | "Mevcut şifre hatalı" hatası |
| 4 | Uyuşmayan yeni şifreler gir | "Yeni şifreler eşleşmiyor" hatası |
| 5 | 5 karakterlik kısa şifre gir | "Şifre en az 8 karakter olmalı" hatası |
| 6 | Doğru bilgilerle şifre değiştir | "Şifre güncellendi" + oturum korunur |

#### Otomatik Testler (Unit Test)

```python
# tests.py — 2 test sınıfı

class AuthTestCase(TestCase):
    def test_login(self):
        # POST /user-login/ ile giriş testi — 200 status beklenir
        response = self.client.post(
            reverse('user_login'),
            {'username': 'testuser', 'password': 'password123'},
            follow=True
        )
        self.assertEqual(response.status_code, 200)

class QuizCRUDTestCase(TestCase):
    def test_quiz_creation(self):
        # Quiz modeli oluşturma testi
        course = Course.objects.create(name="Test Course")
        quiz = Quiz.objects.create(
            title="Test Quiz", passing_score=50,
            time_limit=10, course=course
        )
        self.assertEqual(Quiz.objects.count(), 1)
        self.assertEqual(quiz.title, "Test Quiz")
```

---

### 4.2. Hataların Giderilmesi

Proje geliştirme sürecinde tespit edilen ve çözülen önemli sorunlar:

| # | Hata / Sorun | Çözüm | Dosya |
|---|---|---|---|
| 1 | Admin panelinde quiz listesinde yavaşlama | `show_full_result_count = False` + `list_per_page` eklendi | `admin.py:97` |
| 2 | Soru listesinde N+1 sorgu problemi | `list_select_related` ve `raw_id_fields` eklendi | `admin.py:94-95` |
| 3 | Öğrenci bölüm dropdown'unda önbellek sorunu | Her istekte güncel bölümler çekilmesi sağlandı | `admin.py:53-54` |
| 4 | Hata loglarının kaybolması | `LOGGING` yapılandırması ile dosyaya yazma | `settings.py:17-34` |
| 5 | Hassas bilgilerin kodda kalması | `.env` dosyası ile ortam değişkenleri yönetimi | `settings.py:10-12` |
| 6 | XSS açığı (admin HTML çıktısında) | `conditional_escape()` kullanımı | `admin.py:60` |
| 7 | Süre dolduğunda formun gönderilmemesi | JavaScript ile otomatik `form.submit()` | `quiz_detail.html:94` |

---

### 4.3. Projenin Amaca Uygunluğu

| Hedef | Ulaşıldı mı? | Kanıt |
|---|---|---|
| Çevrimiçi sınav yapabilme | ✅ Evet | Zamanlayıcılı quiz sistemi çalışıyor |
| Otomatik not hesaplama | ✅ Evet | Yüzde tabanlı puanlama + geçme notu kontrolü |
| Kullanıcı yönetimi | ✅ Evet | Kayıt, giriş, profil, şifre sıfırlama mevcut |
| Bölüm bazlı erişim kontrolü | ✅ Evet | ManyToMany ilişki ile bölüm filtreleme |
| Sonuç analizi | ✅ Evet | Soru bazlı detaylı inceleme sayfası |
| Admin yönetim paneli | ✅ Evet | Jazzmin ile özelleştirilmiş, Türkçe panel |
| Performans takibi | ✅ Evet | Liderboard + istatistik kartları |
| Motivasyon sistemi | ✅ Evet | Rozet/gamification mekanizması |
| Gerçek zamanlı iletişim | ✅ Evet | WebSocket tabanlı quiz sohbet odaları |
| Modern arayüz | ✅ Evet | Dark/Light tema, responsive, animasyonlu tasarım |

**Sonuç:** Projede başlangıçta belirlenen tüm hedeflere ulaşılmıştır. Ek olarak rozet sistemi, gerçek zamanlı sohbet ve toplu soru yükleme gibi planlananın ötesinde özellikler de eklenmiştir.

---

### 4.4. Gerçek Hayat Uyumu

#### Gerçek Bir Sistem Olarak Kullanılabilirlik Değerlendirmesi

| Kriter | Değerlendirme | Puan |
|---|---|---|
| **Fonksiyonel Bütünlük** | Tüm temel sınav işlevleri çalışıyor | ⭐⭐⭐⭐⭐ |
| **Güvenlik** | CSRF, XSS, SSL, şifre doğrulama mevcut | ⭐⭐⭐⭐ |
| **Performans** | SQLite küçük ölçek için yeterli; optimizasyonlar mevcut | ⭐⭐⭐⭐ |
| **Kullanıcı Deneyimi** | Modern, responsive, dark mode destekli arayüz | ⭐⭐⭐⭐⭐ |
| **Ölçeklenebilirlik** | SQLite → PostgreSQL geçişi ve Redis channel layer ile büyütülebilir | ⭐⭐⭐ |
| **Bakım Kolaylığı** | Modüler yapı, Türkçe yorumlar, Django admin | ⭐⭐⭐⭐ |

#### Güçlü Yanlar
- **Kurumsal kullanıma hazır admin paneli** — Jazzmin ile profesyonel yönetim arayüzü
- **Gerçek zamanlı özellikler** — WebSocket ile anlık iletişim altyapısı
- **Gamification** — Rozet sistemi öğrenci motivasyonunu artırır
- **Güvenlik katmanları** — Prodüksiyon ortamı için SSL, CSRF, XSS korumaları
- **Türkçe lokalizasyon** — Tam Türkçe arayüz ve admin panel desteği
- **Fixture verileri** — Hızlı kurulum için hazır test verileri

#### Geliştirilebilecek Alanlar (Gelecek Sürüm İçin)
- **Veritabanı:** SQLite yerine PostgreSQL (yüksek trafik için)
- **Önbellek:** Redis ile sayfa ve sorgu önbellekleme
- **API:** REST API eklenerek mobil uygulama desteği
- **Dosya desteği:** Sorularda görsel/dosya ekleme özelliği
- **Raporlama:** PDF export ve detaylı analiz grafikleri

---

## Teknik Özet

| Metrik | Değer |
|---|---|
| **Toplam Python Kodu** | ~950 satır |
| **Toplam HTML Şablon** | ~1500+ satır (20+ dosya) |
| **Toplam CSS** | ~9.5 KB (admin) + ~300 satır (base.html inline) |
| **Model Sayısı** | 11 (+ 1 proxy model) |
| **View Fonksiyonu** | 12 |
| **URL Pattern** | 15 |
| **Admin Sınıfı** | 8 |
| **Test Sınıfı** | 2 |
| **3rd Party Paket** | Django, Channels, Daphne, Jazzmin, Django-Q, python-dotenv |
| **Veritabanı Boyutu** | ~340 KB (SQLite3) |
| **Fixture Veri** | ~90 KB (JSON) |
