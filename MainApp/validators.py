from django.core.exceptions import ValidationError
from django.utils.deconstruct import deconstructible
from PIL import Image

FORBIDDEN_WORDS = {'спам', 'spam', 'test', 'тест', 'xxx'}


def validate_no_forbidden_words(value: str):
    """Запрещает использование слов из списка FORBIDDEN_WORDS (без учета регистра)."""
    if not isinstance(value, str):
        return
    lower = value.lower()
    for word in FORBIDDEN_WORDS:
        if word in lower:
            raise ValidationError(f"Текст содержит запрещенное слово: '{word}'")


def validate_image_file_size(file_obj):
    """Ограничение размера файла: не более 5 МБ."""
    max_bytes = 5 * 1024 * 1024
    size = getattr(file_obj, 'size', None)
    if size is not None and size > max_bytes:
        raise ValidationError('Размер файла не должен превышать 5 МБ')


def validate_image_min_dimensions(file_obj):
    # Зафиксируем текущую позицию, чтобы потом вернуть
    try:
        pos = file_obj.tell()
    except Exception:
        pos = None

    try:
        # Важно: перейти в начало, чтобы PIL точно читал с нуля
        if hasattr(file_obj, 'seek'):
            file_obj.seek(0)

        # Открываем и полностью загружаем (load) для явной проверки целостности
        with Image.open(file_obj) as img:
            img.load()
            width, height = img.size

        # Вернуть указатель туда, где был
        if pos is not None and hasattr(file_obj, 'seek'):
            file_obj.seek(pos)

        if width < 300 or height < 300:
            raise ValidationError('Минимальный размер изображения 300x300 пикселей')

    except UnidentifiedImageError:
        # Формат не распознан (часто – не JPG/PNG или поврежден)
        raise ValidationError('Файл не является поддерживаемым изображением (ожидается JPG/PNG)')
    except OSError:
        # Ошибка чтения (поврежден/обрезан/битый)
        raise ValidationError('Файл изображения поврежден или не читается')
    except Exception:
        # Любое иное: обобщенное сообщение
        raise ValidationError('Не удалось прочитать изображение. Загрузите корректный файл JPG/PNG')

