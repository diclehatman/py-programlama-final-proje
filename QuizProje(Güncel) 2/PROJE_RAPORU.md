# QuizPro: Eğitim ve Sınav Yönetim Sistemi

## 1. Genel Bakış
QuizPro, eğitim kurumları ve bireysel eğitmenler için tasarlanmış, ders bazlı sınav (quiz) yönetimi, gerçek zamanlı etkileşim ve öğrenci gelişim takibi sunan kapsamlı bir web platformudur. Sistem, ölçeklenebilir bir mimari ile modern eğitim ihtiyaçlarını karşılamak üzere geliştirilmiştir.

## 2. Teknik Mimari ve Teknoloji Yığını
Platform, sağlam ve esnek bir yapı sunan aşağıdaki teknolojiler üzerine inşa edilmiştir:

*   **Backend:** Python 3.12 tabanlı Django 4.2 Framework.
*   **Asenkron Yapı:** Django Channels (WebSocket) ile sınav odalarına özel canlı sohbet sistemi.
*   **Veritabanı:** İlişkisel veri yönetimi için optimize edilmiş SQLite (Üretim ortamı için PostgreSQL uyumlu).
*   **Görev Kuyruğu:** Django-Q Cluster kullanılarak arka plan görevleri ve raporlama işlemleri.
*   **Frontend:** Bootstrap 5, FontAwesome ikon seti ve Vanilla JavaScript ile geliştirilmiş duyarlı (responsive) arayüz.
*   **Yönetim Paneli:** Jazzmin ile özelleştirilmiş, modern SaaS görünümüne sahip yönetim dashboard'u.

## 3. Temel Fonksiyonel Özellikler

### 3.1. Akıllı Sınav Motoru
*   **Zaman Ayarlı Sınavlar:** Her sınav için dakika bazlı süre kısıtlaması ve otomatik sonlandırma.
*   **Bölüm Bazlı Kısıtlama:** Quizlerin ve derslerin sadece ilgili öğrenci bölümlerine (IT, Finans vb.) gösterilmesi.
*   **Detaylı Analiz:** Sınav sonunda puanlama, doğru/yanlış analizi ve her soru için doğru cevapların incelenebildiği inceleme ekranı.

### 3.2. Öğrenci Gelişim ve Oyunlaştırma
*   **Profil Yönetimi:** Kişisel bilgiler, şifre güncelleme ve bölüm seçimi.
*   **Rozet Sistemi:** Belirli başarılara (tam puan, sınav sayısı vb.) ulaşan öğrencilere otomatik tanımlanan başarı rozetleri.
*   **Liderlik Tablosu:** Bölüm bazlı veya genel başarı sıralaması.

### 3.3. Eğitmen ve Admin Araçları
*   **Toplu Soru Yükleme:** Özel formatta metin girişi ile saniyeler içinde onlarca soru ekleyebilme.
*   **Hızlı Bölüm Yönetimi:** Öğrenci listesi üzerinden anlık bölüm atama yetkisi.

## 4. Güvenlik ve Optimizasyon
*   **Yetkilendirme:** Django'nun yerleşik auth sistemi ile güvenli giriş ve session yönetimi.
*   **Veri Bütünlüğü:** `post_save` sinyalleri ile otomatik profil oluşturma ve `transaction.atomic` ile güvenli soru yükleme işlemleri.
*   **Hız:** Veritabanı seviyesinde `select_related` ve `prefetch_related` kullanılarak optimize edilmiş sorgular.

---

