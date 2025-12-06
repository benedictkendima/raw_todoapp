from fastapi import APIRouter, HTTPException, status
from app.database import db
from ..models.todos import Todo
import pymysql

router = APIRouter(prefix="/todos", tags=["Todos"])

@router.post("/{user_id}")
def create_todo(user_id: int, todo: Todo):
    try:
        with db.get_cursor() as cursor:
            sql = "INSERT INTO todos (user_id, title, completed) VALUES (%s, %s, %s)"
            cursor.execute(sql, (user_id, todo.title, todo.completed))
            return {"message": "Todo created successfully"}
    except pymysql.MySQLError as e:
        db.connection.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    
@router.get("/", status_code=200)
def get_todos():
    with db.get_cursor() as cursor:
        cursor.execute("SELECT * FROM todos")
        todos = cursor.fetchall()
    return {"todos": todos}