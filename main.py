from fastapi import FastAPI, HTTPException
from pymongo import MongoClient
from bson import ObjectId

app = FastAPI()

client = MongoClient("mongodb://localhost:27017/")
db = client["courses"]


@app.get("/courses")
def get_courses():
    courses = db.courses.find({}, {"_id": 0})
    return list(courses)



@app.get("/courses/{course_id}")
def get_course(course_id: str):
    course = db.courses.find_one({"_id": ObjectId(course_id)}, {"_id": 0})
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return course


@app.get("/courses/{course_id}/{chapter_index}")
def get_chapter(course_id: str, chapter_index: int):
    course = db.courses.find_one({"_id": ObjectId(course_id)})
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    try:
        return course["chapters"][chapter_index]
    except IndexError:
        raise HTTPException(status_code=404, detail="Chapter not found")



@app.post("/courses/{course_id}/{chapter_index}/rate")
def rate_chapter(course_id: str, chapter_index: int, rating: int):
    if rating not in [1, -1]:
        raise HTTPException(status_code=400, detail="Rating must be 1 or -1")

    course = db.courses.find_one({"_id": ObjectId(course_id)})
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    try:
        chapter = course["chapters"][chapter_index]
    except IndexError:
        raise HTTPException(status_code=404, detail="Chapter not found")

    chapter["rating"]["total"] += rating
    chapter["rating"]["count"] += 1

    db.courses.update_one(
        {"_id": ObjectId(course_id)},
        {"$set": {"chapters": course["chapters"]}}
    )

    return {"message": "Rating updated successfully"}
