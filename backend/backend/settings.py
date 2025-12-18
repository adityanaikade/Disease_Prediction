from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret")
DEBUG = os.getenv("DEBUG", "1") == "1"
ALLOWED_HOSTS = ["*"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    "rest_framework",
    "corsheaders",

    "accounts",
    "predictor",
    "django.contrib.postgres",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "backend.urls"

# --- Templates (keep React build path if you use it) ---
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        # If you have a Vite/React build, leave this. Otherwise set [].
        "DIRS": [os.path.join(BASE_DIR, "frontend/dist")],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "backend.wsgi.application"

# --- Database: PostgreSQL (read from environment to avoid committing credentials) ---
# Configure via environment variables or an untracked .env file in development
# Example env vars: DB_ENGINE, DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT
DATABASES = {
    "default": {
        "ENGINE": os.getenv("DB_ENGINE", "django.db.backends.postgresql"),
        "NAME": os.getenv("DB_NAME", "disease_prediction"),
        "USER": os.getenv("DB_USER", ""),
        "PASSWORD": os.getenv("DB_PASSWORD", ""),
        "HOST": os.getenv("DB_HOST", ""),
        "PORT": os.getenv("DB_PORT", "5431"),
    }
}


# --- Auth (custom user) ---
AUTH_USER_MODEL = "accounts.AppUser"

# --- DRF (dev-friendly; tighten later if you want auth-required by default) ---
REST_FRAMEWORK = {
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.AllowAny"],
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
    ],
}

# --- CORS / CSRF (Updated to include Port 3000) ---
CSRF_COOKIE_NAME = "csrftoken"
CSRF_TRUSTED_ORIGINS = [
    "http://127.0.0.1:3000",  # Added for create-react-app
    "http://localhost:3000",  # Added for create-react-app
    "http://127.0.0.1:5173",
    "http://localhost:5173",
]

# **CRITICAL FIX/UPDATE:** Use specific origins instead of CORS_ALLOW_ALL_ORIGINS = True
# If you enable CORS_ALLOW_ALL_ORIGINS = True, you should typically set CORS_ALLOWED_ORIGINS = []
# However, since you are defining specific origins, we will use those and remove the universal flag.
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",   # For create-react-app
    "http://127.0.0.1:3000",   # For create-react-app
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]
# Removed CORS_ALLOW_ALL_ORIGINS = True for better security, relying on the list above.

CORS_ALLOW_CREDENTIALS = True
SECURE_CROSS_ORIGIN_OPENER_POLICY = "same-origin-allow-popups"

# --- I18N / TZ ---
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kolkata"
USE_I18N = True
USE_TZ = True

# --- Static (for React build) ---
STATIC_URL = "assets/"
# Removed redundant os.path.join(BASE_DIR, ...) for Path object usage clarity, 
# though your original was fine. Retaining original style for consistency.
STATICFILES_DIRS = [os.path.join(BASE_DIR, "frontend/dist/assets")]

# --- Defaults ---
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"