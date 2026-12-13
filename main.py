import hmac
import os
import secrets
import uuid
from datetime import timedelta
from urllib.parse import urlsplit

from flask import Flask, abort, redirect, render_template, request, session, url_for
from werkzeug.exceptions import HTTPException
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

from db_scripts import *
from settings import *

app = Flask(__name__)
app.config.update(SECRET_KEY=SECRET_KEY, MAX_CONTENT_LENGTH=5 * 1024 * 1024,
                  SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax',
                  PERMANENT_SESSION_LIFETIME=timedelta(days=365))
create_tables()


def current_user():
    user_id = session.get('USER_ID')
    return get_user_by_id(user_id) if user_id else None


def require_user():
    user = current_user()
    if not user:
        abort(403)
    return user


def require_admin():
    user = require_user()
    if user['role'] != 'admin':
        abort(403)
    return user


@app.context_processor
def shared_template_data():
    token = session.setdefault('csrf_token', secrets.token_urlsafe(32))
    return {'current_user': current_user(), 'csrf_token': token,
            'theme': session.get('theme', 'light'), 'color_seed': session.get('color_seed', 'violet')}


@app.errorhandler(HTTPException)
def render_http_error(error):
    code = error.code or 500
    titles = {
        400: 'Не вдалося обробити запит',
        403: 'Потрібен доступ',
        404: 'Сторінку не знайдено',
        405: 'Ця дія недоступна',
        413: 'Файл завеликий',
    }
    messages = {
        400: 'Онови сторінку та спробуй ще раз.',
        403: 'Для цієї дії потрібен відповідний доступ до акаунта.',
        404: 'Схоже, це посилання застаріло або сторінка переїхала.',
        405: 'На цій сторінці таку дію виконати не можна.',
        413: 'Зменш розмір файлу й повтори завантаження. Максимум — 5 МБ.',
    }
    return render_template('error.html', code=code,
                           title=titles.get(code, 'Сталася помилка'),
                           message=messages.get(code, 'Спробуй повернутися на головну сторінку.')), code


@app.errorhandler(500)
def render_server_error(error):
    return render_template('error.html', code=500, title='Тимчасова помилка',
                           message='Не вдалося завершити запит. Спробуй трохи пізніше.'), 500


@app.before_request
def restore_preferences():
    saved_theme = request.cookies.get('eugiblog_theme')
    saved_seed = request.cookies.get('eugiblog_seed')
    if saved_theme in {'light', 'dark', 'dynamic-light', 'dynamic-dark', 'system'}:
        session['theme'] = saved_theme
    if saved_seed in {'violet', 'blue', 'green', 'rose', 'amber', 'teal', 'coral', 'mono'}:
        session['color_seed'] = saved_seed


@app.before_request
def protect_post_requests():
    if request.method == 'POST':
        submitted = request.form.get('csrf_token', '')
        expected = session.get('csrf_token', '')
        if not expected or not hmac.compare_digest(submitted, expected):
            abort(400, description='Форма застаріла. Оновіть сторінку та спробуйте ще раз.')


@app.route('/')
@app.route('/index')
def index():
    return render_template('index.html', posts=get_recent_posts(days=7, limit=4))


@app.get('/feed')
def feed():
    sort = request.args.get('sort', 'newest')
    layout = request.args.get('layout', 'list')
    if sort not in {'newest', 'oldest', 'views', 'likes', 'comments'}:
        sort = 'newest'
    if layout not in {'list', 'grid-2', 'grid-3'}:
        layout = 'list'
    return render_template('feed.html', posts=get_all_posts(sort), sort=sort, layout=layout)


@app.get('/appearance')
def appearance():
    return render_template('appearance.html')


@app.route('/about')
def about():
    return render_template('about.html', user=get_user())


