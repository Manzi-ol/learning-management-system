from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("courses/", views.courses, name="courses"),
    path("courses/new/", views.course_new, name="course_new"),
    path("courses/<slug:slug>/", views.course_detail, name="course_detail"),
    path("courses/<slug:slug>/lessons/new/", views.lesson_new, name="lesson_new"),
    path("courses/<slug:slug>/enroll/", views.enroll, name="enroll"),
    path("students/", views.students, name="students"),
    path("students/new/", views.student_new, name="student_new"),
    path("students/<int:pk>/", views.student_detail, name="student_detail"),
    path("learn/<int:pk>/", views.learn, name="learn"),
    path("learn/<int:pk>/lessons/<int:lesson_id>/toggle/", views.toggle_lesson, name="toggle_lesson"),
]