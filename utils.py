"""
Shared utilities used across all apps.
"""
from django.db import models
from rest_framework.response import Response
from rest_framework import status


# ─────────────────────────────────────────
#  Abstract Base Model
# ─────────────────────────────────────────

class TimestampedModel(models.Model):
    """
    Abstract base model that provides created_at and updated_at timestamps.
    All master and mapping models inherit from this.
    """
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


# ─────────────────────────────────────────
#  Utility Functions
# ─────────────────────────────────────────

def get_object_or_404_custom(model, **kwargs):
    """
    Fetch a single object or return None.
    Callers handle the None case and return a 404 response.
    """
    try:
        return model.objects.get(**kwargs)
    except model.DoesNotExist:
        return None


def not_found_response(resource_name="Object"):
    return Response(
        {"error": f"{resource_name} not found."},
        status=status.HTTP_404_NOT_FOUND
    )


def success_response(data, http_status=status.HTTP_200_OK):
    return Response(data, status=http_status)


def error_response(errors, http_status=status.HTTP_400_BAD_REQUEST):
    return Response({"errors": errors}, status=http_status)
