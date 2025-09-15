# TASK 10 — Формы, валидаторы и загрузка файлов

Ниже описаны выполненные шаги по каждому пункту задания. Для каждого пункта приведены фрагменты кода и объяснения принципов работы.

Важно: для работы `ImageField` требуется установленная библиотека Pillow.
- Установка: `pip install Pillow`
- После внесения изменений в модели запустите миграции:
  ```bash path=null start=null
  # из корня проекта
  py -3 manage.py makemigrations
  py -3 manage.py migrate
  ```

---

## 1. Несвязанная с моделью форма + стандартные и собственные валидаторы

Создана форма обратной связи `ContactForm`, демонстрирующая стандартные валидаторы и пользовательский валидатор, запрещающий «плохие» слова.

- Пользовательские валидаторы вынесены в отдельный модуль:
  ```python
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
      """Проверяет минимальные размеры изображения: не меньше 300x300."""
      try:
          # Сохраняем текущую позицию буфера, чтобы потом вернуть
          pos = file_obj.tell() if hasattr(file_obj, 'tell') else None
          img = Image.open(file_obj)
          width, height = img.size
          img.close()
          if pos is not None and hasattr(file_obj, 'seek'):
              file_obj.seek(pos)
          if width < 300 or height < 300:
              raise ValidationError('Минимальный размер изображения 300x300 пикселей')
      except ValidationError:
          raise
      except Exception:
          raise ValidationError('Не удалось прочитать изображение. Загрузите корректный файл JPG/PNG')
  ```

- Форма (несвязанная с моделью):
  ```python
  from django import forms
  from django.core.validators import RegexValidator, MinLengthValidator, MaxLengthValidator
  from .validators import (
      validate_no_forbidden_words,
      validate_image_file_size,
      validate_image_min_dimensions,
  )
  from .models import Photo
  
  
  class ContactForm(forms.Form):
      """
      Несвязанная с моделью форма для обратной связи.
      Демонстрирует стандартные валидаторы и пользовательский валидатор.
      """
      name = forms.CharField(
          label='Ваше имя',
          min_length=2,
          max_length=100,
          validators=[validate_no_forbidden_words],
          widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Иван Иванов'})
      )
  
      email = forms.EmailField(
          label='Email',
          widget=forms.EmailInput(attrs={'class': 'form-input', 'placeholder': 'name@example.com'})
      )
  
      phone = forms.CharField(
          label='Телефон',
          validators=[
              RegexValidator(r'^\+?[\d\s\-()]{10,20}$', 'Введите корректный номер телефона'),
          ],
          widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': '+7 900 000 00 00'})
      )
  
      message = forms.CharField(
          label='Сообщение',
          validators=[MinLengthValidator(10), MaxLengthValidator(2000), validate_no_forbidden_words],
          widget=forms.Textarea(attrs={'class': 'form-textarea', 'rows': 5, 'placeholder': 'Ваше сообщение'})
      )
  
      agree = forms.BooleanField(label='Согласен с обработкой персональных данных')
  
      def clean_name(self):
          name = self.cleaned_data['name']
          # Пример дополнительной проверки: имя не должно начинаться с цифры
          if name and name[0].isdigit():
              raise forms.ValidationError('Имя не должно начинаться с цифры')
          return name
  ```

- Вьюха и шаблон для проверки корректных/некорректных данных:
  ```python
  def contact(request):
      """Несвязанная с моделью форма (ContactForm) с проверками."""
      if request.method == 'POST':
          form = ContactForm(request.POST)
          if form.is_valid():
              return render(request, 'contact_form.html', {
                  'form': ContactForm(),
                  'success': True,
                  'data': form.cleaned_data,
              })
      else:
          form = ContactForm()
      return render(request, 'contact_form.html', {'form': form})
  ```

  ```html
  {% extends 'base.html' %}
  {% load static %}
  ...
  <form method="post" novalidate class="space-y-6">
    {% csrf_token %}
    <!-- отображение ошибок полей и формы -->
    ...
  </form>
  ```

Маршрут: `/contact/`. При некорректном вводе ошибки отображаются под полями.

---

## 2. Связанная с моделью форма + стандартные и собственные валидаторы

Реализована `PhotoForm` (ModelForm) для модели `Photo`. На поле `title` применён пользовательский валидатор, а для поля `image` — валидаторы размера и минимальных размеров.

