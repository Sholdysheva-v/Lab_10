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

    def clean_title(self):
        title = self.cleaned_data['title']
        # Дополнительная демонстрация: запрещаем заголовки, состоящие только из пробелов/символов
        if not title.strip():
            raise forms.ValidationError('Название не может быть пустым')
        return title

