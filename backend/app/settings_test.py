import os

os.environ["DJANGO_SECRET"] = "kloi61-aksu8536-!5hky7!b$lac6t4p&@w3^%%k_80rqjllx)q32-8i-75aksi597"
os.environ["JWT_SIGNING_KEY"] = "kloi61-aksu8536-!5hky7!b$lac6t4p&@w3^%%k_80rqjllx)q32-8i-75aksi597"

from .settings import *


DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}