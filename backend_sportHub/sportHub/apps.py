from django.apps import AppConfig


class SporthubConfig(AppConfig):
    name = 'sportHub'

    def ready(self):
        from . import signals