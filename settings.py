import os
import secrets

# Шлях до папки проєкту
PATH = os.path.dirname(__file__) + os.sep

# Шлях до бази даних
DB_NAME = 'blog.db'
PATH_DB = PATH + DB_NAME

PATH_STATIC = PATH + 'static' + os.sep
PATH_UPLOADS = PATH_STATIC + 'uploads' + os.sep

# Секретний ключ
SECRET_KEY = os.environ.get('BLOG_SECRET_KEY') or secrets.token_hex(32)