- ModelForm:
  ```python
  class PhotoForm(forms.ModelForm):
      """
      ModelForm для добавления фотографии (модель Photo).
      Включает стандартные валидаторы и пользовательские проверки изображения.
      """
      title = forms.CharField(
          label='Название',
          min_length=2,
          max_length=200,
          validators=[validate_no_forbidden_words],
          widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Закат над морем'})
      )
  
      image = forms.ImageField(
          label='Изображение',
          validators=[validate_image_file_size, validate_image_min_dimensions],
          widget=forms.ClearableFileInput(attrs={'class': 'form-file-input'})
      )
  
      class Meta:
          model = Photo
          fields = ['title', 'category', 'image']
          widgets = {
              'category': forms.Select(attrs={'class': 'form-select'}),
          }
  ```

- Вьюха и шаблон для добавления записи:
  ```python
  def photo_add(request):
      if request.method == 'POST':
          form = PhotoForm(request.POST, request.FILES)
          if form.is_valid():
              form.save()
              return redirect('photo_list')
      else:
          form = PhotoForm()
      return render(request, 'photo_form.html', {'form': form})
  ```

  ```html 
  {% extends 'base.html' %}
  {% load static %}
  ...
  <form method="post" enctype="multipart/form-data" novalidate>
    {% csrf_token %}
    <!-- Поля title, category, image + вывод ошибок -->
  </form>
  ```

Маршрут: `/photos/add/`. При неверных данных (например, маленькое изображение или файлы >5МБ) валидаторы вернут понятные ошибки.

---

## 3. Загрузка файлов на сервер + генерация случайных имён

Для надёжной загрузки файлов с одинаковыми исходными именами реализована генерация случайных имён с использованием `uuid4`. Файлы группируются по месяцам.

- Утилита формирования пути загрузки (исправлена для сериализации в миграциях):
  ```python 
  import os
  from uuid import uuid4
  from datetime import datetime
  from django.utils.deconstruct import deconstructible
  
  
  def generate_unique_filename(self, filename):
        """Generate unique filename using UUID"""
        ext = os.path.splitext(filename)[1]
        unique_filename = f"{uuid.uuid4().hex}{ext}"
        return unique_filename
  
  def randomized_upload_to(subdir: str):
      """Backwards-compatible factory returning a deconstructible callable object."""
      return RandomizedUploadTo(subdir)
  ```
  Примечание: так мы устранили ошибку при генерации миграций — ValueError: Could not find function _upload_to in MainApp.utils.

- Поле `ImageField` модели `Photo` использует эту функцию и заполняет ширину/высоту автоматически; задано безопасное значение по умолчанию для уже существующих записей:
  ```python
  from .utils import randomized_upload_to
  
  class Photo(models.Model):
      image = models.ImageField(
          upload_to=randomized_upload_to('photos'),
          width_field='width',
          height_field='height',
          default='',  # безопасное значение для существующих строк
          verbose_name='Файл изображения',
          help_text='Загрузите изображение (JPEG/PNG). Имя файла будет сгенерировано автоматически.'
      )
  ```

- Настройки для раздачи медиа-файлов в DEV:
```python path=null start=null
  # Media files (user uploads)
  MEDIA_URL = '/media/'
  MEDIA_ROOT = BASE_DIR / 'media'
  ```

```python path=null start=null
  from django.conf import settings
  from django.conf.urls.static import static
  ...
  if settings.DEBUG:
      urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
  ```

Принцип работы: при загрузке изображение сохраняется в `MEDIA_ROOT/photos/YYYY/MM/uuid.ext`, что исключает коллизии имён.

---

## 4. Изображения в БД, поле в форме, отображение на сайте и в админ-панели

- В модель `Photo` добавлено поле `image` (см. выше), а также автоматическое заполнение `file_path` и `file_size`:
  ```python 
  class Photo(models.Model):
      ...
      image = models.ImageField(upload_to=randomized_upload_to('photos'), ...)
      file_path = models.CharField(max_length=500, blank=True, null=True, ...)
      file_size = models.PositiveIntegerField(blank=True, null=True, ...)
      width = models.PositiveIntegerField(blank=True, null=True)
      height = models.PositiveIntegerField(blank=True, null=True)
      ...
      def save(self, *args, **kwargs):
          super().save(*args, **kwargs)
          if self.image:
              if not self.file_path:
                  self.file_path = self.image.name
              try:
                  self.file_size = self.image.size
              except Exception:
                  pass
              super().save(update_fields=['file_path', 'file_size'])
  ```

- Отображение на сайте: добавлен список загруженных фото с превью и форма загрузки:
  ```html
  {% extends 'base.html' %}
  {% load static %}
  ...
  {% for photo in photos %}
    <img src="{{ photo.image_url }}" alt="{{ photo.title }}" class="w-full h-48 object-cover">
  {% endfor %}
  ```

  Маршруты:
  ```python
  path('photos/', views.photo_list, name='photo_list'),
  path('photos/add/', views.photo_add, name='photo_add'),
  ```

