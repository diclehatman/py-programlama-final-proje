from pathlib import Path
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.getenv("SECRET_KEY", "django-insecure-fallback-key")
DEBUG = os.getenv("DEBUG", "False") == "True"
ALLOWED_HOSTS = os.getenv("ALLOWED_HOSTS", "127.0.0.1,localhost").split(",")

# ... (rest of the file content)

# LOGGING
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'ERROR',
            'class': 'logging.FileHandler',
            'filename': BASE_DIR / 'django_errors.log',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file'],
            'level': 'ERROR',
            'propagate': True,
        },
    },
}

# SECURITY
if not DEBUG:
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True



# ==================================================
# INSTALLED APPS
# ==================================================
INSTALLED_APPS = [

    # DAPHNE (Must be at the top)
    'daphne',

    # JAZZMIN
    'jazzmin',

    # DJANGO
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # CHANNELS
    'channels',

    # APP
    'main',
    'django_q',
]


# ==================================================
# MIDDLEWARE
# ==================================================
MIDDLEWARE = [

    'django.middleware.security.SecurityMiddleware',

    'django.contrib.sessions.middleware.SessionMiddleware',

    'django.middleware.common.CommonMiddleware',

    'django.middleware.csrf.CsrfViewMiddleware',

    'django.contrib.auth.middleware.AuthenticationMiddleware',

    'django.contrib.messages.middleware.MessageMiddleware',

    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]


# ==================================================
# URL
# ==================================================
ROOT_URLCONF = 'config.urls'


# ==================================================
# TEMPLATES
# ==================================================
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',

        'DIRS': [BASE_DIR / 'templates'],

        'APP_DIRS': True,

        'OPTIONS': {
            'context_processors': [

                'django.template.context_processors.request',

                'django.contrib.auth.context_processors.auth',

                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]


# ==================================================
# WSGI & ASGI
# ==================================================
WSGI_APPLICATION = 'config.wsgi.application'

ASGI_APPLICATION = 'config.asgi.application'


# ==================================================
# CHANNEL LAYERS
# ==================================================
CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels.layers.InMemoryChannelLayer",
    },
}


# ==================================================
# DATABASE
# ==================================================
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',

        'NAME': BASE_DIR / 'db.sqlite3',
    }
}


# ==================================================
# PASSWORD VALIDATION
# ==================================================
AUTH_PASSWORD_VALIDATORS = [

    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'
    },

    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'
    },

    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'
    },

    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'
    },
]


# ==================================================
# LANGUAGE
# ==================================================
LANGUAGE_CODE = 'tr'

TIME_ZONE = 'Europe/Istanbul'

USE_I18N = True

USE_TZ = True


# ==================================================
# STATIC FILES
# ==================================================
STATIC_URL = 'static/'

STATICFILES_DIRS = [
    BASE_DIR / "static",
]

STATIC_ROOT = BASE_DIR / "staticfiles"


# ==================================================
# AUTH
# ==================================================
LOGIN_URL = '/login/'

LOGIN_REDIRECT_URL = '/home/'

LOGOUT_REDIRECT_URL = '/'


# ==================================================
# EMAIL
# ==================================================
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'


# ==================================================
# SECURITY SETTINGS
# ==================================================
SECURE_CONTENT_TYPE_NOSNIFF = True

X_FRAME_OPTIONS = "DENY"


# ==================================================
# JAZZMIN SETTINGS
# ==================================================
JAZZMIN_SETTINGS = {

    # TITLE
    "site_title": "QuizPro Admin",

    "site_header": "⚡ QuizPro Yönetim",

    "site_brand": "QuizPro",

    "welcome_sign": "Quiz Yönetim Paneline Hoşgeldin 🚀",

    "copyright": "QuizPro 2026",

    # SEARCH
    "search_model": [

        "auth.User",

        "main.Quiz",

        "main.Course",

        "main.Question",
    ],

    # SIDEBAR
    "show_sidebar": True,

    "navigation_expanded": True,

    # "hide_apps": ["auth", "admin", "sessions", "contenttypes"], # Hiding default Django apps

    "order_with_respect_to": [
        "main",
    ],

    # TOP MENU
    "topmenu_links": [

        {
            "name": "Ana Sayfa",
            "url": "admin:index",
            "permissions": ["auth.view_user"]
        },

    ],

    # ICONS
    "icons": {

        "auth": "fas fa-users-cog",

        "auth.user": "fas fa-user",

        "auth.group": "fas fa-users",

        "main.course": "fas fa-book-open",

        "main.quiz": "fas fa-brain",

        "main.question": "fas fa-pen",

        "main.choice": "fas fa-check-circle",

        "main.result": "fas fa-chart-line",

        "main.profile": "fas fa-user-circle",

        "main.chatmessage": "fas fa-comments",
        "django_q.success": "fas fa-check-circle",
        "django_q.failure": "fas fa-times-circle",
        "django_q.schedule": "fas fa-clock",
        "django_q.ormq": "fas fa-list-ol",
    },

    # CUSTOM CSS
    "custom_css": "css/custom_admin.css",

    # UI BUILDER
    "show_ui_builder": False,
}


# ==================================================
# JAZZMIN UI
# ==================================================
JAZZMIN_UI_TWEAKS = {
    # THEME
    "theme": "default",
    "dark_mode_theme": None,

    # TEXT
    "navbar_small_text": False,
    "footer_small_text": False,
    "body_small_text": False,
    "brand_small_text": False,

    # NAVBAR
    "brand_colour": "navbar-dark",
    "accent": "accent-primary",
    "navbar": "navbar-dark bg-navy",
    "no_navbar_border": False,
    "navbar_fixed": True,

    # SIDEBAR
    "sidebar_fixed": True,
    "sidebar": "sidebar-dark-primary",
    "sidebar_nav_small_text": False,
    "sidebar_disable_expand": False,
    "sidebar_nav_child_indent": True,
    "sidebar_nav_compact_style": False,
    "sidebar_nav_legacy_style": False,
    "sidebar_nav_flat_style": False,

    # LAYOUT
    "layout_boxed": False,
    "footer_fixed": False,

    # BUTTONS
    "button_classes": {
        "primary": "btn-primary",
        "secondary": "btn-secondary",
        "info": "btn-info",
        "warning": "btn-warning",
        "danger": "btn-danger",
        "success": "btn-success",
    }
}


# ==================================================
# DEFAULT AUTO FIELD
# ==================================================
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# JAZZMIN_SETTINGS["custom_css"] = "css/custom_admin.css"

# DJANGO-Q CLUSTER CONFIG
from .q_config import Q_CLUSTER