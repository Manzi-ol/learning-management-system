from django.core.management.base import BaseCommand

from app.models import Course, Enrollment, Lesson, Progress, Student


class Command(BaseCommand):
    help = "Create demo LMS data."

    def handle(self, *args, **options):
        courses = []
        for title, slug, instructor, level, description in [
            ("Web Basics", "web-basics", "Aline Uwase", "beginner", "HTML, CSS and the web."),
            ("Python for Data", "python-for-data", "Patrick Habimana", "intermediate", "Python, files and charts."),
            ("Small Business Finance", "small-business-finance", "Diane Mukamana", "beginner", "Bookkeeping basics."),
        ]:
            course, _ = Course.objects.get_or_create(slug=slug, defaults={
                "title": title, "instructor": instructor, "level": level, "description": description})
            courses.append(course)
        lesson_sets = [
            [("How the web works", 25), ("HTML structure", 40), ("CSS layout", 45), ("Publish a page", 30)],
            [("Python refresher", 35), ("Reading CSV files", 40), ("Cleaning data", 45), ("Simple charts", 30)],
            [("Why keep records", 20), ("Income and expenses", 35), ("Monthly close", 40), ("Cash flow", 30)],
        ]
        for course, items in zip(courses, lesson_sets):
            for index, (title, duration) in enumerate(items, start=1):
                Lesson.objects.get_or_create(course=course, order=index, defaults={
                    "title": title, "duration_min": duration, "content": "Notes for %s." % title})
        students = []
        for index, name in enumerate(["Eric Niyonzima", "Diane Mukamana", "Jean Bosco", "Claudine Uwera",
                                      "Alice Ingabire", "Samuel Mugisha"]):
            student, _ = Student.objects.get_or_create(email="learner%d@example.rw" % (index + 1),
                                                       defaults={"name": name})
            students.append(student)
        for index, student in enumerate(students):
            for course in courses[: 1 + index % 2]:
                enrollment, _ = Enrollment.objects.get_or_create(student=student, course=course)
                for lesson in course.lessons.order_by("order")[: index % 3]:
                    Progress.objects.get_or_create(enrollment=enrollment, lesson=lesson,
                                                   defaults={"completed": True})
        self.stdout.write("Seeded %d courses and %d students." % (Course.objects.count(), Student.objects.count()))