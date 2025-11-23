import random
from datetime import datetime, timedelta
from faker import Faker
from connect import SessionLocal
from models import Student, Group, Teacher, Course, Grade

# Initialize Faker
fake = Faker()

# Configuration
NUM_GROUPS = 3
NUM_TEACHERS = 5
NUM_STUDENTS = 50
NUM_COURSES = 8
MIN_GRADES_PER_STUDENT = 10
MAX_GRADES_PER_STUDENT = 20


def create_groups(session):
    """Create group records with realistic names and descriptions."""
    group_names = [
        ("Python Developers", "Advanced Python programming group"),
        ("Data Scientists", "Machine learning and data analysis group"),
        ("Web Developers", "Full-stack web development group"),
    ]

    groups = []
    for title, description in group_names[:NUM_GROUPS]:
        group = Group(
            title=title,
            description=description
        )
        groups.append(group)

    session.add_all(groups)
    session.commit()
    print(f" Created {len(groups)} groups")
    return groups


def create_teachers(session):
    """Create teacher records with realistic names."""
    teachers = []
    for _ in range(NUM_TEACHERS):
        teacher = Teacher(
            name=fake.name()
        )
        teachers.append(teacher)

    session.add_all(teachers)
    session.commit()
    print(f" Created {len(teachers)} teachers")
    return teachers


def create_students(session, groups):
    """Create student records with realistic names and ages."""
    students = []
    for _ in range(NUM_STUDENTS):
        student = Student(
            name=fake.name(),
            age=random.randint(18, 35),
            group_id=random.choice(groups).id
        )
        students.append(student)

    session.add_all(students)
    session.commit()
    print(f" Created {len(students)} students")
    return students


def create_courses(session, groups, teachers):
    """Create course records with realistic titles and descriptions."""
    course_data = [
        ("Introduction to Python", "Learn Python programming fundamentals"),
        ("Advanced Algorithms", "Deep dive into data structures and algorithms"),
        ("Web Development with Django", "Build web applications using Django framework"),
        ("Machine Learning Basics", "Introduction to ML concepts and scikit-learn"),
        ("Database Design", "SQL and database architecture principles"),
        ("Cloud Computing", "AWS, Azure, and cloud infrastructure"),
        ("DevOps Practices", "CI/CD, Docker, and Kubernetes"),
        ("Data Visualization", "Creating insights with matplotlib and plotly"),
    ]

    courses = []
    for i, (title, description) in enumerate(course_data[:NUM_COURSES]):
        course = Course(
            title=title,
            description=description,
            group_id=random.choice(groups).id,
            teacher_id=random.choice(teachers).id
        )
        courses.append(course)

    session.add_all(courses)
    session.commit()
    print(f" Created {len(courses)} courses")
    return courses


def create_grades(session, students, courses):
    """Create grade records with random grades and dates."""
    grades = []

    # Date range for grades (last 12 months)
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365)

    for student in students:
        # Each student gets grades for random courses
        num_grades = random.randint(MIN_GRADES_PER_STUDENT, MAX_GRADES_PER_STUDENT)
        student_courses = random.sample(courses, min(num_grades, len(courses)))

        for course in student_courses:
            # Generate multiple grades per course for some students
            grades_per_course = random.randint(1, 3)

            for _ in range(grades_per_course):
                grade = Grade(
                    student_id=student.id,
                    course_id=course.id,
                    grade=random.randint(60, 100),
                    date_recorded=fake.date_time_between(
                        start_date=start_date,
                        end_date=end_date
                    )
                )
                grades.append(grade)

    session.add_all(grades)
    session.commit()
    print(f" Created {len(grades)} grades")
    return grades


def seed_database():
    """Main function to seed the database with fake data."""
    print("\n<1 Starting database seeding...\n")

    # Create a session
    session = SessionLocal()

    try:
        # Clear existing data (optional - uncomment if needed)
        print("Clearing existing data...")
        session.query(Grade).delete()
        session.query(Course).delete()
        session.query(Student).delete()
        session.query(Teacher).delete()
        session.query(Group).delete()
        session.commit()
        print(" Existing data cleared\n")

        # Create data in order (respecting foreign key constraints)
        groups = create_groups(session)
        teachers = create_teachers(session)
        students = create_students(session, groups)
        courses = create_courses(session, groups, teachers)
        grades = create_grades(session, students, courses)

        print("\n Database seeding completed successfully!")
        print(f"\nSummary:")
        print(f"  - Groups: {len(groups)}")
        print(f"  - Teachers: {len(teachers)}")
        print(f"  - Students: {len(students)}")
        print(f"  - Courses: {len(courses)}")
        print(f"  - Grades: {len(grades)}")

    except Exception as e:
        session.rollback()
        print(f"\nL Error during seeding: {e}")
        raise
    finally:
        session.close()


if __name__ == "__main__":
    seed_database()
