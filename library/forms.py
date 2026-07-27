from django import forms
from django.contrib.auth.models import User
from .models import Book, Student, IssueBook


# User Registration Form
class RegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput())

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username', 'email', 'password']


# Book Form
class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        exclude=['qr_code']


# Student Form
class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = "__all__"


# Issue Book Form
class IssueBookForm(forms.ModelForm):
    class Meta:
        model = IssueBook
        fields = ['student', 'book', 'due_date']
        widgets = {
            'due_date': forms.DateInput(
                attrs={'type': 'date'},
                format='%Y-%m-%d'
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Show only books that are available
        self.fields['book'].queryset = Book.objects.filter(available__gt=0)

        # Date picker format
        self.fields['due_date'].input_formats = ['%Y-%m-%d']