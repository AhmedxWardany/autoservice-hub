import os
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

# تحميل المتغيرات من ملف .env
load_dotenv()


def get_connection():
    """إنشاء اتصال جديد بقاعدة بيانات PostgreSQL (سحابي عبر DATABASE_URL أو محلي)."""
    database_url = os.getenv("DATABASE_URL")

    if database_url:
        # تصحيح البادئة لو السيرفر بعتها postgres:// بدل postgresql://
        if database_url.startswith("postgres://"):
            database_url = database_url.replace("postgres://", "postgresql://", 1)

        # التأكد من تفعيل SSL (مطلوب لـ Neon.tech)
        if "sslmode=" not in database_url:
            return psycopg2.connect(database_url, sslmode="require")
        return psycopg2.connect(database_url)

    # الوضع المحلي (Localhost) في حالة عدم وجود DATABASE_URL
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD"),
    )


def fetch_all(query, params=None):
    """
    تنفيذ استعلام SELECT يرجع عدة صفوف كـ list of dicts.
    بيستخدم Parameterized Queries (%s) للحماية من SQL Injection.
    """
    conn = None
    try:
        conn = get_connection()
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(query, params)
            return cur.fetchall()
    except psycopg2.Error as e:
        print(f"[DB ERROR - fetch_all]: {e}")
        raise
    finally:
        if conn:
            conn.close()


def fetch_one(query, params=None):
    """تنفيذ استعلام SELECT يرجع صف واحد كـ dict (أو None لو مفيش نتيجة)."""
    conn = None
    try:
        conn = get_connection()
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(query, params)
            return cur.fetchone()
    except psycopg2.Error as e:
        print(f"[DB ERROR - fetch_one]: {e}")
        raise
    finally:
        if conn:
            conn.close()


def execute_query(query, params=None):
    """
    تنفيذ أوامر DML (INSERT, UPDATE, DELETE).
    بيعمل commit عند النجاح و rollback لو حصل أي خطأ، وبيرجع عدد الصفوف المتأثرة.
    """
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(query, params)
            affected_rows = cur.rowcount
        conn.commit()
        return affected_rows
    except psycopg2.Error as e:
        if conn:
            conn.rollback()
        print(f"[DB ERROR - execute_query]: {e}")
        raise
    finally:
        if conn:
            conn.close()