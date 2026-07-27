from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from .models import Book, Student, IssueBook
from .forms import RegisterForm, BookForm, StudentForm, IssueBookForm
from django.db.models import Q
from django.db.models import Sum
from django.http import HttpResponse
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from django.utils import timezone
from datetime import date
from django.contrib import messages
from datetime import date, timedelta
from django.shortcuts import get_object_or_404,redirect
from django.http import HttpResponse
import openpyxl
from .models import Feedback
from django.db.models import Count

# Home Page

def home(request):

    total_books = Book.objects.count()

    total_students = Student.objects.count()

    issued_books = IssueBook.objects.filter(
        returned_at__isnull=True
    ).count()

    returned_books = IssueBook.objects.filter(
        returned_at__isnull=False
    ).count()

    available_books = Book.objects.aggregate(
        total=Sum("available")
    )["total"] or 0

    recent_books = IssueBook.objects.select_related(
        "student",
        "book"
    ).order_by("-issue_date")[:5]

    today = date.today()

    context = {

        "total_books": total_books,
        "total_students": total_students,
        "issued_books": issued_books,
        "returned_books": returned_books,
        "available_books": available_books,
        "recent_books": recent_books,
        "today": today,

    }

    return render(
        request,
        "home.html",
        context
    )
# Register
def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data["password"])
            user.save()

            return redirect("login")

    else:
        form = RegisterForm()

    return render(request, "register.html", {"form": form})


