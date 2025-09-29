from django import forms
from .models import Student, AcademicRecord, BehaviorRecord, Subject
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = '__all__'
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'address': forms.Textarea(attrs={'rows': 3}),
        }

class AcademicRecordForm(forms.ModelForm):
    class Meta:
        model = AcademicRecord
        fields = '__all__'
        widgets = {
            'comments': forms.Textarea(attrs={'rows': 3}),
        }

class BehaviorRecordForm(forms.ModelForm):
    class Meta:
        model = BehaviorRecord
        fields = '__all__'
        widgets = {
            'teacher_comments': forms.Textarea(attrs={'rows': 3}),
        }

class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = '__all__'
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

class ReportFilterForm(forms.Form):
    grade = forms.ChoiceField(choices=Student.GRADE_CHOICES, required=False)
    term = forms.ChoiceField(choices=AcademicRecord.TERM_CHOICES, required=False)
    year = forms.IntegerField(required=False, min_value=2000, max_value=2100)