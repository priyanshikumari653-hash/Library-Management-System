from django.contrib import admin
from .models import Book, Student, IssueBook
from .models import Feedback

admin.site.register(Book)
admin.site.register(Student)
admin.site.register(IssueBook)
admin.site.register(Feedback)

class StudentAdmin(admin.ModelAdmin):
    list_display=(
        "name",
        "roll_no",
        "course", 
        "email",
        "phone",
        "address"
   )