import os

from dotenv import load_dotenv
from sqlalchemy import func, desc, select
from pprint import pprint

from connect import get_db
from models import Student, Group, Teacher, Course, Grade

# Load environment variables from .env file
load_dotenv()


def display_all_data():
    """Display all data from the database using get_db()."""
    # Get database session using get_db() generator
    db_generator = get_db()
    session = next(db_generator)

    try:
        best_students = session.query(Student.name, func.avg(Grade.grade).label('avg_grade')).join(Grade.student).group_by(Student.id).order_by(desc(func.avg(Grade.grade))).limit(5).all()
        best_students_dict = [row._asdict() for row in best_students]
        print("🏆 TOP 5 STUDENTS BY AVERAGE GRADE:")
        for student in best_students_dict:
            pprint(f"Student: {student['name']}, Average Grade: {student['avg_grade']:.2f}")
        print("\n" + "="*50 + "\n")

        best_student_in_subject = session.query(Student.name, Course.title.label('course_title'), func.avg(Grade.grade).label('avg_grade')).join(Grade.student).join(Grade.course).group_by(Student.id, Course.id).where(Course.id == 3).order_by(Course.id, desc(func.avg(Grade.grade))).distinct(Course.id).first()
        print(f"🏅 BEST STUDENT IN {best_student_in_subject[1]}")
        pprint(f"Student: {best_student_in_subject[0]}, Average Grade: {best_student_in_subject[2]:.2f}")
        print("\n" + "="*50 + "\n")

        course_id = 1
        avg_group_grade_in_subject = session.query(
            Group.title.label('group_title'),
            Course.title.label('course_title'),
            func.avg(Grade.grade).label('avg_grade')
        ).select_from(Grade).join(Grade.student).join(Student.group).join(Grade.course).where(Course.id == course_id).group_by(Group.id, Course.id).order_by(desc(func.avg(Grade.grade))).all()

        if avg_group_grade_in_subject:
            print(f"🎓 AVERAGE GROUP GRADES IN {avg_group_grade_in_subject[0].course_title}")
            for row in avg_group_grade_in_subject:
                pprint(f"Group: {row.group_title}, Average Grade: {row.avg_grade:.2f}")
            print("\n" + "="*50 + "\n")

        overall_avg_grade = session.query(func.avg(Grade.grade).label('overall_avg')).scalar()
        print("📊 OVERALL AVERAGE GRADE (ALL STUDENTS, ALL COURSES)")
        pprint(f"Average Grade: {overall_avg_grade:.2f}")
        print("\n" + "="*50 + "\n")

        teacher_id = 1
        teacher_courses = session.query(
            Teacher.name.label('teacher_name'),
            Course.title.label('course_title')
        ).select_from(Course).join(Course.teacher).where(Teacher.id == teacher_id).all()

        if teacher_courses:
            print(f"📚 COURSES TAUGHT BY {teacher_courses[0].teacher_name}")
            for row in teacher_courses:
                pprint(f"Course: {row.course_title}")
            print("\n" + "="*50 + "\n")

        group_id = 1
        students_in_group = session.query(
            Group.title.label('group_title'),
            Student.name.label('student_name')
        ).select_from(Student).join(Student.group).where(Group.id == group_id).all()

        if students_in_group:
            print(f"👥 STUDENTS IN GROUP {students_in_group[0].group_title}")
            for row in students_in_group:
                pprint(f"Student: {row.student_name}")
            print("\n" + "="*50 + "\n")

        group_id = 1
        course_id = 2
        grades_in_group_by_course = session.query(
            Group.title.label('group_title'),
            Course.title.label('course_title'),
            Student.name.label('student_name'),
            Grade.grade,
            Grade.date_recorded
        ).select_from(Grade).join(Grade.student).join(Student.group).join(Grade.course).where(
            Group.id == group_id, Course.id == course_id
        ).order_by(Student.name, Grade.date_recorded).all()

        if grades_in_group_by_course:
            print(f"📋 GRADES IN GROUP {grades_in_group_by_course[0].group_title} FOR {grades_in_group_by_course[0].course_title}")
            for row in grades_in_group_by_course:
                pprint(f"Student: {row.student_name}, Grade: {row.grade}, Date: {row.date_recorded.strftime('%Y-%m-%d')}")
            print("\n" + "="*50 + "\n")

        teacher_id = 1
        avg_grade_by_teacher = session.query(
            Teacher.name.label('teacher_name'),
            func.avg(Grade.grade).label('avg_grade')
        ).select_from(Grade).join(Grade.course).join(Course.teacher).where(
            Teacher.id == teacher_id
        ).group_by(Teacher.id).first()

        if avg_grade_by_teacher:
            print(f"👨‍🏫 AVERAGE GRADE BY TEACHER {avg_grade_by_teacher.teacher_name}")
            pprint(f"Average Grade: {avg_grade_by_teacher.avg_grade:.2f}")
            print("\n" + "="*50 + "\n")

         student_id = 1
        student_courses = session.query(
            Student.name.label('student_name'),
            Course.title.label('course_title')
        ).select_from(Grade).join(Grade.student).join(Grade.course).where(
            Student.id == student_id
        ).distinct().all()

        if student_courses:
            print(f"📖 COURSES ATTENDED BY {student_courses[0].student_name}")
            for row in student_courses:
                pprint(f"Course: {row.course_title}")
            print("\n" + "="*50 + "\n")

        # Список курсів, які певному студенту читає певний викладач
        student_id = 1
        teacher_id = 2
        courses_by_teacher_for_student = session.query(
            Student.name.label('student_name'),
            Teacher.name.label('teacher_name'),
            Course.title.label('course_title')
        ).select_from(Grade).join(Grade.student).join(Grade.course).join(Course.teacher).where(
            Student.id == student_id, Teacher.id == teacher_id
        ).distinct().all()

        if courses_by_teacher_for_student:
            print(f"📚 COURSES FOR STUDENT {courses_by_teacher_for_student[0].student_name} TAUGHT BY {courses_by_teacher_for_student[0].teacher_name}")
            for row in courses_by_teacher_for_student:
                pprint(f"Course: {row.course_title}")
            print("\n" + "="*50 + "\n")


    except Exception as e:
        print(f"\n❌ Error querying database: {e}")
        raise
    finally:
        # Properly close the generator
        try:
            next(db_generator)
        except StopIteration:
            pass


if __name__ == "__main__":
    display_all_data()
