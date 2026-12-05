from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from .models import Course, Enrollment, Lesson, Progress, Student


class LmsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.student = Student.objects.create(name="Eric", email="eric@example.rw")
        cls.course = Course.objects.create(title="Web Basics", slug="web-basics", instructor="Aline", level="beginner")
        cls.first = Lesson.objects.create(course=cls.course, title="HTML", order=1, duration_min=30)
        cls.second = Lesson.objects.create(course=cls.course, title="CSS", order=2, duration_min=45)

    def test_pages_render(self):
        enrollment = Enrollment.objects.create(student=self.student, course=self.course)
        for url in ["/", "/courses/", "/courses/web-basics/", "/students/", "/students/%s/" % self.student.pk,
                    "/learn/%s/" % enrollment.pk, "/courses/new/"]:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_create_course(self):
        response = self.client.post("/courses/new/", {"title": "Data Skills", "slug": "data-skills",
                                                      "instructor": "Jean", "level": "beginner", "description": "Intro"})
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Course.objects.filter(slug="data-skills").exists())

    def test_enroll_and_duplicate(self):
        self.client.post("/courses/web-basics/enroll/", {"student": self.student.pk})
        self.assertEqual(Enrollment.objects.count(), 1)
        self.client.post("/courses/web-basics/enroll/", {"student": self.student.pk})
        self.assertEqual(Enrollment.objects.count(), 1)

    def test_lesson_completion_percentage(self):
        enrollment = Enrollment.objects.create(student=self.student, course=self.course)
        self.assertEqual(enrollment.percent, 0)
        self.client.post("/learn/%s/lessons/%s/toggle/" % (enrollment.pk, self.first.pk))
        self.assertEqual(enrollment.percent, 50)
        self.assertEqual(Progress.objects.filter(completed=True).count(), 1)
        self.client.post("/learn/%s/lessons/%s/toggle/" % (enrollment.pk, self.second.pk))
        self.assertEqual(enrollment.percent, 100)

    def test_toggle_off(self):
        enrollment = Enrollment.objects.create(student=self.student, course=self.course)
        url = "/learn/%s/lessons/%s/toggle/" % (enrollment.pk, self.first.pk)
        self.client.post(url)
        self.client.post(url)
        self.assertEqual(enrollment.percent, 0)

    def test_lesson_from_other_course_rejected(self):
        other = Course.objects.create(title="Other", slug="other", instructor="X")
        lesson = Lesson.objects.create(course=other, title="Nope", order=1)
        enrollment = Enrollment.objects.create(student=self.student, course=self.course)
        response = self.client.post("/learn/%s/lessons/%s/toggle/" % (enrollment.pk, lesson.pk))
        self.assertEqual(response.status_code, 404)

    def test_invalid_lesson_duration(self):
        response = self.client.post("/courses/web-basics/lessons/new/", {
            "title": "Bad", "order": "3", "duration_min": "0", "content": ""})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.course.lessons.count(), 2)

    def test_seed_is_idempotent(self):
        out = StringIO()
        call_command("seed", stdout=out)
        first = Lesson.objects.count()
        call_command("seed", stdout=out)
        self.assertEqual(Lesson.objects.count(), first)
        self.assertGreaterEqual(Course.objects.count(), 3)