import os

SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'insecure-dev-key-change-me')
DEBUG = os.environ.get('DJANGO_DEBUG', 'True') == 'True'
ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')

INSTALLED_APPS = [
    'admin_interface',
    'colorfield',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'vaast_core',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'vaast_core.urls'
WSGI_APPLICATION = 'vaast_core.wsgi.application'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'vaast_core.context_processors.nav_items',
            ],
        },
    },
]

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': os.environ.get('DB_APP_NAME', 'vaast_app'),
        'USER': os.environ.get('DB_APP_USER'),
        'PASSWORD': os.environ.get('DB_APP_PASSWORD'),
        'HOST': os.environ.get('DB_APP_HOST', '127.0.0.1'),
        'PORT': os.environ.get('DB_APP_PORT', '3306'),
    },
    'data': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': os.environ.get('DB_DATA_NAME', 'vaast_data'),
        'USER': os.environ.get('DB_DATA_USER'),
        'PASSWORD': os.environ.get('DB_DATA_PASSWORD'),
        'HOST': os.environ.get('DB_DATA_HOST', '127.0.0.1'),
        'PORT': os.environ.get('DB_DATA_PORT', '3306'),
    },
}

DATABASE_ROUTERS = ['vaast_core.router.VaastDataRouter']

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

STATIC_URL = '/static/'

# Initialised here; plugins.py populates these
VAAST_PLUGIN_URLS = []
VAAST_DATA_APPS = set()
