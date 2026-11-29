import os

from celery import Celery

from settings.conf import BLOG_ENV_ID

os.environ.setdefault(
    "DJANGO_SETIINGS_MODULE",
    f"settings.env.{BLOG_ENV_ID}",
)

app = Celery("settings")
app.config_from_object(
    "django.conf:settings",
    namespace="CELERY",
)

app.autodiscover_tasks()