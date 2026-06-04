from flask import Flask, render_template, request, redirect, url_for, g, session, abort, flash
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
import mysql_cli
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)


def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = mysql_cli.connect()
    return db


@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()


def init_db():
    with app.app_context():
        db = get_db()
        db.execute('''CREATE TABLE IF NOT EXISTS properties (
            id INT AUTO_INCREMENT PRIMARY KEY,
            title VARCHAR(255) NOT NULL,
            description TEXT,
            price DECIMAL(12,2),
            location VARCHAR(255),
            bedrooms INT,
            bathrooms INT,
            area DECIMAL(10,2),
            image_url VARCHAR(500)
        )''')
        db.execute('''CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(100) NOT NULL UNIQUE,
            password_hash VARCHAR(255) NOT NULL,
            role VARCHAR(20) NOT NULL DEFAULT 'viewer'
        )''')
        db.execute('''CREATE TABLE IF NOT EXISTS favorites (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            property_id INT NOT NULL,
            UNIQUE KEY (user_id, property_id)
        )''')
        # Migrate: add image_url if missing from existing table
        col_check = db.execute(
            "SELECT COUNT(*) FROM information_schema.COLUMNS "
            "WHERE TABLE_SCHEMA = ? AND TABLE_NAME = 'properties' AND COLUMN_NAME = 'image_url'",
            [mysql_cli.DB_NAME]
        ).fetchone()
        if col_check and col_check[0] == 0:
            db.execute("ALTER TABLE properties ADD COLUMN image_url VARCHAR(500)")
        db.commit()


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login', next=request.url))
        if session.get('role') != 'admin':
            abort(403)
        return f(*args, **kwargs)
    return decorated


@app.context_processor
def inject_user():
    count = 0
    if 'user_id' in session:
        db = get_db()
        row = db.execute('SELECT COUNT(*) FROM favorites WHERE user_id = ?', [session['user_id']]).fetchone()
        count = row[0]
    return dict(
        is_admin=session.get('role') == 'admin',
        is_logged_in='user_id' in session,
        username=session.get('username', ''),
        favorite_count=count,
    )


def admin_exists():
    db = get_db()
    row = db.execute("SELECT COUNT(*) FROM users WHERE role = 'admin'").fetchone()
    return row[0] > 0


def get_favorited_ids(user_id):
    db = get_db()
    rows = db.execute('SELECT property_id FROM favorites WHERE user_id = ?', [user_id]).fetchall()
    return {row['property_id'] for row in rows}


@app.route('/api/favorite/<int:property_id>', methods=['POST'])
@login_required
def toggle_favorite_api(property_id):
    db = get_db()
    user_id = session['user_id']
    existing = db.execute(
        'SELECT id FROM favorites WHERE user_id = ? AND property_id = ?',
        [user_id, property_id]
    ).fetchone()
    if existing:
        db.execute('DELETE FROM favorites WHERE id = ?', [existing['id']])
        favorited = False
    else:
        db.execute('INSERT INTO favorites (user_id, property_id) VALUES (?, ?)',
                   [user_id, property_id])
        favorited = True
    db.commit()
    return {'favorited': favorited}


@app.route('/favorite/<int:property_id>', methods=['POST'])
@login_required
def toggle_favorite(property_id):
    db = get_db()
    user_id = session['user_id']
    existing = db.execute(
        'SELECT id FROM favorites WHERE user_id = ? AND property_id = ?',
        [user_id, property_id]
    ).fetchone()
    if existing:
        db.execute('DELETE FROM favorites WHERE id = ?', [existing['id']])
    else:
        db.execute('INSERT INTO favorites (user_id, property_id) VALUES (?, ?)',
                   [user_id, property_id])
    db.commit()
    return redirect(request.referrer or url_for('index'))


@app.route('/favorites')
@login_required
def favorites():
    db = get_db()
    favs = db.execute(
        'SELECT p.* FROM properties p JOIN favorites f ON p.id = f.property_id '
        'WHERE f.user_id = ? ORDER BY p.id ASC',
        [session['user_id']]
    ).fetchall()
    return render_template('favorites.html', properties=favs)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        if not username:
            return render_template('login.html', error='Username is required.')
        db = get_db()
        user = db.execute(
            'SELECT * FROM users WHERE username = ?', [username]
        ).fetchone()
        if user:
            if check_password_hash(user['password_hash'], password):
                session['user_id'] = user['id']
                session['username'] = user['username']
                session['role'] = user['role']
                flash(f'Welcome back, {username}!', 'success')
                next_url = request.args.get('next') or url_for('index')
                return redirect(next_url)
            else:
                return render_template('login.html', error='Wrong password.')
        else:
            return render_template('login.html', error='User not found. Please register first.',
                                   needs_setup=not admin_exists())
    return render_template('login.html', needs_setup=not admin_exists())


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        if not username or not password:
            return render_template('register.html', error='Username and password required.')
        db = get_db()
        existing = db.execute('SELECT id FROM users WHERE username = ?', [username]).fetchone()
        if existing:
            return render_template('register.html', error='Username already taken.')
        pw_hash = generate_password_hash(password)
        db.execute('INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)',
                   [username, pw_hash, 'viewer'])
        db.commit()
        user = db.execute('SELECT * FROM users WHERE username = ?', [username]).fetchone()
        session['user_id'] = user['id']
        session['username'] = user['username']
        session['role'] = user['role']
        flash(f'User "{username}" registered successfully!', 'success')
        return redirect(url_for('index'))
    return render_template('register.html')


