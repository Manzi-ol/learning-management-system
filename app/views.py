from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .models import Course, Enrollment, Lesson, Progress, Student


def form_page(request, title, fields, save, cancel):
    if request.method == "POST":
        data = {f["name"]: request.POST.get(f["name"], "").strip() for f in fields}
        try:
            messages.success(request, "Saved successfully.")
            return redirect(save(data))
        except (ValidationError, ValueError, IntegrityError) as exc:
            if hasattr(exc, "messages"):
                message = exc.messages[0]
            elif "UNIQUE constraint failed" in str(exc):
                message = "That record already exists."
            else:
                message = str(exc) or "Please check the form."
            messages.error(request, message)
            for field in fields:
                if field["name"] in data:
                    field["value"] = data[field["name"]]
    return render(request, "form.html", {"title": title, "fields": fields, "cancel": cancel})


def table(request, title, columns, rows, add_url=None, subtitle=""):
    return render(request, "list.html", {"title": title, "columns": columns, "rows": rows,
                                         "add_url": add_url, "subtitle": subtitle})


def home(request):
    return render(request, "index.html", {
        "courses": Course.objects.count(), "students": Student.objects.count(),
        "enrollments": Enrollment.objects.count(), "lessons": Lesson.objects.count(),
        "recent": Course.objects.order_by("-id")[:4],
    })


def courses(request):
    rows = [{"cells": [c.title, c.instructor, c.get_level_display(), c.lessons.count(), c.enrollments.count()],
             "actions": [{"label": "Open", "url": "/courses/%s/" % c.slug}]}
            for c in Course.objects.order_by("title")]
    return table(request, "Courses", ["Course", "Instructor", "Level", "Lessons", "Enrolled"], rows,
                 "/courses/new/", "Short courses open for enrollment.")


def course_new(request):
    fields = [
        {"name": "title", "label": "Course title", "required": True},
        {"name": "slug", "label": "URL slug", "required": True},
        {"name": "instructor", "label": "Instructor", "required": True},
        {"name": "level", "label": "Level", "type": "select", "options": [
            {"value": "beginner", "label": "Beginner", "selected": True},
            {"value": "intermediate", "label": "Intermediate"}, {"value": "advanced", "label": "Advanced"}]},
        {"name": "description", "label": "Description", "type": "textarea"},
    ]

    def save(data):
        course = Course(**data)
        course.full_clean()
        course.save()
        return "/courses/%s/" % course.slug
    return form_page(request, "New course", fields, save, "/courses/")


def course_detail(request, slug):
    course = get_object_or_404(Course, slug=slug)
    return render(request, "course_detail.html", {
        "course": course, "lessons": course.lessons.order_by("order"),
        "enrollments": course.enrollments.select_related("student").order_by("student__name"),
        "students": Student.objects.order_by("name"),
    })


def lesson_new(request, slug):
    course = get_object_or_404(Course, slug=slug)
    fields = [
        {"name": "title", "label": "Lesson title", "required": True},
        {"name": "order", "label": "Order", "type": "number", "value": str(course.lessons.count() + 1)},
        {"name": "duration_min", "label": "Duration (minutes)", "type": "number", "value": "30"},
        {"name": "content", "label": "Lesson notes", "type": "textarea"},
    ]

    def save(data):
        lesson = Lesson(course=course, title=data["title"], order=int(data["order"] or 1),
                        duration_min=int(data["duration_min"] or 30), content=data["content"])
        lesson.full_clean()
        lesson.save()
        return "/courses/%s/" % course.slug
    return form_page(request, "Add lesson to %s" % course.title, fields, save, "/courses/%s/" % course.slug)


def enroll(request, slug):
    course = get_object_or_404(Course, slug=slug)
    if request.method == "POST":
        try:
            enrollment = Enrollment(student_id=request.POST.get("student") or None, course=course)
            enrollment.full_clean()
            enrollment.save()
            messages.success(request, "Enrolled successfully.")
            return redirect("/learn/%s/" % enrollment.pk)
        except (ValidationError, ValueError, IntegrityError):
            messages.error(request, "That student is already enrolled in this course.")
    return redirect("/courses/%s/" % course.slug)


def students(request):
    rows = [{"cells": [s.name, s.email, s.enrollments.count()],
             "actions": [{"label": "Open", "url": "/students/%s/" % s.pk}]}
            for s in Student.objects.order_by("name")]
    return table(request, "Students", ["Name", "Email", "Courses"], rows, "/students/new/",
                 "Learners and their course load.")


def student_new(request):
    fields = [{"name": "name", "label": "Full name", "required": True},
              {"name": "email", "label": "Email", "type": "email", "required": True}]

    def save(data):
        student = Student(**data)
        student.full_clean()
        student.save()
        return "/students/%s/" % student.pk
    return form_page(request, "New student", fields, save, "/students/")


def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)
    enrollments = student.enrollments.select_related("course").order_by("course__title")
    return render(request, "student_detail.html", {"student": student, "enrollments": enrollments,
                                                   "courses": Course.objects.order_by("title")})


def learn(request, pk):
    enrollment = get_object_or_404(Enrollment.objects.select_related("course", "student"), pk=pk)
    lessons = enrollment.course.lessons.order_by("order")
    done = {p.lesson_id for p in enrollment.progress.filter(completed=True)}
    rows = [{"lesson": lesson, "done": lesson.pk in done} for lesson in lessons]
    return render(request, "learn.html", {"enrollment": enrollment, "rows": rows,
                                          "percent": enrollment.percent, "done": len(done),
                                          "total": lessons.count()})


def toggle_lesson(request, pk, lesson_id):
    enrollment = get_object_or_404(Enrollment.objects.select_related("course"), pk=pk)
    lesson = get_object_or_404(Lesson, pk=lesson_id, course=enrollment.course)
    if request.method == "POST":
        progress, _ = Progress.objects.get_or_create(enrollment=enrollment, lesson=lesson)
        progress.completed = not progress.completed
        progress.completed_at = timezone.now() if progress.completed else None
        progress.save()
    return redirect("/learn/%s/" % enrollment.pk)