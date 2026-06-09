from django.apps import AppConfig, apps
from django.utils.translation import gettext_lazy as _

class MainConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'main'
    verbose_name = 'Quiz Sistemi'

    def ready(self):
        try:
            import django_q.models as q_models
            
            # Modelleri Türkçeleştir
            q_models.Task._meta.verbose_name = _('Görev')
            q_models.Task._meta.verbose_name_plural = _('Tüm Görevler')
            
            q_models.Success._meta.verbose_name = _('Başarılı Görev')
            q_models.Success._meta.verbose_name_plural = _('Başarılı Görevler')
            
            q_models.Failure._meta.verbose_name = _('Hatalı Görev')
            q_models.Failure._meta.verbose_name_plural = _('Hatalı Görevler')
            
            q_models.Schedule._meta.verbose_name = _('Planlanmış Görev')
            q_models.Schedule._meta.verbose_name_plural = _('Planlanmış Görevler')
            
            q_models.OrmQ._meta.verbose_name = _('Kuyruktaki Görev')
            q_models.OrmQ._meta.verbose_name_plural = _('Kuyruktaki Görevler')
            
            # Uygulama adını Türkçeleştir
            apps.get_app_config('django_q').verbose_name = _('Arka Plan İşlemleri')

            # Alanları Türkçeleştir (Task)
            q_models.Task._meta.get_field('name').verbose_name = _('Görev Adı')
            q_models.Task._meta.get_field('func').verbose_name = _('Fonksiyon')
            q_models.Task._meta.get_field('hook').verbose_name = _('Kanca (Hook)')
            q_models.Task._meta.get_field('args').verbose_name = _('Argümanlar')
            q_models.Task._meta.get_field('kwargs').verbose_name = _('Anahtar Argümanlar')
            q_models.Task._meta.get_field('result').verbose_name = _('Sonuç')
            q_models.Task._meta.get_field('started').verbose_name = _('Başlangıç')
            q_models.Task._meta.get_field('stopped').verbose_name = _('Bitiş')
            q_models.Task._meta.get_field('success').verbose_name = _('Başarı Durumu')

            # Alanları Türkçeleştir (Schedule)
            try:
                q_models.Schedule._meta.get_field('name').verbose_name = _('Plan Adı')
                q_models.Schedule._meta.get_field('func').verbose_name = _('Fonksiyon')
                q_models.Schedule._meta.get_field('hook').verbose_name = _('Kanca (Hook)')
                q_models.Schedule._meta.get_field('args').verbose_name = _('Argümanlar')
                q_models.Schedule._meta.get_field('kwargs').verbose_name = _('Anahtar Argümanlar')
                q_models.Schedule._meta.get_field('schedule_type').verbose_name = _('Plan Türü')
                q_models.Schedule._meta.get_field('minutes').verbose_name = _('Dakika')
                q_models.Schedule._meta.get_field('repeats').verbose_name = _('Tekrar Sayısı')
                q_models.Schedule._meta.get_field('next_run').verbose_name = _('Sonraki Çalışma')
            except Exception:
                pass
            
        except ImportError:
            pass
        except LookupError:
            pass
