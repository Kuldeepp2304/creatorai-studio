"""
Beginner-friendly automated MySQL setup helper for CreatorAI Studio.
Connects to local MySQL Server, creates creatorai_db + creatorai_user,
updates .env, runs Django migrations, and verifies MySQL connectivity.
"""

import getpass
import os
import secrets
import shutil
import string
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = BASE_DIR / ".env"
ENV_EXAMPLE = BASE_DIR / ".env.example"


def generate_password(length: int = 20) -> str:
    alphabet = string.ascii_letters + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(length))


def update_env_file(values: dict[str, str]) -> None:
    if not ENV_FILE.exists() and ENV_EXAMPLE.exists():
        shutil.copyfile(ENV_EXAMPLE, ENV_FILE)
    lines = ENV_FILE.read_text(encoding="utf-8").splitlines() if ENV_FILE.exists() else []
    updated_keys = set()
    new_lines = []
    for line in lines:
        stripped = line.strip()
        if stripped and not stripped.startswith("#") and "=" in line:
            key = line.split("=", 1)[0].strip()
            if key in values:
                new_lines.append(f"{key}={values[key]}")
                updated_keys.add(key)
                continue
        new_lines.append(line)
    for key, val in values.items():
        if key not in updated_keys:
            new_lines.append(f"{key}={val}")
    ENV_FILE.write_text("\n".join(new_lines) + "\n", encoding="utf-8")


def main() -> int:
    try:
        import pymysql
    except ImportError:
        print("[ERROR] PyMySQL is not installed. Please double-click setup.bat first.")
        return 1

    print("=" * 72)
    print("  CreatorAI Studio - Automatic MySQL Database Configuration")
    print("=" * 72)
    print()

    host = input("MySQL Host (press Enter for 127.0.0.1): ").strip() or "127.0.0.1"
    port_raw = input("MySQL Port (press Enter for 3306): ").strip() or "3306"
    port = int(port_raw)
    root_user = input("MySQL Admin Username (press Enter for root): ").strip() or "root"
    print("\n(Note: For security, nothing appears on screen while typing your password. Just type it and press Enter.)")
    root_password = getpass.getpass("MySQL Admin (root) Password: ")

    print("\n[STEP 1/4] Connecting to MySQL Server...")
    try:
        conn = pymysql.connect(
            host=host,
            port=port,
            user=root_user,
            password=root_password,
            charset="utf8mb4",
            autocommit=True,
        )
    except Exception as exc:
        print(f"\n[ERROR] Could not connect to MySQL Server: {exc}")
        print("\nPossible reasons:")
        print("  1. MySQL Server is not installed or not running yet.")
        print("  2. The root password you typed was incorrect.")
        return 1

    app_db = "creatorai_db"
    app_user = "creatorai_user"
    app_password = generate_password()

    print("[STEP 2/4] Creating database 'creatorai_db' and user 'creatorai_user'...")
    try:
        with conn.cursor() as cur:
            cur.execute(
                f"CREATE DATABASE IF NOT EXISTS `{app_db}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
            )
            cur.execute(
                "CREATE USER IF NOT EXISTS %s@'localhost' IDENTIFIED BY %s;",
                (app_user, app_password),
            )
            cur.execute(
                "ALTER USER %s@'localhost' IDENTIFIED BY %s;",
                (app_user, app_password),
            )
            cur.execute(
                "CREATE USER IF NOT EXISTS %s@'127.0.0.1' IDENTIFIED BY %s;",
                (app_user, app_password),
            )
            cur.execute(
                "ALTER USER %s@'127.0.0.1' IDENTIFIED BY %s;",
                (app_user, app_password),
            )
            cur.execute(f"GRANT ALL PRIVILEGES ON `{app_db}`.* TO %s@'localhost';", (app_user,))
            cur.execute(f"GRANT ALL PRIVILEGES ON `{app_db}`.* TO %s@'127.0.0.1';", (app_user,))
            cur.execute("FLUSH PRIVILEGES;")
    finally:
        conn.close()

    print("[STEP 3/4] Updating .env to switch from SQLite to MySQL...")
    update_env_file(
        {
            "USE_SQLITE_FALLBACK": "False",
            "DB_ENGINE": "mysql",
            "DB_NAME": app_db,
            "DB_USER": app_user,
            "DB_PASSWORD": app_password,
            "DB_HOST": host,
            "DB_PORT": str(port),
        }
    )

    print("[STEP 4/4] Creating all Django tables inside MySQL...")
    py_exe = str(BASE_DIR / "venv" / "Scripts" / "python.exe")
    if not os.path.exists(py_exe):
        py_exe = sys.executable

    subprocess.run([py_exe, "manage.py", "check", "--database", "default"], cwd=BASE_DIR, check=True)
    subprocess.run([py_exe, "manage.py", "migrate", "--noinput"], cwd=BASE_DIR, check=True)

    print("\n[BONUS] Creating your admin account in MySQL...")
    create_admin = input("Create 'admin' login in MySQL now? (Y/n): ").strip().lower()
    if create_admin in ("", "y", "yes"):
        admin_pw = getpass.getpass("Choose a password for 'admin' (min 8 characters): ").strip()
        if len(admin_pw) >= 8:
            subprocess.run(
                [
                    py_exe,
                    "manage.py",
                    "shell",
                    "-c",
                    (
                        "from django.contrib.auth import get_user_model; "
                        "U = get_user_model(); "
                        "u, created = U.objects.get_or_create(username='admin', "
                        "defaults={'email': 'admin@creatoraistudio.local', 'is_staff': True, 'is_superuser': True}); "
                        "u.is_staff = True; u.is_superuser = True; "
                        f"u.set_password({admin_pw!r}); u.save(); "
                        "print('Admin account ready in MySQL!')"
                    ),
                ],
                cwd=BASE_DIR,
                check=True,
            )
        else:
            print("[INFO] Skipped admin creation (password under 8 chars). You can run 'python manage.py createsuperuser' anytime.")

    print("\n" + "=" * 72)
    print("  SUCCESS! CreatorAI Studio is now connected to MySQL (creatorai_db)!")
    print("  Next step: Restart the server by closing any open run.bat window")
    print("  and double-clicking run.bat.")
    print("=" * 72)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
