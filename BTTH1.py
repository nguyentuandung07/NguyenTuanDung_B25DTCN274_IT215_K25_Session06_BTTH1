from fastapi import FastAPI, HTTPException, Query, Path
from pydantic import BaseModel, Field
from typing import List, Optional

app = FastAPI(title="Course Management API")

courses_db = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {
        "id": 2,
        "code": "API101",
        "name": "FastAPI Basic",
        "duration": 24,
        "fee": 2500000,
    },
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000},
]


class CourseBase(BaseModel):
    code: str
    name: str = Field(..., min_length=1, description="Tên khóa học không được rỗng")
    duration: int = Field(..., gt=0, description="Thời lượng phải lớn hơn 0")
    fee: int = Field(..., ge=0, description="Học phí phải lớn hơn hoặc bằng 0")


class CourseCreate(CourseBase):
    pass


class Course(CourseBase):
    id: int


def get_course_by_id(course_id: int):
    for course in courses_db:
        if course["id"] == course_id:
            return course
    return None


def check_code_exists(code: str, exclude_id: int = None):
    for course in courses_db:
        if course["code"] == code:
            if exclude_id is None or course["id"] != exclude_id:
                return True
    return False


@app.post("/courses", response_model=Course, status_code=201)
def create_course(course: CourseCreate):
    if check_code_exists(course.code):
        raise HTTPException(status_code=400, detail="Course code already exists")

    new_id = max([c["id"] for c in courses_db], default=0) + 1
    new_course = course.model_dump()
    new_course["id"] = new_id

    courses_db.append(new_course)
    return new_course


@app.get("/courses", response_model=List[Course])
def get_courses(
    keyword: Optional[str] = Query(None, description="Tìm theo tên hoặc mã khóa học"),
    min_fee: Optional[int] = Query(
        None, description="Học phí từ mức này trở lên", ge=0
    ),
    max_fee: Optional[int] = Query(
        None, description="Học phí nhỏ hơn hoặc bằng mức này", ge=0
    ),
):
    result = courses_db.copy()

    if keyword:
        kw = keyword.lower()
        result = [
            c for c in result if kw in c["name"].lower() or kw in c["code"].lower()
        ]

    if min_fee is not None:
        result = [c for c in result if c["fee"] >= min_fee]

    if max_fee is not None:
        result = [c for c in result if c["fee"] <= max_fee]

    return result


@app.get("/courses/{course_id}", response_model=Course)
def get_course(course_id: int = Path(..., description="ID của khóa học")):
    course = get_course_by_id(course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return course


@app.put("/courses/{course_id}", response_model=Course)
def update_course(course_id: int, updated_course: CourseCreate):
    course = get_course_by_id(course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    if check_code_exists(updated_course.code, exclude_id=course_id):
        raise HTTPException(status_code=400, detail="Course code already exists")

    course.update(updated_course.model_dump())
    return course


@app.delete("/courses/{course_id}", status_code=200)
def delete_course(course_id: int):
    course = get_course_by_id(course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    courses_db.remove(course)
    return {"message": f"Course with ID {course_id} has been deleted"}
