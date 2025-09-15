import os
from uuid import uuid4
from datetime import datetime
from django.utils.deconstruct import deconstructible


@deconstructible
class RandomizedUploadTo:
    """
    Deconstructible callable for ImageField.upload_to so Django migrations
    can serialize it. Generates UUID4 filenames under subdir/YYYY/MM/.
    """
    def __init__(self, subdir: str):
        self.subdir = subdir

    def __call__(self, instance, filename: str) -> str:
        # Keep original extension (lowercased)
        _, ext = os.path.splitext(filename)
        ext = ext.lower() or '.bin'
        today = datetime.now()
        path = os.path.join(
            self.subdir,
            str(today.year),
            f"{today.month:02d}",
            f"{uuid4().hex}{ext}"
        )
        return path.replace('\\', '/')


def randomized_upload_to(subdir: str):
    """
    Backwards-compatible factory returning a deconstructible callable object.
    """
    return RandomizedUploadTo(subdir)