# Login
def user_login(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect("home")
        else:
            return render(request, "login.html", {"error": "Invalid Username or Password"})

    return render(request, "login.html")


# Logout
def user_logout(request):
    logout(request)
    return redirect("home")


# ---------------- BOOKS ---------------- #
@login_required
def book_list(request):
    query = request.GET.get("q")

    if query:
        books = Book.objects.filter(
            Q(title__icontains=query) |
            Q(author__icontains=query) |
            Q(category__icontains=query) |
            Q(isbn__icontains=query)
        )
    else:
        books = Book.objects.all()

    return render(request, "books.html", {
        "books": books,
        "query": query
    })


def add_book(request):
    if request.method == "POST":
        form = BookForm(request.POST,request.FILES)

        if form.is_valid():
            book = form.save(commit=False)
            book.available = book.quantity
            book.save()

            messages.success(request,"Book added successfully!")

            return redirect("books")

    else:
        form = BookForm()

    return render(request, "add_book.html", {"form": form})


def edit_book(request, id):
    book = Book.objects.get(id=id)

    if request.method == "POST":
        form = BookForm(request.POST,request.FILES, instance=book)

        if form.is_valid():
            form.save()
            return redirect("books")

    else:
        form = BookForm(instance=book)

    return render(request, "add_book.html", {"form": form})


def delete_book(request, id):
    book = Book.objects.get(id=id)
    book.delete()

    return redirect("books")


# ---------------- STUDENTS ---------------- #
@login_required
def student_list(request):
    query = request.GET.get("q")

    if query:
        students = Student.objects.filter(
            Q(name__icontains=query) |
            Q(email__icontains=query) |
            Q(phone__icontains=query)
        )
    else:
        students = Student.objects.all()

    return render(request, "students.html", {
        "students": students,
        "query": query,
    })


def add_student(request):
    if request.method == "POST":
        form = StudentForm(request.POST, request.FILES)

        if form.is_valid():
            form.save()
            return redirect("students")

    else:
        form = StudentForm()
        
        messages.success(request,"Student added succesfully!")

    return render(request, "add_student.html", {"form": form})

def edit_student(request, id):
    student = Student.objects.get(id=id)

    if request.method == "POST":
        form = StudentForm(request.POST, request.FILES, instance=student)

        if form.is_valid():
            form.save()
            return redirect("students")

    else:
        form = StudentForm(instance=student)

    return render(request, "add_student.html", {"form": form})

def delete_student(request, id):
    student = Student.objects.get(id=id)
    student.delete()
    return redirect("students")

# ---------------- ISSUE BOOK ---------------- #
@login_required
def issue_book(request):
    if request.method == "POST":
        form = IssueBookForm(request.POST)

        if form.is_valid():
            issue = form.save(commit=False)

            if issue.book.available > 0:
                issue.book.available -= 1
                issue.book.save()

                issue.save()

                return redirect("issued_books")
            else:
                return render(
                    request,
                    "issue_book.html",
                    {
                        "form": form,
                        "error": "Book is not available."
                    },
                )

    else:
        form = IssueBookForm()

        messages.success(request,"Book issued successfully")

    return render(request, "issue_book.html", {"form": form})

@login_required
def issued_books(request):

    query = request.GET.get("q", "")

    issues = IssueBook.objects.all()

    if query:

        issues = issues.filter(

            Q(student__name__icontains=query) |
            Q(book__title__icontains=query)

        )

    overdue_count = 0
    upcoming_returns = []

    for issue in issues:

        # Overdue books

        if issue.due_date < date.today():

            overdue_count += 1

        # Books due in next 2 days

        days_left = (issue.due_date - date.today()).days

        if 0 <= days_left <= 2:

            upcoming_returns.append(issue)

    context = {

        "issues": issues,
        "query": query,
        "overdue_count": overdue_count,
        "upcoming_returns": upcoming_returns,

    }

    return render(
        request,
        "issued_books.html",
        context
    )

def return_book(request, id):

    issue = get_object_or_404(IssueBook, id=id)

    issue.returned_at = timezone.now()

    issue.book.available += 1
    issue.book.save()

    issue.save()

    return redirect('issued_books')

def books_pdf(request):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="books_report.pdf"'

    p = canvas.Canvas(response)

    p.setFont("Helvetica-Bold", 18)
    p.drawString(180, 800, "Library Books Report")

    p.setFont("Helvetica", 12)

    y = 760

    books = Book.objects.all()

    for book in books:
        p.drawString(
            40,
            y,
            f"{book.id}. {book.title} | {book.author} | Qty: {book.quantity} | Available: {book.available}"
        )

        y -= 20

        if y < 50:
            p.showPage()
            y = 800
            p.setFont("Helvetica", 12)

    p.save()

    return response

def issued_books_pdf(request):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="issued_books_report.pdf"'

    p = canvas.Canvas(response)

    p.setFont("Helvetica-Bold", 18)
    p.drawString(150, 800, "Issued Books Report")

    p.setFont("Helvetica", 12)

    y = 760

    issues = IssueBook.objects.all()

    for issue in issues:
        fine = issue.fine()

        p.drawString(
            30,
            y,
            f"Student: {issue.student.name}"
        )

        y -= 18

        p.drawString(
            30,
            y,
            f"Book: {issue.book.title}"
        )

        y -= 18

        p.drawString(
            30,
            y,
            f"Issue: {issue.issue_date}   Due: {issue.due_date}   Fine: ₹{fine}"
        )

        y -= 30

        if y < 60:
            p.showPage()
            p.setFont("Helvetica", 12)
            y = 800

    p.save()

    return response

def students_pdf(request):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="students_report.pdf"'

    p = canvas.Canvas(response)

    p.setFont("Helvetica-Bold", 18)
    p.drawString(180, 800, "Students Report")

    p.setFont("Helvetica", 12)

    y = 760

    students = Student.objects.all()

    for student in students:

        p.drawString(
            30,
            y,
            f"{student.id}. {student.name} | {student.email} | {student.phone}"
        )

        y -= 20

        if y < 50:
            p.showPage()
            p.setFont("Helvetica", 12)
            y = 800

    p.save()

    return response

def user_login(request):

    if request.method == "POST":

        username = request.POST["username"]
        password = request.POST["password"]

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user:
            login(request, user)
            return redirect("home")

    return render(request, "login.html")

def register(request):

    if request.method == "POST":

        username = request.POST["username"]
        email = request.POST["email"]
        password = request.POST["password"]

        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        return redirect("login")

    return render(request, "register.html")


def forgot_password(request):

    if request.method == "POST":

        username = request.POST["username"]
        new_password = request.POST["new_password"]

        try:

            user = User.objects.get(username=username)

            user.set_password(new_password)

            user.save()

            messages.success(
                request,
                "Password changed successfully!"
            )

            return redirect("login")

        except User.DoesNotExist:

            messages.error(
                request,
                "User not found!"
            )

    return render(
        request,
        "forgot_password.html"
    )

@login_required
def books_excel(request):

    workbook = openpyxl.Workbook()

    sheet = workbook.active

    sheet.title = "Books"

    sheet.append([
        "ID",
        "Title",
        "Author",
        "ISBN",
        "Category",
        "Quantity",
        "Available"
    ])

    books = Book.objects.all()

    for book in books:

        sheet.append([
            book.id,
            book.title,
            book.author,
            book.isbn,
            book.category,
            book.quantity,
            book.available
        ])

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

    response['Content-Disposition'] = (
        'attachment; filename=books.xlsx'
    )

    workbook.save(response)

    return response

def toggle_favorite(request, id):

    book = get_object_or_404(Book, id=id)

    book.is_favorite = not book.is_favorite

    book.save()

    return redirect('books')

@login_required
def profile(request):
    return render(request,"profile.html")


@login_required
def feedback(request):

    if request.method == "POST":

        message = request.POST["message"]

        Feedback.objects.create(

            user=request.user,

            message=message

        )

        messages.success(
            request,
            "Feedback submitted successfully!"
        )

        return redirect("feedback")

    feedbacks = Feedback.objects.all().order_by(
        "-created_at"
    )

    return render(

        request,

        "feedback.html",

        {

            "feedbacks": feedbacks

        }

    )

@login_required
def student_id_card(request, id):

    student = get_object_or_404(
        Student,
        id=id
    )

    return render(

        request,

        "student_id_card.html",

        {

            "student": student

        }

    )