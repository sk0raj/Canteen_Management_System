"""MEMBER 4: SQLite schema, connections, password hashing, and demo seed data."""
import hashlib
import hmac
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta
from config import DB_PATH

ITERATIONS = 310_000

# ── MEMBER 4: Time and password security helpers ───────────────────────────
def now_text():
    return datetime.now().astimezone().isoformat(timespec="seconds")

def hash_password(password, salt=None):
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)
    return f"{salt.hex()}${digest.hex()}"

def verify_password(password, stored):
    try:
        salt_hex, digest_hex = stored.split("$", 1)
        candidate = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), ITERATIONS)
        return hmac.compare_digest(candidate.hex(), digest_hex)
    except (ValueError, TypeError):
        return False

class Database:
    def __init__(self, path=DB_PATH):
        self.path = str(path)
        self.initialize()

    @contextmanager
    # ── MEMBER 4: SQLite connections, schema, migrations, and demo data ─────
    def connect(self):
        con = sqlite3.connect(self.path, timeout=10)
        con.row_factory = sqlite3.Row
        con.execute("PRAGMA foreign_keys=ON")
        try:
            yield con
            con.commit()
        except Exception:
            con.rollback()
            raise
        finally:
            con.close()

    def initialize(self):
        with self.connect() as c:
            c.executescript('''
            CREATE TABLE IF NOT EXISTS users(
              id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE COLLATE NOCASE,
              password_hash TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('admin','staff','student')),
              canteen_id INTEGER REFERENCES canteens(id) ON DELETE SET NULL, active INTEGER NOT NULL DEFAULT 1 CHECK(active IN (0,1)), created_at TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS canteens(
              id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE COLLATE NOCASE, location TEXT NOT NULL DEFAULT '',
              active INTEGER NOT NULL DEFAULT 1 CHECK(active IN (0,1)), created_at TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS menu_items(
              id INTEGER PRIMARY KEY, canteen_id INTEGER NOT NULL REFERENCES canteens(id) ON DELETE CASCADE,
              name TEXT NOT NULL, description TEXT NOT NULL DEFAULT '', price REAL NOT NULL CHECK(price>=0),
              category TEXT NOT NULL CHECK(category IN ('Breakfast','Lunch','Beverages','Snacks')),
              available INTEGER NOT NULL DEFAULT 1 CHECK(available IN (0,1)), active INTEGER NOT NULL DEFAULT 1 CHECK(active IN (0,1)), introduced_at TEXT NOT NULL,
              UNIQUE(canteen_id,name));
            CREATE TABLE IF NOT EXISTS reviews(
              id INTEGER PRIMARY KEY, student_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
              item_id INTEGER NOT NULL REFERENCES menu_items(id) ON DELETE CASCADE,
              positive INTEGER NOT NULL CHECK(positive IN (0,1)), rating INTEGER NOT NULL DEFAULT 5 CHECK(rating BETWEEN 1 AND 5),
              comment TEXT NOT NULL DEFAULT '', updated_at TEXT NOT NULL,
              UNIQUE(student_id,item_id));
            CREATE TABLE IF NOT EXISTS orders(
              id INTEGER PRIMARY KEY, student_id INTEGER NOT NULL REFERENCES users(id),
              canteen_id INTEGER NOT NULL REFERENCES canteens(id), created_at TEXT NOT NULL,
              status TEXT NOT NULL DEFAULT 'active' CHECK(status IN ('active','redeemed','expired','cancelled')));
            CREATE TABLE IF NOT EXISTS order_items(
              id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
              item_id INTEGER NOT NULL REFERENCES menu_items(id), quantity INTEGER NOT NULL CHECK(quantity>0),
              unit_price REAL NOT NULL CHECK(unit_price>=0));
            CREATE TABLE IF NOT EXISTS tokens(
              id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL UNIQUE REFERENCES orders(id) ON DELETE CASCADE,
              token TEXT NOT NULL UNIQUE, issued_at TEXT NOT NULL, expires_at TEXT NOT NULL,
              redeemed_at TEXT, redeemed_by INTEGER REFERENCES users(id));
            CREATE TABLE IF NOT EXISTS notifications(
              id INTEGER PRIMARY KEY, item_id INTEGER NOT NULL REFERENCES menu_items(id) ON DELETE CASCADE,
              review_state TEXT NOT NULL, message TEXT NOT NULL, created_at TEXT NOT NULL, read_at TEXT,
              UNIQUE(item_id,review_state));
            CREATE INDEX IF NOT EXISTS idx_items_canteen ON menu_items(canteen_id);
            CREATE INDEX IF NOT EXISTS idx_orders_student ON orders(student_id,created_at);
            CREATE INDEX IF NOT EXISTS idx_tokens_code ON tokens(token);
            ''')
            # Add fields to databases created by earlier project builds.
            user_columns={r['name'] for r in c.execute('PRAGMA table_info(users)')}
            if 'active' not in user_columns:
                c.execute('ALTER TABLE users ADD COLUMN active INTEGER NOT NULL DEFAULT 1 CHECK(active IN (0,1))')
            item_columns={r['name'] for r in c.execute('PRAGMA table_info(menu_items)')}
            if 'active' not in item_columns:
                c.execute('ALTER TABLE menu_items ADD COLUMN active INTEGER NOT NULL DEFAULT 1 CHECK(active IN (0,1))')
            review_columns={r['name'] for r in c.execute('PRAGMA table_info(reviews)')}
            if 'rating' not in review_columns:
                c.execute('ALTER TABLE reviews ADD COLUMN rating INTEGER NOT NULL DEFAULT 5 CHECK(rating BETWEEN 1 AND 5)')
                c.execute('UPDATE reviews SET rating=CASE WHEN positive=1 THEN 5 ELSE 1 END')

    def seed(self):
        """Seed realistic demo records idempotently. Credentials are documented in README."""
        with self.connect() as c:
            if c.execute("SELECT 1 FROM users WHERE role='admin' LIMIT 1").fetchone() is None:
                c.execute("INSERT INTO users(name,email,password_hash,role,created_at) VALUES(?,?,?,?,?)",
                          ("System Administrator","admin@campus.local",hash_password("Admin123!"),"admin",now_text()))
            for name, location in (("Central Canteen","Academic Block"),("Lakeview Cafe","Library Annex")):
                c.execute("INSERT OR IGNORE INTO canteens(name,location,created_at) VALUES(?,?,?)",(name,location,now_text()))
            staff = [("Central Staff","central@campus.local","canteen123","Central Canteen"),
                     ("Cafe Staff","cafe@campus.local","canteen123","Lakeview Cafe")]
            for name,email,pw,canteen in staff:
                cid=c.execute("SELECT id FROM canteens WHERE name=?",(canteen,)).fetchone()[0]
                if c.execute("SELECT 1 FROM users WHERE email=? COLLATE NOCASE",(email,)).fetchone() is None:
                    c.execute("INSERT INTO users(name,email,password_hash,role,canteen_id,created_at) VALUES(?,?,?,?,?,?)",
                              (name,email,hash_password(pw),"staff",cid,now_text()))
            if c.execute("SELECT 1 FROM users WHERE email='student@campus.local' COLLATE NOCASE").fetchone() is None:
                c.execute("INSERT INTO users(name,email,password_hash,role,created_at) VALUES(?,?,?,?,?)",
                          ("Demo Student","student@campus.local",hash_password("student123"),"student",now_text()))
            items=[("Chicken Sandwich","Toasted sandwich with grilled chicken",120,"Breakfast"),
                   ("Beef Rice Bowl","Rice with beef and vegetables",180,"Lunch"),
                   ("Iced Lemon Tea","Fresh lemon tea served cold",60,"Beverages"),
                   ("Samosa","Crispy potato pastry",25,"Snacks")]
            for canteen in ("Central Canteen","Lakeview Cafe"):
                cid=c.execute("SELECT id FROM canteens WHERE name=?",(canteen,)).fetchone()[0]
                for name,desc,price,cat in items:
                    c.execute("INSERT OR IGNORE INTO menu_items(canteen_id,name,description,price,category,introduced_at) VALUES(?,?,?,?,?,?)",
                              (cid,name,desc,price,cat,now_text()))
            sid=c.execute("SELECT id FROM users WHERE email='student@campus.local'").fetchone()[0]
            chicken=c.execute("SELECT id FROM menu_items WHERE name='Chicken Sandwich' LIMIT 1").fetchone()[0]
            c.execute("INSERT OR IGNORE INTO reviews(student_id,item_id,positive,rating,comment,updated_at) VALUES(?,?,?,?,?,?)",
                      (sid,chicken,1,5,"Fresh and filling",now_text()))
