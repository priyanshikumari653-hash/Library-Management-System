from django.db import models
from datetime import date
from django.contrib.auth.models import User
import qrcode
from io import BytesIO
from django.core.files import File


class Book(models.Model):

    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    isbn = models.CharField(max_length=20, unique=True)
    category = models.CharField(max_length=100)
    quantity = models.PositiveIntegerField(default=1)
    available = models.PositiveIntegerField(default=1)
    is_favorite = models.BooleanField(default=False)

    cover = models.ImageField(
        upload_to="books/",
        blank=True,
        null=True
    )

    qr_code = models.ImageField(
        upload_to='qr_codes/',
        blank=True,
        null=True
    )

    def save(self, *args, **kwargs):

        qr = qrcode.make(
            f"Title: {self.title}\n"
            f"Author: {self.author}\n"
            f"ISBN: {self.isbn}"
        )

        buffer = BytesIO()

        qr.save(buffer, format='PNG')

        self.qr_code.save(
            f'book_{self.isbn}.png',
            File(buffer),
            save=False
        )

        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class Student(models.Model):
    name = models.CharField(max_length=100)
    roll_no= models.CharField(max_length=20, default="")
    course=  models.CharField(max_length=100, default="")
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    address = models.TextField()

    photo = models.ImageField(
        upload_to='students/',
        blank=True,
        null=True
    )

    def __str__(self):
        return self.name

class IssueBook(models.Model):

    student = models.ForeignKey(Student, on_delete=models.CASCADE)

    book = models.ForeignKey(Book, on_delete=models.CASCADE)

    issue_date = models.DateField(auto_now_add=True)

    due_date = models.DateField()

    returned_at = models.DateTimeField(
        null=True,
        blank=True
    )

    def fine(self):
        today = date.today()

        if today > self.due_date:
            days = (today - self.due_date).days
            return days * 10

        return 0

    def __str__(self):
        return f"{self.student.name} - {self.book.title}"
    
class Feedback(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    message = models.TextField()

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):

        return self.user.username