@app.route('/setup', methods=['GET', 'POST'])
def setup():
    if admin_exists():
        return redirect(url_for('login'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        if not username or not password:
            return render_template('setup.html', error='All fields required.')
        db = get_db()
        pw_hash = generate_password_hash(password)
        db.execute(
            'INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)',
            [username, pw_hash, 'admin'],
        )
        db.commit()
        return redirect(url_for('login'))
    return render_template('setup.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))


@app.route('/')
def index():
    db = get_db()
    featured = db.execute(
        'SELECT * FROM properties ORDER BY id ASC LIMIT 6'
    ).fetchall()
    total = db.execute('SELECT COUNT(*) FROM properties').fetchone()[0]
    avg_price = db.execute('SELECT AVG(price) FROM properties').fetchone()[0]
    total_bedrooms = db.execute('SELECT SUM(bedrooms) FROM properties').fetchone()[0]
    return render_template('index.html', featured=featured, total=total,
                           avg_price=round(avg_price or 0), total_bedrooms=total_bedrooms or 0)


@app.route('/add', methods=['GET', 'POST'])
@admin_required
def add():
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        price = request.form['price']
        location = request.form['location']
        bedrooms = request.form['bedrooms']
        bathrooms = request.form['bathrooms']
        area = request.form['area']
        image_url = request.form.get('image_url', '')
        db = get_db()
        db.execute('INSERT INTO properties (title, description, price, location, bedrooms, bathrooms, area, image_url) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
                   [title, description, price, location, bedrooms, bathrooms, area, image_url])
        db.commit()
        return redirect(url_for('list_properties'))
    return render_template('add.html')


@app.route('/list')
@login_required
def list_properties():
    db = get_db()
    q = request.args.get('q', '').strip()
    bedrooms = request.args.get('bedrooms', '').strip()
    query = 'SELECT * FROM properties WHERE 1=1'
    params = []
    if q:
        query += ' AND (title LIKE ? OR location LIKE ? OR description LIKE ?)'
        like = f'%{q}%'
        params.extend([like, like, like])
    if bedrooms and bedrooms.isdigit():
        query += ' AND bedrooms >= ?'
        params.append(int(bedrooms))
    query += ' ORDER BY id ASC'
    properties = db.execute(query, params).fetchall()
    favorited_ids = get_favorited_ids(session['user_id'])
    return render_template('list.html', properties=properties, favorited_ids=favorited_ids)


@app.route('/property/<int:property_id>')
@login_required
def view_property(property_id):
    db = get_db()
    p = db.execute('SELECT * FROM properties WHERE id = ?', [property_id]).fetchone()
    if p is None:
        return render_template('404.html'), 404
    is_fav = property_id in get_favorited_ids(session['user_id'])
    return render_template('property.html', p=p, is_fav=is_fav)


@app.route('/edit/<int:property_id>', methods=['GET', 'POST'])
@admin_required
def edit_property(property_id):
    db = get_db()
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        price = request.form['price']
        location = request.form['location']
        bedrooms = request.form['bedrooms']
        bathrooms = request.form['bathrooms']
        area = request.form['area']
        image_url = request.form.get('image_url', '')
        db.execute('''UPDATE properties SET title=?, description=?, price=?, location=?,
                       bedrooms=?, bathrooms=?, area=?, image_url=? WHERE id=?''',
                   [title, description, price, location, bedrooms, bathrooms, area, image_url, property_id])
        db.commit()
        return redirect(url_for('view_property', property_id=property_id))
    p = db.execute('SELECT * FROM properties WHERE id = ?', [property_id]).fetchone()
    if p is None:
        return render_template('404.html'), 404
    return render_template('edit.html', p=p)


@app.route('/delete/<int:property_id>', methods=['POST'])
@admin_required
def delete_property(property_id):
    db = get_db()
    db.execute('DELETE FROM properties WHERE id = ?', [property_id])
    db.commit()
    return redirect(url_for('list_properties'))


@app.route('/support')
def support():
    return render_template('support.html')


@app.route('/contact')
def contact():
    return render_template('contact.html')


@app.route('/faq')
def faq():
    return render_template('faq.html')


@app.route('/privacy')
def privacy():
    return render_template('privacy.html')


@app.errorhandler(403)
def forbidden(e):
    return render_template('403.html'), 403


# Initialize DB tables on startup regardless of how the app is run
with app.app_context():
    init_db()

if __name__ == '__main__':
    app.run(debug=True, port=800)
