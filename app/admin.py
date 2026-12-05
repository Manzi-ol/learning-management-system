from django.contrib import admin

from .models import Course, Enrollment, Lesson, Progress, Student

admin.site.register([Student, Course, Lesson, Enrollment, Progress])