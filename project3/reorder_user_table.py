import shutil
import sqlite3
import sys

DB = sys.argv[1] if len(sys.argv) > 1 else 'db.sqlite3'
shutil.copyfile(DB, DB + '.bak')

NEW_SQL = '''CREATE TABLE "auth_user_new" (
 "id" integer NOT NULL PRIMARY KEY AUTOINCREMENT,
 "username" varchar(150) NOT NULL UNIQUE,
 "first_name" varchar(150) NOT NULL,
 "last_name" varchar(150) NOT NULL,
 "email" varchar(254) NOT NULL,
 "is_active" bool NOT NULL,
 "is_staff" bool NOT NULL,
 "is_superuser" bool NOT NULL,
 "date_joined" datetime NOT NULL,
 "last_login" datetime NULL,
 "password" varchar(128) NOT NULL)'''
COLS = ('id,username,first_name,last_name,email,is_active,is_staff,'
        'is_superuser,date_joined,last_login,password')

con = sqlite3.connect(DB)
con.isolation_level = None
cur = con.cursor()
cur.execute('PRAGMA foreign_keys=OFF')
cur.execute('BEGIN')
try:
    cur.execute(NEW_SQL)
    cur.execute(f'INSERT INTO auth_user_new ({COLS}) SELECT {COLS} FROM auth_user')
    cur.execute('DROP TABLE auth_user')
    cur.execute('ALTER TABLE auth_user_new RENAME TO auth_user')
    # sqlite_sequence-ல் id எண் சரியாக இருக்க
    cur.execute("DELETE FROM sqlite_sequence WHERE name='auth_user'")
    cur.execute("INSERT INTO sqlite_sequence(name,seq) SELECT 'auth_user', COALESCE(MAX(id),0) FROM auth_user")
    cur.execute('COMMIT')
except Exception:
    cur.execute('ROLLBACK')
    raise
cur.execute('PRAGMA foreign_keys=ON')
print('FK check:', cur.execute('PRAGMA foreign_key_check').fetchall())
print([r[1] for r in cur.execute('PRAGMA table_info(auth_user)')])
con.close()