@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user():
        return redirect(url_for('index'))
    errors = []
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        login = request.form.get('login', '').strip()
        password = request.form.get('password', '')
        if not name or len(name) > 60:
            errors.append('Вкажіть ім’я (до 60 символів).')
        if not login or len(login) > 40 or not login.replace('_', '').isalnum():
            errors.append('Логін має містити літери, цифри або знак підкреслення (до 40 символів).')
        if len(password) < 10 or len(password) > 128:
            errors.append('Пароль має містити від 10 до 128 символів.')
        if get_user_by_login(login):
            errors.append('Такий логін уже зайнятий.')
        if not errors:
            register_user(name, login, generate_password_hash(password))
            user = get_user_by_login(login)
            theme, color_seed = session.get('theme', 'light'), session.get('color_seed', 'violet')
            session.clear()
            session['theme'], session['color_seed'] = theme, color_seed
            session['USER_ID'] = user['user_id']
            session['csrf_token'] = secrets.token_urlsafe(32)
            session.permanent = True
            return redirect(url_for('index'))
    return render_template('register.html', errors=errors)


@app.route('/auth', methods=['GET', 'POST'])
@app.route('/login', methods=['GET', 'POST'])
def auth():
    if current_user():
        return redirect(url_for('index'))
    errors = []
    if request.method == 'POST':
        user = get_user_by_login(request.form.get('login', '').strip())
        password = request.form.get('password', '')
        if not user or not check_password_hash(user['password'], password):
            errors.append('Не вдалося увійти. Перевірте логін і пароль.')
        else:
            theme, color_seed = session.get('theme', 'light'), session.get('color_seed', 'violet')
            session.clear()
            session['theme'], session['color_seed'] = theme, color_seed
            session['USER_ID'] = user['user_id']
            session['csrf_token'] = secrets.token_urlsafe(32)
            session.permanent = request.form.get('remember') == '1'
            return redirect(url_for('index'))
    return render_template('auth.html', errors=errors)


@app.post('/out')
def out():
    theme, color_seed = session.get('theme', 'light'), session.get('color_seed', 'violet')
    session.clear()
    session['theme'], session['color_seed'] = theme, color_seed
    session.permanent = True
    return redirect(url_for('index'))


@app.post('/theme')
def toggle_theme():
    selected_theme = request.form.get('theme', 'light')
    selected_seed = request.form.get('color_seed', 'violet')
    if request.form.get('palette_change') == '1':
        current_theme = session.get('theme', 'light')
        selected_theme = 'dynamic-dark' if current_theme in {'dark', 'dynamic-dark'} else 'dynamic-light'
    if selected_theme in {'light', 'dark', 'dynamic-light', 'dynamic-dark', 'system'}:
        session['theme'] = selected_theme
    if selected_seed in {'violet', 'blue', 'green', 'rose', 'amber', 'teal', 'coral', 'mono'}:
        session['color_seed'] = selected_seed
    referrer = request.referrer
    target = referrer if referrer and urlsplit(referrer).netloc == request.host else url_for('index')
    response = redirect(target)
    cookie_options = {'max_age': 60 * 60 * 24 * 365, 'httponly': True,
                      'secure': request.is_secure, 'samesite': 'Lax', 'path': '/'}
    response.set_cookie('eugiblog_theme', session.get('theme', 'light'), **cookie_options)
    response.set_cookie('eugiblog_seed', session.get('color_seed', 'violet'), **cookie_options)
    return response


@app.route('/user/edit', methods=['GET', 'POST'])
def user_edit():
    user = require_admin()
    errors = []
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description_short = request.form.get('description_short', '').strip()
        description = request.form.get('description', '').strip()
        password = request.form.get('password', '')
        if not name or not description_short or not description:
            errors.append('Заповніть усі текстові поля.')
        if password and len(password) < 10:
            errors.append('Новий пароль має містити щонайменше 10 символів.')
        if password and password != request.form.get('password_confirm', ''):
            errors.append('Паролі не збігаються.')
        image_name = user['image']
        image = request.files.get('image')
        if image and image.filename:
            safe_name = secure_filename(image.filename)
            extension = safe_name.rsplit('.', 1)[-1].lower() if '.' in safe_name else ''
            if extension not in {'png', 'jpg', 'jpeg', 'webp'}:
                errors.append('Фото має бути PNG, JPG або WebP.')
            else:
                image_name = f"{uuid.uuid4().hex}.{extension}"
                image.save(os.path.join(PATH_STATIC, 'images', image_name))
        if not errors:
            update_user_profile(user['user_id'], name, description_short, description,
                                generate_password_hash(password) if password else user['password'], image_name)
            return redirect(url_for('about'))
    return render_template('user_edit.html', user=user, errors=errors)


