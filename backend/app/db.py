import json
import os
from contextlib import contextmanager
from pathlib import Path
from dotenv import load_dotenv
import psycopg
from psycopg.rows import dict_row

ROOT_DIR = Path(__file__).resolve().parents[2]
load_dotenv(ROOT_DIR / ".env")

DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
USE_POSTGRES = bool(DATABASE_URL)

# Fallback in-memory data ONLY when DATABASE_URL is not configured yet
MEMORY_STORE = {
    "users": [
        {"id": 1, "username": "jack", "display_name": "Jack (產品企劃)", "role": "admin", "password_plain": "aero123"},
        {"id": 2, "username": "merry", "display_name": "Merry (業務窗口)", "role": "admin", "password_plain": "aero123"},
        {"id": 3, "username": "guest", "display_name": "訪客客戶", "role": "customer", "password_plain": "guest123"},
    ],
    "products": json.loads((ROOT_DIR / "database/products.json").read_text(encoding="utf-8")),
    "inquiries": [
        {
            "id": 1,
            "customer_name": "林小明",
            "company": "星辰科技股份有限公司",
            "email": "ming@star-tech.example.com",
            "product_id": "P101",
            "product_name": "Aero 靜音無線滑鼠",
            "quantity": 20,
            "estimated_total": 17950,
            "notes": "希望下週五前能提供大量採購報價單",
            "status": "待處理",
            "admin_reply": "",
            "created_at": "2026-12-03 10:15:00",
        },
        {
            "id": 2,
            "customer_name": "陳雅婷",
            "company": "國立暨南國際大學資工系",
            "email": "yating@ncnu.example.edu.tw",
            "product_id": "P102",
            "product_name": "多功能雷射簡報筆",
            "quantity": 5,
            "estimated_total": 6600,
            "notes": "系辦研討會簡報使用",
            "status": "已回覆",
            "admin_reply": "已寄出教育專案 9 折報價單，請查收信箱。",
            "created_at": "2026-12-03 14:30:00",
        },
    ],
    "next_inquiry_id": 3,
}


@contextmanager
def get_db_connection():
    conn = psycopg.connect(DATABASE_URL, row_factory=dict_row)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_database():
    """Initialize PostgreSQL tables and seed data if DATABASE_URL is configured."""
    if not USE_POSTGRES:
        print("[WARN] 未設定 DATABASE_URL，目前使用記憶體暫存模式。")
        print("       請複製 .env.example 為 .env 並填入 PostgreSQL / Neon 連線字串。")
        return

    schema_sql = (ROOT_DIR / "database" / "schema.sql").read_text(encoding="utf-8")
    seed_sql = (ROOT_DIR / "database" / "seed.sql").read_text(encoding="utf-8")
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT pg_advisory_xact_lock(1363042)")
            cur.execute(schema_sql)
            cur.execute(seed_sql)
    print("[OK] PostgreSQL / Neon 資料庫初始化完成。")
