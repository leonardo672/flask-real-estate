from flask import Flask, render_template, request, redirect, url_for, g
import sqlite3

app = Flask(__name__)
DATABASE = 'database.db'


def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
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
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            price REAL,
            location TEXT,
            bedrooms INTEGER,
            bathrooms INTEGER,
            area REAL
        )''')
        db.commit()


@app.route('/')
def index():
    db = get_db()
    featured = db.execute(
        'SELECT * FROM properties ORDER BY price DESC LIMIT 6'
    ).fetchall()
    total = db.execute('SELECT COUNT(*) FROM properties').fetchone()[0]
    avg_price = db.execute('SELECT AVG(price) FROM properties').fetchone()[0]
    total_bedrooms = db.execute('SELECT SUM(bedrooms) FROM properties').fetchone()[0]
    return render_template('index.html', featured=featured, total=total,
                           avg_price=round(avg_price or 0), total_bedrooms=total_bedrooms or 0)


@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        price = request.form['price']
        location = request.form['location']
        bedrooms = request.form['bedrooms']
        bathrooms = request.form['bathrooms']
        area = request.form['area']
        db = get_db()
        db.execute('INSERT INTO properties (title, description, price, location, bedrooms, bathrooms, area) VALUES (?, ?, ?, ?, ?, ?, ?)',
                   [title, description, price, location, bedrooms, bathrooms, area])
        db.commit()
        return redirect(url_for('list_properties'))
    return render_template('add.html')


@app.route('/list')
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
    query += ' ORDER BY price DESC'
    properties = db.execute(query, params).fetchall()
    return render_template('list.html', properties=properties)


@app.route('/property/<int:property_id>')
def view_property(property_id):
    db = get_db()
    p = db.execute('SELECT * FROM properties WHERE id = ?', [property_id]).fetchone()
    if p is None:
        return render_template('404.html'), 404
    return render_template('property.html', p=p)


@app.route('/edit/<int:property_id>', methods=['GET', 'POST'])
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
        db.execute('''UPDATE properties SET title=?, description=?, price=?, location=?,
                       bedrooms=?, bathrooms=?, area=? WHERE id=?''',
                   [title, description, price, location, bedrooms, bathrooms, area, property_id])
        db.commit()
        return redirect(url_for('view_property', property_id=property_id))
    p = db.execute('SELECT * FROM properties WHERE id = ?', [property_id]).fetchone()
    if p is None:
        return render_template('404.html'), 404
    return render_template('edit.html', p=p)


@app.route('/delete/<int:property_id>', methods=['POST'])
def delete_property(property_id):
    db = get_db()
    db.execute('DELETE FROM properties WHERE id = ?', [property_id])
    db.commit()
    return redirect(url_for('list_properties'))


if __name__ == '__main__':
    init_db()
    app.run(debug=True)
