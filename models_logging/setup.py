from django.apps.registry import apps
from django.db.models.signals import post_delete, post_init, post_save

from . import _local
from .settings import (
    MODELS_FOR_BULK_EXCLUDE,
    MODELS_FOR_BULK_LOGGING,
    MODELS_FOR_EXCLUDE,
    MODELS_FOR_LOGGING,
)
from .signals import delete_model, init_model_attrs, save_model


def models_register():
    if MODELS_FOR_LOGGING:
        registered_models = []
        for app in MODELS_FOR_LOGGING:
            item = app.split(".")
            if item[-1] in [app_config.label for app_config in apps.get_app_configs()]:
                # If item is an app, register all models
                for v in apps.get_app_config(item[-1]).models.values():
                    if "%s.%s" % (app, v.__name__) not in MODELS_FOR_EXCLUDE:
                        registered_models.append(v)
            else:
                # If the item is a single model, register it
                registered_models.append(apps.get_registered_model(item[-2], item[-1]))

        for model in registered_models:
            post_init.connect(init_model_attrs, sender=model)
            post_save.connect(save_model, sender=model)
            post_delete.connect(delete_model, sender=model)


def bulk_models_register():
    if MODELS_FOR_BULK_LOGGING:
        bulk_ignore_models = []

        all_models = set(apps.get_models())
        registeretd_bulk_models = set()

        for app in MODELS_FOR_BULK_LOGGING:
            item = app.split(".")
            if item[-1] in [app_config.label for app_config in apps.get_app_configs()]:
                for v in apps.get_app_config(item[-1]).models.values():
                    if "%s.%s" % (app, v.__name__) not in MODELS_FOR_BULK_EXCLUDE:
                        registeretd_bulk_models.add(v)

            else:
                model = apps.get_registered_model(item[-2], item[-1])
                full_path = f"{item[-2]}.{item[-1]}"
                if full_path not in MODELS_FOR_BULK_EXCLUDE:
                    registeretd_bulk_models.add(model)

        bulk_ignore_models = list(all_models - registeretd_bulk_models)
        _local.ignore_changes_bulk = (
            tuple(bulk_ignore_models) if bulk_ignore_models else False
        )

    else:
        _local.ignore_changes_bulk = True
