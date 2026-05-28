from fastapi import APIRouter, Depends, HTTPException, status, Query
from app.models import UserRegister, TokenResponse, RefreshTokenRequest, BookCreate, BookResponse
from app.database import users_collection, books_collection
from app.auth import hash_password, verify_password, create_tokens, get_current_user
from bson import ObjectId
import jwt
from app.auth import REFRESH_SECRET_KEY, ALGORITHM

router = APIRouter()

@router.post("/auth/register", status_code=201)
async def register(user: UserRegister):
    existing_user = await users_collection.find_one({"username": user.username})
    if existing_user:
        raise HTTPException(status_code=400, detail="Користувач з таким ім'ям вже існує")
    
    user_dict = user.dict()
    user_dict["password"] = hash_password(user_dict["password"])
    user_dict["refresh_token"] = None 
    await users_collection.insert_one(user_dict)
    return {"message": "Реєстрація успішна"}

@router.post("/auth/login", response_model=TokenResponse)
async def login(user: UserRegister):
    db_user = await users_collection.find_one({"username": user.username})
    if not db_user or not verify_password(user.password, db_user["password"]):
        raise HTTPException(status_code=401, detail="Неправильне ім'я користувача або пароль")
    
    tokens = create_tokens(user.username)
    await users_collection.update_one(
        {"username": user.username},
        {"$set": {"refresh_token": tokens["refresh_token"]}}
    )
    return tokens

@router.post("/auth/refresh", response_model=TokenResponse)
async def refresh_token_flow(body: RefreshTokenRequest):
    try:
        payload = jwt.decode(body.refresh_token, REFRESH_SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        
        db_user = await users_collection.find_one({"username": username})
        if not db_user or db_user.get("refresh_token") != body.refresh_token:
            raise HTTPException(status_code=401, detail="Refresh токен не збігається")
            
        new_tokens = create_tokens(username)
        await users_collection.update_one(
            {"username": username},
            {"$set": {"refresh_token": new_tokens["refresh_token"]}}
        )
        return new_tokens
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Невалідний Refresh токен")

@router.post("/books", response_model=BookResponse, status_code=201)
async def create_book(book: BookCreate, current_user: str = Depends(get_current_user)):
    book_dict = book.dict()
    result = await books_collection.insert_one(book_dict)
    return {**book_dict, "id": str(result.inserted_id)}

@router.get("/books")
async def get_books(
    limit: int = Query(10, ge=1),
    offset: int = Query(0, ge=0),
    current_user: str = Depends(get_current_user)
):
    cursor = books_collection.find().skip(offset).limit(limit)
    books_list = await cursor.to_list(length=limit)
    
    formatted_books = []
    for b in books_list:
        formatted_books.append({
            "id": str(b["_id"]),
            "title": b["title"],
            "author": b["author"],
            "year": b.get("year")
        })
    return {"books": formatted_books, "limit": limit, "offset": offset, "requested_by": current_user}