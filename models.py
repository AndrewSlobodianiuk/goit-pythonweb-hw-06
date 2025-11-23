from sqlalchemy import ForeignKey, String, Integer, func, DateTime
from sqlalchemy.orm import DeclarativeBase, relationship, Mapped, mapped_column, validates


class Base(DeclarativeBase):
    pass

class Student(Base):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    age: Mapped[int] = mapped_column(Integer, nullable=False)
    group_id: Mapped[int] = mapped_column(ForeignKey('groups.id', ondelete="SET NULL"), index=True)

    group: Mapped['Group'] = relationship(back_populates="students")
    grades: Mapped[list["Grade"]] = relationship(back_populates="student")

    @validates('age')
    def validate_age(self, key, value: int) -> int:
        if value < 0:
            raise ValueError("Age cannot be negative")
        return value

class Group(Base):
    __tablename__ = "groups"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=True)

    students: Mapped[list["Student"]] = relationship(back_populates="group")
    courses: Mapped[list["Course"]] = relationship(back_populates="group")

class Teacher(Base):
    __tablename__ = "teachers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)

    courses: Mapped[list["Course"]] = relationship(back_populates="teacher")

class Course(Base):
    __tablename__ = "courses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=True)
    group_id: Mapped[int] = mapped_column(ForeignKey('groups.id'), index=True)
    teacher_id: Mapped[int] = mapped_column(ForeignKey('teachers.id'), index=True)

    group: Mapped['Group'] = relationship(back_populates="courses")
    teacher: Mapped['Teacher'] = relationship(back_populates="courses")
    grades: Mapped[list["Grade"]] = relationship(back_populates="course")


class Grade(Base):
    __tablename__ = "grades"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey('students.id', ondelete='CASCADE'), index=True)
    course_id: Mapped[int] = mapped_column(ForeignKey('courses.id'), index=True)
    grade: Mapped[int] = mapped_column(Integer, nullable=False)
    date_recorded: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now())

    student: Mapped['Student'] = relationship(back_populates="grades")
    course: Mapped['Course'] = relationship(back_populates="grades")








