from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser, ProductReview, Order
from django import forms

class CustomUserCreationForm(UserCreationForm):
    error_messages = {
        **UserCreationForm.error_messages,
        'password_mismatch': 'Įvesti slaptažodžiai nesutampa.',
    }

    class Meta:
        model = CustomUser
        fields = ['username', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].help_text = (
            '<ul>'
            '<li>Slaptažodis negali būti panašus į kitą jūsų asmeninę informaciją.</li>'
            '<li>Slaptažodį turi sudaryti bent 8 simboliai.</li>'
            '<li>Slaptažodis negali būti dažnai naudojamas.</li>'
            '<li>Slaptažodis negali būti sudarytas vien iš skaičių.</li>'
            '</ul>'
        )

class ProductReviewForm(forms.ModelForm):
    class Meta:
        model = ProductReview
        fields = ['content']

class CheckoutForm(forms.Form):
    delivery = forms.ChoiceField(label='Pristatymo būdas',
                                 choices=[('', '— Pasirinkite —')] + list(Order.delivery_method),
                                 widget=forms.Select(attrs={'class': 'form-select'}))
    payment = forms.ChoiceField(label='Apmokėjimo būdas',
                                choices=[('', '— Pasirinkite —')] + list(Order.payment_method),
                                widget=forms.Select(attrs={'class': 'form-select'}))