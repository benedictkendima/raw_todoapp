from fastapi import APIRouter, HTTPException, status
from app.database import db

import pymysql

router = APIRouter(prefix="/users", tags=["Users"])




@router.post("/")
def create_user(username: str, email: str, password: str):
    try:
        with db.get_cursor() as cursor:
            cursor.execute("""
                INSERT INTO users (username, email, password)
                VALUES (%s, %s, %s)
            """, (username, email, password))

        return {
            "message": "User created successfully",
            "username": username,
            "email": email
        }

    except pymysql.err.IntegrityError as e:
        # Duplicate username
        if "Duplicate entry" in str(e) and "username" in str(e):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already exists"
            )
        # Duplicate email
        if "Duplicate entry" in str(e) and "email" in str(e):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already exists"
            )

        # Other SQL errors
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@router.get("/", status_code=200)
def get_users():
    with db.get_cursor() as cursor:
        cursor.execute("SELECT * FROM users")
        users = cursor.fetchall()
    return {"users": users}

@router.get("/{user_id}", status_code=200)
def get_user_id(user_id: int):
    with db.get_cursor() as cursor:
        cursor.execute("SELECT * FROM users WHERE id=%s", (user_id))
    users = cursor.fetchone()
    if not users:
        raise HTTPException(404, "User not found")
    return users

@router.delete("/{user_id}", status_code=204)
def delete_user(user_id: int):
    with db.get_cursor() as cursor:
        cursor.execute("SELECT * FROM users WHERE id=%s", (user_id,))
        user = cursor.fetchone()
        if not user:
            raise HTTPException(404, "User not found")
        cursor.execute("DELETE FROM users WHERE id=%s", (user_id,))
        return {"message": "User deleted"}

@router.put("/{user_id}", status_code=200)
def update_user(user_id: int, username: str = None, email: str = None):
    with db.get_cursor() as cursor:

        # Check if user exists
        cursor.execute("SELECT * FROM users WHERE id=%s", (user_id,))
        user = cursor.fetchone()
        if not user:
            raise HTTPException(404, "User not found")

        # Update fields only if provided
        cursor.execute(
            """
            UPDATE users
            SET username = COALESCE(%s, username),
                email    = COALESCE(%s, email)
            WHERE id = %s
            """,
            (username, email, user_id)
        )

        return {"message": "User updated successfully"}

