from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser, ProductReview, Order
from django import forms

class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ['username', 'password1', 'password2']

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