@app.route('/post/category/<category_name>', methods=['GET', 'POST'])
def post_category(category_name):
    category = get_category_by_name(category_name)
    if not category:
        abort(404)
    errors = []
    if request.method == 'POST':
        require_admin()
        title = request.form.get('title', '').strip()
        body = request.form.get('post', '').strip()
        if not title or len(title) > 140:
            errors.append('Додай заголовок (до 140 символів).')
        if not body or len(body) > 10000:
            errors.append('Текст має містити від 1 до 10 000 символів.')
        filename = None
        image = request.files.get('image')
        if image and image.filename:
            safe_name = secure_filename(image.filename)
            extension = safe_name.rsplit('.', 1)[-1].lower() if '.' in safe_name else ''
            if extension not in {'png', 'jpg', 'jpeg', 'webp', 'gif'}:
                errors.append('Зображення має бути PNG, JPG, WebP або GIF.')
            else:
                filename = f"{uuid.uuid4().hex}.{extension}"
                image.save(os.path.join(PATH_UPLOADS, filename))
        if not errors:
            add_post(category['category_id'], body, title, filename)
            return redirect(url_for('post_category', category_name=category_name))
    sort = request.args.get('sort', 'newest')
    layout = request.args.get('layout', 'list')
    if sort not in {'newest', 'oldest', 'views', 'likes', 'comments'}:
        sort = 'newest'
    if layout not in {'list', 'grid-2', 'grid-3'}:
        layout = 'list'
    return render_template('post_category.html', category=category,
                           posts=get_posts(category['category_id'], sort), errors=errors, sort=sort, layout=layout)


@app.route('/post/view/<int:post_id>')
def post_view(post_id):
    post = get_post(post_id)
    if not post:
        abort(404)
    category = get_category(post['category_id'])
    user = current_user()
    identity = f'user:{user["user_id"]}' if user else f'anon:{session.setdefault("VISITOR_ID", secrets.token_urlsafe(32))}'
    viewer_key = hmac.new(app.config['SECRET_KEY'].encode(), identity.encode(), 'sha256').hexdigest()
    record_post_view(post_id, viewer_key, user['user_id'] if user else None)
    likes, liked = get_like_data(post_id, user['user_id'] if user else None)
    return render_template('post_view.html', category=category, post=post,
                           comments=get_comments(post_id), likes=likes, liked=liked, metrics=get_post_metrics(post_id))


@app.post('/post/<int:post_id>/like')
def like_post(post_id):
    user = require_user()
    if not get_post(post_id):
        abort(404)
    toggle_like(post_id, user['user_id'])
    return redirect(url_for('post_view', post_id=post_id))


@app.post('/post/<int:post_id>/comment')
def comment_post(post_id):
    user = require_user()
    if not get_post(post_id):
        abort(404)
    text = request.form.get('text', '').strip()
    if not text or len(text) > 2000:
        abort(400, description='Коментар має містити від 1 до 2000 символів.')
    add_comment(post_id, user['user_id'], text)
    return redirect(url_for('post_view', post_id=post_id) + '#comments')


@app.post('/post/delete/<int:post_id>/<category_name>')
def delete_post(post_id, category_name):
    require_admin()
    del_post(post_id)
    return redirect(url_for('post_category', category_name=category_name))


if __name__ == '__main__':
    app.run(debug=True)
