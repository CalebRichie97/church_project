
from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.contrib.auth.password_validation import validate_password
from datetime import date
from .models import Member, Event, EventRegistration


from .models import Member, Event


class SignupForm(forms.Form):

    full_name = forms.CharField(max_length=150)

    email = forms.EmailField()

    phone = forms.CharField(max_length=15)

    password1 = forms.CharField(
        widget=forms.PasswordInput,
        label='Password'
    )

    password2 = forms.CharField(
        widget=forms.PasswordInput,
        label='Confirm Password'
    )

    def clean_email(self):

        email = self.cleaned_data['email'].lower().strip()

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                'An account with this email already exists.'
            )

        if Member.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                'This email is already registered as a church member.'
            )

        return email

    def clean(self):

        cleaned_data = super().clean()

        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')

        if password1 and password2 and password1 != password2:
            self.add_error(
                'password2',
                'Passwords do not match.'
            )

        if password1:
            try:
                validate_password(password1)
            except ValidationError as error:
                self.add_error('password1', error)

        return cleaned_data

    def save(self):

        full_name = self.cleaned_data['full_name']
        email = self.cleaned_data['email']
        phone = self.cleaned_data['phone']
        password = self.cleaned_data['password1']

        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=full_name
        )

        Member.objects.create(
            full_name=full_name,
            email=email,
            phone=phone,
            ministry='General',
            joined_date=date.today(),
            status='Pending'
        )

        return user


class MemberForm(forms.ModelForm):

    class Meta:

        model = Member

        fields = [
            'full_name',
            'phone',
            'email',
            'ministry',
            'joined_date',
            'status',
            'notes'
        ]

        widgets = {
            'joined_date': forms.DateInput(
                attrs={'type': 'date'}
            ),

            'notes': forms.Textarea(
                attrs={'rows': 3}
            )
        }



class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = [
            'title',
            'category',
            'description',
            'event_date',
            'start_time',
            'end_time',
            'location',
            'image_url',
            'registration_url',
            'is_featured',
            'is_published',
        ]

        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter event title'
            }),
            'category': forms.Select(attrs={
                'class': 'form-select'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Write about this event...'
            }),
            'event_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'start_time': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),
            'end_time': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),
            'location': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter event location'
            }),
            'image_url': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://example.com/image.jpg'
            }),
            'registration_url': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://example.com/register'
            }),
            'is_featured': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            'is_published': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }

#Event Registration Form

class EventRegistrationForm(forms.ModelForm):

    class Meta:
        model = EventRegistration
        fields = [
            'family_name',
            'members_count',
        ]

        widgets = {
            'family_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your family name'
            }),

            'members_count': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Number of members attending',
                'min': 1,
                'max': 100
            }),
        }

        labels = {
            'family_name': 'Family Name',
            'members_count': 'Number of Members Attending',
        }

    def clean_family_name(self):
        family_name = self.cleaned_data['family_name'].strip()

        if not family_name:
            raise forms.ValidationError(
                'Please enter your family name.'
            )

        return family_name
