from django import forms
from .models import Teacher


class TeacherForm(forms.ModelForm):
    class Meta:
        model = Teacher
        fields = ['teacher_id', 'last_name', 'first_name', 'middle_name', 'email', 'department', 'contact_number']
        labels = {
            'teacher_id': 'Teacher ID',
            'first_name': 'First name',
            'middle_name': 'Middle name',
            'last_name': 'Last name',
            'email': 'Email',
            'department': 'Department',
            'contact_number': 'Contact number',
        }
        widgets = {
            'teacher_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter teacher ID'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'given-name'}),
            'middle_name': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'additional-name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'family-name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'autocomplete': 'email'}),
            'department': forms.TextInput(attrs={'class': 'form-control'}),
            'contact_number': forms.TelInput(attrs={'class': 'form-control', 'autocomplete': 'tel'}),
        }
