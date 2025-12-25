from django.contrib.contenttypes.models import ContentType
from django.db import models

from . import _local
from .helpers import get_changed_data, init_change, model_to_dict
from .settings import ADDED, CHANGED, MERGE_CHANGES


class LoggingManager(models.Manager):
    """
    Logging manager that triggers change logging for bulk_update and bulk_create operations.
    """

    def bulk_update(self, objs, fields, batch_size=None):
        result = super().bulk_update(objs, fields, batch_size)

        if objs:
            model = objs[0].__class__
            if not _local.ignore_bulk(model, objs[0]):
                for obj in objs:
                    changed_data = {field: getattr(obj, field) for field in fields}

                    change = init_change(
                        obj,
                        changed_data,
                        CHANGED,
                        ContentType.objects.get_for_model(obj._meta.model),
                    )

                    if MERGE_CHANGES and _local.merge_changes_allowed:
                        _local.put_change_to_stack(change)
                    else:
                        change.save()

        return result

    def bulk_create(self, objs, batch_size=None, ignore_conflicts=False):
        result = super().bulk_create(objs, batch_size, ignore_conflicts)

        if result and not ignore_conflicts:
            model = result[0].__class__

            if not _local.ignore_bulk(model, result[0]):
                for obj in result:
                    if obj.pk:
                        changed_data = model_to_dict(obj)

                        change = init_change(
                            obj,
                            changed_data,
                            ADDED,
                            ContentType.objects.get_for_model(obj._meta.model),
                        )

                        if MERGE_CHANGES and _local.merge_changes_allowed:
                            _local.put_change_to_stack(change)
                        else:
                            change.save()

        return result


## TODO Milosh: Add a customizable bulk size limit for logs.
