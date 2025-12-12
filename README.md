Jaycrest School Portal - Backend (Flask/SQLite)
------------------------------------------------
Setup:
1. python -m venv venv
2. source venv/bin/activate   (Linux/mac) or venv\Scripts\activate (Windows)
3. pip install -r requirements.txt
4. python app.py
- Admin user is created automatically:
  email: admin@jaycrest.local
  password: admin123

Endpoints:
POST /api/register  -> {name,email,password}
POST /api/login     -> {email,password} returns token
GET  /api/students  -> Auth required (Authorization: <token>)
POST /api/students  -> Auth required (name,email)
GET  /api/results   -> Auth required
POST /api/payments  -> Auth required
