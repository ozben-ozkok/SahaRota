# Zabıta Rota – Backend

```
Tarayıcı (frontend) → PHP ağ geçidi (php/api) → FastAPI (backend/app) → MySQL (zabita_rota_db)
```

## 1) FastAPI
```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Linux/Mac: source venv/bin/activate
pip install -r requirements.txt
copy .env.example .env         # içindeki DATABASE_URL'i düzenle
uvicorn app.main:app --reload --port 8000
```
Swagger arayüzü: http://localhost:8000/docs

## 2) PHP + frontend (proje kök klasöründen)
```bash
php -S localhost:8080
```
`index.html` dosyasını `frontend/` klasörüne koy, `frontend_patch.js` içindeki değişiklikleri uygula,
sonra http://localhost:8080/frontend/index.html adresini aç.
