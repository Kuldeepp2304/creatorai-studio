# CreatorAI Studio
**"Create Smarter. Grow Faster. All with AI."**

Welcome to **CreatorAI Studio**, an all-in-one AI-powered content creation platform for **YouTube**, **Instagram**, and **Facebook** creators, built with **Django**, **MySQL**, **Bootstrap 5**, and the **Google Gemini API**.

---

## 1. Where Your Website Files Are Located
Your project folder is:
`E:\ContentCreator Web\`

Inside this folder:
- **`run.bat`** — Double-click this file anytime to start your website.
- **`setup.bat`** — Double-click this file if you move the project or need to reinstall libraries.
- **`.env`** — Your private settings file (database password and Google Gemini API key). **Never share this file.**
- **`.env.example`** — A safe template showing what settings belong in `.env`.
- **`scripts\setup_mysql.sql`** — Ready-made SQL commands to create the `creatorai_db` MySQL database.

---

## 2. How to Start, Stop, and Restart the Website

### Start the Website
1. Open the folder `E:\ContentCreator Web`.
2. Double-click **`run.bat`**.
3. Wait until you see `http://127.0.0.1:8000/`.
4. Open Chrome, Edge, or any browser and go to: **`http://127.0.0.1:8000/`**.

### Stop the Website
- Click inside the black terminal window opened by `run.bat` and press **`Ctrl + C`**, or simply close that window.

### Restart the Website
- Stop the website (close the window or press `Ctrl + C`), then double-click **`run.bat`** again.
*(Always restart after changing `.env`!)*

---

## 3. How to Connect Your Google Gemini API Key (For Real AI Generation)
1. Visit [Google AI Studio](https://aistudio.google.com/apikey) and sign in with your Google account.
2. Click **Create API key** and copy the key.
3. Open `E:\ContentCreator Web\.env` with **Notepad**.
4. Find the line:
   ```
   GEMINI_API_KEY=
   ```
5. Paste your key right after `=` (with no spaces), for example:
   ```
   GEMINI_API_KEY=AIzaSyYourRealKeyHere
   ```
6. Save the file and restart the website (`run.bat`).

---

## 4. How to Configure MySQL (Production Database)
CreatorAI Studio is built for **MySQL** (`creatorai_db`, `utf8mb4`).
*(If MySQL Server is not installed on your computer yet, `.env` temporarily enables `USE_SQLITE_FALLBACK=True` so you can test the interface right away. Switch to MySQL as soon as you install MySQL Server!)*

### Step-by-Step MySQL Setup on Windows:
1. Download and install **MySQL Community Server** from:
   https://dev.mysql.com/downloads/installer/
   *(Or open PowerShell as Administrator and run: `winget install Oracle.MySQL`)*
2. During setup, choose a `root` password and remember it.
3. Open **MySQL Workbench** or **MySQL Command Line Client**.
4. Open `E:\ContentCreator Web\scripts\setup_mysql.sql`, replace `'CHANGE_TO_YOUR_STRONG_PASSWORD'` with a password you choose, and run it.
5. Open `E:\ContentCreator Web\.env` in Notepad and update:
   ```
   USE_SQLITE_FALLBACK=False
   DB_ENGINE=mysql
   DB_NAME=creatorai_db
   DB_USER=creatorai_user
   DB_PASSWORD=the_password_you_chose
   DB_HOST=127.0.0.1
   DB_PORT=3306
   ```
6. Double-click **`setup.bat`** so Django creates all MySQL tables automatically.

---

## 5. How to Create an Administrator (Admin) Account
1. Open the folder `E:\ContentCreator Web`.
2. Right-click inside the folder and choose **Open in Terminal** (or PowerShell).
3. Run these two commands:
   ```powershell
   .\venv\Scripts\activate
   python manage.py createsuperuser
   ```
4. Enter a username, email, and password when asked.
5. Start the website with `run.bat`, then visit **`http://127.0.0.1:8000/admin/`** to access the Admin Dashboard.

---

## 6. How to Take a Database Backup (MySQL)
Run this in Terminal once MySQL is connected:
```powershell
mysqldump -u creatorai_user -p creatorai_db > creatorai_backup.sql
```

---

## 7. How to Change the Website Name
1. Open `E:\ContentCreator Web\config\settings.py` in Notepad or VS Code.
2. Find `SITE_NAME = "CreatorAI Studio"` and `SITE_TAGLINE = ...` near the bottom.
3. Change the text inside quotes, save, and restart `run.bat`.

---

## 8. How to Add New Features Later
CreatorAI Studio is split into clean folders (Django apps), one per feature:
- `content_ideas/` — AI Idea Generator
- `script_studio/` — AI Script Writer
- `seo_studio/` — AI SEO & Keyword Research
- `captions/` — Captions & Hashtags
- `thumbnail_studio/` — Thumbnail Studio
- `content_calendar/` — Content Calendar
- `research/` — Trend & Competitor Research
- `analytics/` — Content Analytics
- `projects/` — My Projects & Saved Content
- `ai_tools/` — Centralized Gemini API Services (`ai_tools/services/`) & AI Assistant

To add a new tool, add a service file in `ai_tools/services/`, create a view + template, and add its URL in `config/urls.py`.

---

## 9. Common Troubleshooting
- **"Python is not recognized"**: Reinstall Python from https://www.python.org/downloads/ and tick **Add Python to PATH**.
- **"Could not connect to database"**: Open Windows **Services** (`services.msc`) and make sure the **MySQL** service is **Running**, or verify your password in `.env`.
- **"Gemini API key is not configured"**: Check that `.env` has `GEMINI_API_KEY=...` saved without quotes or extra spaces, and restart `run.bat`.
- **Port 8000 already in use**: Close any old `run.bat` window before opening a new one.

---

## 10. Production Deployment Checklist
Before hosting online:
1. Set `DJANGO_ENV=production` and `DJANGO_DEBUG=False` in `.env`.
2. Set a long random `DJANGO_SECRET_KEY` and set `DJANGO_ALLOWED_HOSTS=yourdomain.com`.
3. Use a production WSGI/ASGI server such as **Gunicorn** (Linux) or **Waitress** (Windows) behind HTTPS (Nginx/Caddy). Never use `runserver` in production.
4. Run `python manage.py collectstatic`.
