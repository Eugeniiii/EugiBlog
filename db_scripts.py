import sqlite3
from settings import *


conn = None
cursor = None


# Відкрити з'єднання з базою даних
def open_db():
    global conn, cursor
    conn = sqlite3.connect(PATH_DB)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('PRAGMA foreign_keys = ON')


# Закрити з'єднання з базою даних
def close_db():
    if cursor:
        cursor.close()
    if conn:
        conn.close()


# Виконати SQL-запит
def execute(query, params=None):
    if params is None:
        cursor.execute(query)
    else:
        cursor.execute(query, params)
    conn.commit()


# Створити таблиці в базі даних
def create_tables():
    open_db()

    execute('''
        CREATE TABLE IF NOT EXISTS categories (
            category_id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_name TEXT NOT NULL
        )
    ''')
    execute("INSERT OR IGNORE INTO categories (category_id, category_name) VALUES (4, 'category4')")

    execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            image TEXT,
            login TEXT NOT NULL,
            password TEXT NOT NULL,
            description_short TEXT,
            description TEXT
        )
    ''')

    execute('''
        CREATE TABLE IF NOT EXISTS posts (
            post_id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_id INTEGER NOT NULL,
            text TEXT NOT NULL,
            datetime TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (category_id) REFERENCES categories(category_id)
                ON UPDATE CASCADE
                ON DELETE CASCADE
        )
    ''')
    post_columns = [row['name'] for row in cursor.execute('PRAGMA table_info(posts)').fetchall()]
    if 'title' not in post_columns:
        execute('ALTER TABLE posts ADD COLUMN title TEXT')
    if 'image' not in post_columns:
        execute('ALTER TABLE posts ADD COLUMN image TEXT')

    columns = [row['name'] for row in cursor.execute('PRAGMA table_info(users)').fetchall()]
    if 'role' not in columns:
        execute("ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'user'")
        execute("UPDATE users SET role = 'admin' WHERE user_id = (SELECT MIN(user_id) FROM users)")
    execute('CREATE UNIQUE INDEX IF NOT EXISTS users_login_unique ON users(login)')
    execute('''CREATE TABLE IF NOT EXISTS comments (
        comment_id INTEGER PRIMARY KEY AUTOINCREMENT,
        post_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        text TEXT NOT NULL CHECK(length(text) BETWEEN 1 AND 2000),
        datetime TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(post_id) REFERENCES posts(post_id) ON DELETE CASCADE,
        FOREIGN KEY(user_id) REFERENCES users(user_id) ON DELETE CASCADE
    )''')
    execute('''CREATE TABLE IF NOT EXISTS post_views (
        view_id INTEGER PRIMARY KEY AUTOINCREMENT, post_id INTEGER NOT NULL,
        viewer_key TEXT NOT NULL, user_id INTEGER, viewed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(post_id) REFERENCES posts(post_id) ON DELETE CASCADE,
        FOREIGN KEY(user_id) REFERENCES users(user_id) ON DELETE SET NULL
    )''')
    execute('CREATE INDEX IF NOT EXISTS post_views_post_viewer ON post_views(post_id, viewer_key)')
    execute('''CREATE TABLE IF NOT EXISTS likes (
        post_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        datetime TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY(post_id, user_id),
        FOREIGN KEY(post_id) REFERENCES posts(post_id) ON DELETE CASCADE,
        FOREIGN KEY(user_id) REFERENCES users(user_id) ON DELETE CASCADE
    )''')

    close_db()


# Отримати одного користувача
def get_user():
    open_db()
    execute('SELECT * FROM users')
    user = cursor.fetchone()
    close_db()

    return user


def update_user(data):
    open_db()
    print(data['password'])
    execute('''UPDATE users SET login = (?), name = (?), description = (?), description_short = (?), password = (?), image = (?)''',
            [data['login'], data['name'], data['description'], data['description_short'], data['password'], data['image']])
    close_db()


def update_user_profile(user_id, name, description_short, description, password_hash, image):
    open_db()
    cursor.execute('UPDATE users SET name = ?, description_short = ?, description = ?, password = ?, image = ? WHERE user_id = ?',
                   (name, description_short, description, password_hash, image, user_id))
    conn.commit()
    close_db()

# Отримати всі категорії
def get_categories():
    open_db()
    execute('SELECT * FROM categories ORDER BY category_id')
    categories = cursor.fetchall()
    close_db()

    return categories


# Додати нову категорію
def add_category(category_name):
    open_db()
    execute('INSERT INTO categories (category_name) VALUES (?)', [category_name])
    close_db()


# Отримати один пост
def get_post(post_id):
    open_db()
    cursor.execute(
        '''
        SELECT * FROM posts
        WHERE post_id = ?
        ''',
        [post_id]
    )
    post = cursor.fetchone()
    close_db()

    return post


# Sorting uses a strict allowlist so request data never becomes SQL.
_SORT_SQL = {
    'newest': 'p.datetime DESC, p.post_id DESC',
    'oldest': 'p.datetime ASC, p.post_id ASC',
    'views': 'view_count DESC, p.datetime DESC',
    'likes': 'like_count DESC, p.datetime DESC',
    'comments': 'comment_count DESC, p.datetime DESC',
}


def _feed_query(where_sql='', params=(), sort='newest', limit=None):
    order_sql = _SORT_SQL.get(sort, _SORT_SQL['newest'])
    limit_sql = ' LIMIT ?' if limit else ''
    query = ("SELECT p.*, c.category_name, "
        "(SELECT COUNT(*) FROM post_views v WHERE v.post_id=p.post_id) AS view_count, "
        "(SELECT COUNT(DISTINCT v.viewer_key) FROM post_views v WHERE v.post_id=p.post_id) AS unique_view_count, "
        "(SELECT COUNT(*) FROM likes l WHERE l.post_id=p.post_id) AS like_count, "
        "(SELECT COUNT(*) FROM comments cm WHERE cm.post_id=p.post_id) AS comment_count "
        "FROM posts p JOIN categories c ON p.category_id=c.category_id " + where_sql + " ORDER BY " + order_sql + limit_sql)
    open_db()
    cursor.execute(query, tuple(params) + ((limit,) if limit else ()))
    rows = cursor.fetchall()
    close_db()
    return rows


def get_posts(category_id, sort='newest'):
    return _feed_query('WHERE p.category_id = ?', (category_id,), sort)


def get_all_posts(sort='newest', limit=30):
    return _feed_query(sort=sort, limit=limit)


def get_recent_posts(sort='newest', days=7, limit=30):
    days = max(1, min(int(days), 30))
    return _feed_query("WHERE p.datetime >= datetime('now', ?)",
                       (f'-{days} days',), sort, limit)


def record_post_view(post_id, viewer_key, user_id=None):
    open_db()
    cursor.execute('INSERT INTO post_views (post_id, viewer_key, user_id) VALUES (?, ?, ?)',
                   (post_id, viewer_key, user_id))
    conn.commit()
    close_db()


def get_post_metrics(post_id):
    open_db()
    cursor.execute('SELECT (SELECT COUNT(*) FROM post_views WHERE post_id=?) AS view_count, '
                   '(SELECT COUNT(DISTINCT viewer_key) FROM post_views WHERE post_id=?) AS unique_view_count, '
                   '(SELECT COUNT(*) FROM likes WHERE post_id=?) AS like_count, '
                   '(SELECT COUNT(*) FROM comments WHERE post_id=?) AS comment_count',
                   (post_id, post_id, post_id, post_id))
    result = cursor.fetchone()
    close_db()
    return result


# отримати категорію по id
def get_category(category_id):
    open_db()
    cursor.execute(
        '''SELECT * FROM categories WHERE category_id = ?''',
        [category_id]
    )
    category = cursor.fetchone()
    close_db()

    return category

# отримати категорію по її назві
def get_category_by_name(category_name):
    open_db()
    cursor.execute(
        '''SELECT * FROM categories WHERE category_name = ?''',
        [category_name]
    )
    category = cursor.fetchone()
    close_db()

    return category


# Додати новий пост
def add_post(category_id, text, title, image, datetime=None):
    open_db()

    if datetime is None:
        execute('''
            INSERT INTO posts (category_id, text, title, image)
            VALUES (?, ?, ?, ?)
        ''', [category_id, text, title, image])
    else:
        execute('''
            INSERT INTO posts (category_id, text, title, image, datetime)
            VALUES (?, ?, ?, ?, ?)
        ''', [category_id, text, title, image, datetime])

    close_db()

# Отримати всі дані користувача
def get_user():
    open_db()
    cursor.execute('''SELECT * FROM users''')
    user = cursor.fetchone()
    close_db()
    
    return user

# Очистити таблиці для тестування
def clear_tables():
    open_db()
    execute('DELETE FROM posts')
    execute('DELETE FROM categories')
    execute("DELETE FROM sqlite_sequence WHERE name = 'posts'")
    execute("DELETE FROM sqlite_sequence WHERE name = 'categories'")
    close_db()


# Вивести пости у зручному вигляді
def show_posts(category_id):
    posts = get_posts(category_id)

    for post in posts:
        print('Текст:', post['text'])
        print('Категорія:', post['category_name'])
        print('Дата публікації:', post['datetime'])
        print('-' * 50)


def del_post(post_id):
    open_db()
    cursor.execute('''DELETE FROM posts WHERE post_id=(?)''', [post_id])
    conn.commit()
    close_db()


def get_user_by_login(login):
    open_db()
    cursor.execute('SELECT * FROM users WHERE login = ?', (login,))
    user = cursor.fetchone()
    close_db()
    return user


def get_user_by_id(user_id):
    open_db()
    cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
    user = cursor.fetchone()
    close_db()
    return user


def register_user(name, login, password_hash):
    open_db()
    cursor.execute('INSERT INTO users (name, login, password, description_short, description, role) VALUES (?, ?, ?, ?, ?, ?)',
                   (name, login, password_hash, 'Читач блогу', '', 'user'))
    conn.commit()
    close_db()


def add_comment(post_id, user_id, text):
    open_db()
    cursor.execute('INSERT INTO comments (post_id, user_id, text) VALUES (?, ?, ?)', (post_id, user_id, text))
    conn.commit()
    close_db()


def get_comments(post_id):
    open_db()
    cursor.execute('''SELECT comments.*, users.name, users.login FROM comments
                      JOIN users ON users.user_id = comments.user_id
                      WHERE comments.post_id = ? ORDER BY comments.datetime, comments.comment_id''', (post_id,))
    rows = cursor.fetchall()
    close_db()
    return rows


def toggle_like(post_id, user_id):
    open_db()
    cursor.execute('SELECT 1 FROM likes WHERE post_id = ? AND user_id = ?', (post_id, user_id))
    liked = cursor.fetchone() is not None
    if liked:
        cursor.execute('DELETE FROM likes WHERE post_id = ? AND user_id = ?', (post_id, user_id))
    else:
        cursor.execute('INSERT INTO likes (post_id, user_id) VALUES (?, ?)', (post_id, user_id))
    conn.commit()
    close_db()
    return not liked


def get_like_data(post_id, user_id=None):
    open_db()
    cursor.execute('SELECT COUNT(*) AS total FROM likes WHERE post_id = ?', (post_id,))
    total = cursor.fetchone()['total']
    liked = False
    if user_id is not None:
        cursor.execute('SELECT 1 FROM likes WHERE post_id = ? AND user_id = ?', (post_id, user_id))
        liked = cursor.fetchone() is not None
    close_db()
    return total, liked


if __name__ == "__main__":
    create_tables()
    clear_tables()

    # Додаємо категорії
    add_category('gamedev')
    add_category('web')
    add_category('personal')

    # Додаємо пости
    add_post(
        1,
        'На цьому модулі я створив свою першу просту мобільну гру та навчився працювати з основними елементами гри.', 
        '2026-03-14 18:40' # Можна вказати дату явно або вона буде встановлена за замовчуванням як в наступних випадках
    )

    add_post(
        1,
        'На цьому модулі я познайомився з основами створення 3D гри у Godot, навчився працювати з об’єктами сцени та зрозумів, як будуються тривимірні світи.'
    )

    add_post(
        2,
        'Я дізнався, як працюють HTML і CSS, та зрозумів, як створюються прості веб-сторінки.'
    )

    add_post(
        3,
        'Я розповів про гру, яка надихнула мене, і пояснив, чому саме вона мені найбільше подобається.'
    )

    print('Пости категорії GameDev')
    print('=' * 50)
    show_posts(1)

    print('\nПости категорії Web')
    print('=' * 50)
    show_posts(2)

    print('\nПости категорії Особисте')
    print('=' * 50)
    show_posts(3)
