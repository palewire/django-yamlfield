"""Django settings used only by the test suite."""

SECRET_KEY = "not-a-real-secret"  # Made-up value for tests
DATABASES = {
    "default": {"NAME": ":memory:", "ENGINE": "django.db.backends.sqlite3"},
}
INSTALLED_APPS = ["yamlfield"]
DEFAULT_AUTO_FIELD = "django.db.models.AutoField"
USE_TZ = True
