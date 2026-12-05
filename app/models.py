from django.core.exceptions import ValidationError
from django.db import models


class Student(models.Model):
    name = models.CharField(max_length=80)
    email = models.EmailField(unique=True)

    def __str__(self):
        return self.name


class Course(models.Model):
    LEVELS = [("beginner", "Beginner"), ("intermediate", "Intermediate"), ("advanced", "Advanced")]
    title = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    instructor = models.CharField(max_length=80)
    level = models.CharField(max_length=20, choices=LEVELS, default="beginner")

    def __str__(self):
        return self.title


class Lesson(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="lessons")
    title = models.CharField(max_length=120)
    order = models.PositiveIntegerField(default=1)
    duration_min = models.PositiveIntegerField(default=30)
    content = models.TextField(blank=True)

    class Meta:
        ordering = ["order"]
        constraints = [models.UniqueConstraint(fields=["course", "order"], name="unique_lesson_order")]

    def clean(self):
        if self.duration_min is not None and self.duration_min <= 0:
            raise ValidationError("Lesson duration must be at least one minute.")

    def __str__(self):
        return "%s: %s" % (self.course.title, self.title)


class Enrollment(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="enrollments")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="enrollments")
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["student", "course"], name="unique_enrollment")]

    def __str__(self):
        return "%s in %s" % (self.student.name, self.course.title)

    @property
    def completed_lessons(self):
        return self.progress.filter(completed=True).count()

    @property
    def total_lessons(self):
        return self.course.lessons.count()

    @property
    def percent(self):
        total = self.total_lessons
        return round(self.completed_lessons * 100 / total) if total else 0


class Progress(models.Model):
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name="progress")
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="progress")
    completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["enrollment", "lesson"], name="unique_progress")]

    def clean(self):
        if self.enrollment_id and self.lesson_id and self.lesson.course_id != self.enrollment.course_id:
            raise ValidationError("That lesson is not part of this enrollment.")