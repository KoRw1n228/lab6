import pytest
from httpx import AsyncClient
from main import app

@pytest.mark.asyncio
async def test_full_auth_and_protected_routes():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        user_payload = {"username": "denys_pnu", "email": "denys@pnu.edu.ua", "password": "securepassword123"}
        
        # 1. Реєстрація
        reg_res = await ac.post("/auth/register", json=user_payload)
        assert reg_res.status_code == 201
        
        # 2. Логін
        login_res = await ac.post("/auth/login", json=user_payload)
        assert login_res.status_code == 200
        tokens = login_res.json()
        
        access_token = tokens["access_token"]
        refresh_token = tokens["refresh_token"]

        # 3. Доступ без токену (401/403)
        bad_books_res = await ac.get("/books")
        assert bad_books_res.status_code in [401, 403]

        # 4. Доступ з токеном (200)
        headers = {"Authorization": f"Bearer {access_token}"}
        good_books_res = await ac.get("/books?limit=5", headers=headers)
        assert good_books_res.status_code == 200

        # 5. Refresh токен flow
        refresh_res = await ac.post("/auth/refresh", json={"refresh_token": refresh_token})
        assert refresh_res.status_code == 200