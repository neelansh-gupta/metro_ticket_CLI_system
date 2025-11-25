from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Station, MetroLine


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)
    user_type = forms.ChoiceField(choices=User.USER_TYPE_CHOICES)
    phone = forms.CharField(max_length=15, required=False)
    
    class Meta:
        model = User
        fields = ('username', 'email', 'phone', 'user_type', 'password1', 'password2')


class ProfileEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email', 'phone')


class TicketPurchaseForm(forms.Form):
    origin = forms.ModelChoiceField(
        queryset=Station.objects.filter(is_active=True),
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    destination = forms.ModelChoiceField(
        queryset=Station.objects.filter(is_active=True),
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    def clean(self):
        cleaned_data = super().clean()
        origin = cleaned_data.get('origin')
        destination = cleaned_data.get('destination')
        
        if origin and destination and origin == destination:
            raise forms.ValidationError('Origin and destination cannot be the same.')
        
        return cleaned_data


class ScanTicketForm(forms.Form):
    SCAN_TYPE_CHOICES = (
        ('entry', 'Entry'),
        ('exit', 'Exit'),
    )
    
    ticket_id = forms.UUIDField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    scan_type = forms.ChoiceField(choices=SCAN_TYPE_CHOICES, widget=forms.Select(attrs={'class': 'form-control'}))
    station = forms.ModelChoiceField(
        queryset=Station.objects.filter(is_active=True),
        widget=forms.Select(attrs={'class': 'form-control'})
    )


class OfflineTicketForm(forms.Form):
    passenger_name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class': 'form-control'}))
    origin = forms.ModelChoiceField(
        queryset=Station.objects.filter(is_active=True),
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    destination = forms.ModelChoiceField(
        queryset=Station.objects.filter(is_active=True),
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    def clean(self):
        cleaned_data = super().clean()
        origin = cleaned_data.get('origin')
        destination = cleaned_data.get('destination')
        
        if origin and destination and origin == destination:
            raise forms.ValidationError('Origin and destination cannot be the same.')
        
        return cleaned_data