- Отображение в админ-панели (превью в списке и на форме):
  ```python
  @admin.register(Photo)
  class PhotoAdmin(admin.ModelAdmin):
      list_display = ("id", "title", "category", "image_thumb", "upload_date")
      readonly_fields = ("image_preview", "file_path", "file_size", "width", "height")
      ...
      def image_thumb(self, obj):
          if obj.image_url:
              return format_html('<img src="{}" style="height:50px;object-fit:cover;border-radius:4px;" />', obj.image_url)
          return "—"
  ```

Как проверить:
- Зайдите на `/photos/add/` — загрузите корректное изображение (JPEG/PNG ≥300×300, ≤5МБ). После загрузки произойдёт редирект на `/photos/`, где видно превью.
- Попробуйте загрузить слишком большой или маленький файл — увидите ошибки валидаторов.
- Откройте админку `/admin/ → Photos` — миниатюры и предпросмотр доступны прямо в интерфейсе администратора.

---

## 5. Добавление фотографий в карточку фотосессии и обновления шаблонов

- Добавлена форма добавления фото к конкретной сессии: view, URL и шаблон.
  - View:
    ```python
    from django.db.models import Max as MaxAgg
    
    def photo_add_to_session(request, slug):
        session = get_object_or_404(PhotoSession, slug=slug)
        if request.method == 'POST':
            form = PhotoForm(request.POST, request.FILES)
            if form.is_valid():
                photo = form.save()
                last_order = session.photosessionphoto_set.aggregate(m=MaxAgg('order'))['m'] or 0
                PhotoSessionPhoto.objects.create(photo_session=session, photo=photo, order=last_order + 1)
                return redirect(session.get_absolute_url())
        else:
            form = PhotoForm()
        return render(request, 'session_photo_form.html', {'form': form, 'session': session})
    ```
  - URL:
    ```python
    path('sessions/<slug:slug>/photos/add/', views.photo_add_to_session, name='photo_add_to_session'),
    ```
  - Шаблон:
    ```html
    {% extends 'base.html' %}
    {% load static %}
    <form method="post" enctype="multipart/form-data" novalidate> ... </form>
    ```

- Обновления шаблонов для отображения примеров:
  - Детальная страница сессии: секция «Примеры фотографий» и кнопка «Добавить фото».
    ```html
    <div class="flex items-center justify-between mb-4">
      <h3 class="text-2xl font-bold">Примеры фотографий</h3>
      <a href="{% url 'photo_add_to_session' session.slug %}" class="px-4 py-2 rounded bg-blue-600 text-white">Добавить фото</a>
    </div>
    <div class="grid ...">
      {% for link in session.photosessionphoto_set.all %}
        <img src="{{ link.photo.image_url }}" alt="{{ link.photo.title }}" class="w-full h-48 object-cover">
      {% empty %}
        <div class="p-6 bg-white rounded-lg shadow">Пока нет примеров фотографий</div>
      {% endfor %}
    </div>
    ```
  - Список сессий: превью карточки берется из первого связанного фото, при отсутствии показывается градиентный фон.
    ```html
    {% with links=session.photosessionphoto_set.all %}
      {% if links %}
        {% for link in links|slice:":1" %}
          <img src="{{ link.photo.image_url }}" alt="{{ session.title }}" class="w-full h-48 object-cover">
        {% endfor %}
      {% else %}
        <!-- градиентный заглушка -->
      {% endif %}
    {% endwith %}
    ```

Как проверить:
- Зайдите на страницу конкретной сессии — увидите блок «Примеры фотографий».
- Кнопка «Добавить фото» ведет на /sessions/<slug>/photos/add/, где можно загрузить пример.
- Список сессий /sessions/ теперь показывает превью по первому фото.

---

## Дополнительно

- Навигация: добавлены маршруты `/contact/`, `/photos/`, `/photos/add/` в `MainApp/urls.py`.
- Медиа-файлы раздаются в DEV через `settings.DEBUG` + `static()`.
- При желании можно добавить ссылки в навигацию `base.html` на новые страницы.

## Команды для запуска (локально)
```bash
# 1) Установите зависимости изображений
pip install Pillow

# 2) Примените миграции
py -3 manage.py makemigrations
py -3 manage.py migrate

# 3) Запустите дев-сервер
py -3 manage.py runserver
```

После запуска:
- Несвязанная форма: http://127.0.0.1:8000/contact/
- Загрузка фото: http://127.0.0.1:8000/photos/add/
- Галерея: http://127.0.0.1:8000/photos/
- Админка: http://127.0.0.1:8000/admin/

