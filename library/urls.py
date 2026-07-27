from django.urls import path
from . import views

urlpatterns = [
    # Home
    path("", views.home, name="home"),

    # Authentication
    path("register/", views.register, name="register"),
    path("login/", views.user_login, name="login"),
    path("logout/", views.user_logout, name="logout"),
    path("forgot-password/",views.forgot_password,name="forgot_password"),
    path("profile/",views.profile,name="profile"),
    path("feedback/",views.feedback,name="feedback"),
    path("dashboard/",views.home,name="dashboard"),

    # Books
    path("books/", views.book_list, name="books"),
    path("books/add/", views.add_book, name="add_book"),
    path("books/edit/<int:id>/", views.edit_book, name="edit_book"),
    path("books/delete/<int:id>/", views.delete_book, name="delete_book"),
    path("books/excel/",views.books_excel,name="books_excel"),

    # Students
    path("students/", views.student_list, name="students"),
    path("students/add/", views.add_student, name="add_student"),
    path("students/edit/<int:id>/", views.edit_student, name="edit_student"),
    path("students/delete/<int:id>/", views.delete_student, name="delete_student"),
    path("students/pdf/", views.students_pdf, name="students_pdf"),
    path("student-id/<int:id>/",views.student_id_card,name="student_id_card"),


    # Issue Books
    path("issue-book/", views.issue_book, name="issue_book"),
    path("issued-books/", views.issued_books, name="issued_books"),
    path("return-book/<int:id>/", views.return_book, name="return_book"),
    path('books/pdf/', views.books_pdf, name='books_pdf'),
    path("issued-books/pdf/", views.issued_books_pdf, name="issued_books_pdf"),
    path("favorite/<int:id>/",views.toggle_favorite,name="toggle_favorite"),
]