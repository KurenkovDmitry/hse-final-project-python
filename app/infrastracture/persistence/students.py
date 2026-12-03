"""Операции для студентов."""

import csv
from collections.abc import Callable, Iterable
from pathlib import Path
from uuid import uuid4

from sqlalchemy import Engine, delete, func, select
from sqlalchemy.orm import Session

from app.application.student_input import StudentInput
from app.domain.entities.student import Base, Student, StudentRevision

CSV_FIELDS = (
    "Фамилия",
    "Имя",
    "Факультет",
    "Курс",
    "Оценка",
)


class StudentRepository:
    """insert + select."""

    def __init__(self, session: Callable[[], Session]) -> None:
        """Инициализация."""
        self.session = session

    def create_tables(self, engine: Engine) -> None:
        """Создание таблиц."""
        Base.metadata.create_all(engine)

    def insert_student(self, student: Student) -> Student:
        """Добавление студента."""
        with self.session() as session:
            session.add(student)
            session.merge(StudentRevision(id=1, version=uuid4().hex))
            session.commit()
            session.refresh(student)
            return student

    def insert_students(self, students: Iterable[Student]) -> int:
        """Добавление ряда студентов."""
        students_to_ins = list(students)
        with self.session() as session:
            for student in students_to_ins:
                session.add(student)
            session.merge(StudentRevision(id=1, version=uuid4().hex))
            session.commit()
        return len(students_to_ins)

    def load_csv(self, csv_path: Path) -> int:
        """Загрузка из файла."""
        students: list[Student] = []
        with csv_path.open(encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)
            if tuple(reader.fieldnames or ()) != CSV_FIELDS:
                message = "В CSV не студенты"
                raise ValueError(message)
            for row in reader:
                if None in row or any(
                    values is None for values in row.values()
                ):
                    message = "Invalid CSV row"
                    raise ValueError(message)
                student = StudentInput(
                    last_name=row["Фамилия"],
                    first_name=row["Имя"],
                    faculty=row["Факультет"],
                    course=row["Курс"],
                    grade=int(row["Оценка"]),
                )
                students.append(Student(**student.model_dump()))
        if not students:
            message = "Invalid CSV row"
            raise ValueError(message)
        return self.insert_students(students)

    def get_student(self, student_id: int) -> Student | None:
        """Получение данных студента."""
        with self.session() as session:
            return session.get(Student, student_id)

    def list_students(self, limit: int, offset: int) -> list[Student]:
        """Возврат стуентов с пагинацией."""
        with self.session() as session:
            query = (
                select(Student)
                .order_by(Student.id)
                .limit(limit)
                .offset(offset)
            )
            return list(session.scalars(query))

    def update_student(
        self, student_id: int, fields: dict[str, str | int]
    ) -> Student | None:
        """Обновление данных студента."""
        with self.session() as session:
            student = session.get(Student, student_id)
            if student is None:
                return None
            for field, value in fields.items():
                setattr(student, field, value)
            session.merge(StudentRevision(id=1, version=uuid4().hex))
            session.commit()
            session.refresh(student)
            return student

    def delete_student(self, student_id: int) -> bool:
        """Удаление студента."""
        with self.session() as session:
            student = session.get(Student, student_id)
            if student is None:
                return False
            session.delete(student)
            session.merge(StudentRevision(id=1, version=uuid4().hex))
            session.commit()
            return True

    def select_by_faculty(self, faculty: str) -> list[Student]:
        """Студенты по факультативу."""
        with self.session() as session:
            return list(
                session.scalars(
                    select(Student)
                    .where(Student.faculty == faculty)
                    .order_by(Student.id)
                )
            )

    def select_unique_courses(self) -> list[str]:
        """Уникальные курсы."""
        with self.session() as session:
            return list(
                session.scalars(
                    select(Student.course).distinct().order_by(Student.course)
                )
            )

    def select_by_course_below_grade(
        self, course: str, maximum_grade: int = 30
    ) -> list[Student]:
        """Студенты с оценкой ниже заданной."""
        with self.session() as session:
            return list(
                session.scalars(
                    select(Student)
                    .where(
                        Student.course == course,
                        Student.grade < maximum_grade,
                    )
                    .order_by(Student.id)
                )
            )

    def select_average_by_faculty(self, faculty: str) -> float | None:
        """Срений бал в условияъ факультета."""
        with self.session() as session:
            average = session.scalar(
                select(func.avg(Student.grade)).where(
                    Student.faculty == faculty
                )
            )
            return float(average) if average is not None else None

    def cache_revision(self) -> str:
        """Версии для ключей кеша."""
        with self.session() as session:
            return session.scalar(select(StudentRevision.version)) or "empty"

    def delete_students(self, student_ids: list[int]) -> int:
        """Удалить сущ. id."""
        with self.session() as session:
            deleted_ids = session.scalars(
                delete(Student)
                .where(Student.id.in_(student_ids))
                .returning(Student.id)
            ).all()
            session.merge(StudentRevision(id=1, version=uuid4().hex))
            session.commit()
            return len(deleted_ids)
