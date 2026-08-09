from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import psycopg2
from pydantic import BaseModel
from dotenv import load_dotenv
import os

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],             # Allow all origins
    allow_credentials=False,          # Support cookies/auth headers
    allow_methods=["*"],             # Allow all HTTP methods (GET, POST, etc.)
    allow_headers=["*"],             # Allow all headers
)

#Database connection    
connection = psycopg2.connect(os.getenv("DATABASE_URL"))

cursor = connection.cursor()

#Home route to check if the API is running
@app.get("/")
def home():
    return {"message": "Student Management API is running"}

#Validation for student data coming from the frontend
class Student(BaseModel):
    id: int = None
    name: str = None
    course: str = None

#Get all students
@app.get("/students")
def get_all_students():
    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()
    result = []
    for student in students:
        result.append({
            "id": student[0],
            "name": student[1],
            "course": student[2]
        })
    return result

#Get a single student by ID
@app.get("/students/{id}")
def get_single_student(id: int):
    try:
        cursor.execute("SELECT * FROM students WHERE id = %s", (id,))
        student = cursor.fetchone()
        return{
            "id": student[0],
            "name": student[1],
            "course": student[2]
        }   
    except Exception as e:
        raise HTTPException(status_code=404, detail="Student not found")

#CREATE STUDENT RECORD AND INSERT INTO DATABASE COMING FROM FRONTEND
@app.post("/students")
def create_student_record(student: Student):
    try:
        cursor.execute("INSERT INTO students VALUES (%s, %s, %s)", (student.id, student.name, student.course))
        connection.commit()
        return {"message": "Student record created successfully"}
    except psycopg2.IntegrityError:
        connection.rollback()
        raise HTTPException(status_code=404, detail="Student with this ID already exists")

#Replace student record with new data
@app.put("/students/{id}")
def replace_student_record(id: int, student: Student):
    try:
        cursor.execute("UPDATE students SET id = %s, name = %s, course = %s WHERE id = %s", (student.id, student.name, student.course, id))
        connection.commit()
        if(cursor.rowcount == 0):
            raise HTTPException(status_code=404, detail="Student not found")
        return {"message": "Student record updated successfully"}
    except Exception as e:
        connection.rollback()
        raise HTTPException(status_code=404, detail= "The new ID already exists, please use a different ID")

#Partially update student record with new data
@app.patch("/students/{id}")
def update_student_record(id: int, student: Student):
    if(student.id != None):
        cursor.execute("UPDATE students SET id = %s WHERE id = %s", (student.id, id))
        connection.commit()
    if(student.name != None):
        cursor.execute("UPDATE students SET name = %s WHERE id = %s", (student.name, id))
        connection.commit()
    if(student.course != None):
        cursor.execute("UPDATE students SET course = %s WHERE id = %s", (student.course, id))
    connection.commit()
    return {"message": "Student partial record updated successfully"}

#Delete student record from database
@app.delete("/students/{id}")
def delete_student_record(id: int):
    cursor.execute("DELETE FROM students WHERE id = %s", (id,))
    if(cursor.rowcount == 0):
        raise HTTPException(status_code=404, detail="Already deleted or student not found")
    connection.commit()
    return {"message": "Student record deleted successfully"}

