# PrimeHaven — Real Estate Management System

A full-stack real estate marketplace built with **Flask** (Python) and **MySQL**, featuring role-based authentication, full CRUD for property listings, a favorites system, and a polished responsive UI.

## Features

- **Role-based auth** — Admin (manage listings) and Viewer (browse, save favorites)
- **Property CRUD** — Add, edit, delete, and search/filter listings
- **Favorites** — Save/unsave properties with AJAX toggle and persistent storage
- **Search & filter** — By keyword, location, and bedroom count
- **Professional UI** — Hero banner, featured cards, animated stats, property detail pages, footer pages (Support, Contact, FAQ, Privacy)
- **MySQL backend** — via `mysql.exe` CLI wrapper (no pip-dependent DB drivers needed)

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3, Flask 3.1, Jinja2 |
| Database | MySQL 8.0 (via `mysql_cli.py` subprocess wrapper) |
| Auth | Session-based with `werkzeug.security` password hashing |
| Frontend | Vanilla CSS (custom properties, grid, flexbox), vanilla JS |

## Quick Start

1. Ensure MySQL 8.0 is running on `localhost:3306`
2. Create a database named `realestate`
3. Set environment variables (or create a `.env` file):

```
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASS=your_password
DB_NAME=realestate
MYSQL_BIN=C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe
```

4. Install Python dependencies:

```
pip install flask werkzeug
```

5. Run the app:

```
python app.py
```

Or with `flask` CLI:

```
flask run
```

6. Open `http://localhost:800/` (or `http://localhost:5000/` with `flask run`)
7. Visit `/setup` to create the first admin account
8. Seed sample data (optional):

```
python seed.py
```

## Project Structure

```
├── app.py              # Flask routes, auth decorators, DB init
├── mysql_cli.py        # MySQL subprocess wrapper (connector-less)
├── seed.py             # Sample property data seeder (30 listings)
├── static/
│   ├── style.css       # All styles (custom properties, responsive)
│   ├── script.js       # Client-side interactivity (toasts, AJAX, anims)
│   └── images/         # Property thumbnail images
├── templates/
│   ├── index.html      # Homepage (hero, featured cards, stats, CTA)
│   ├── list.html       # Browse all properties (table + search)
│   ├── property.html   # Property detail page (hero, sidebar, features)
│   ├── add.html        # Add property form
│   ├── edit.html       # Edit property form
│   ├── login.html      # Login page
│   ├── register.html   # Registration page
│   ├── favorites.html  # Saved properties grid
│   ├── setup.html      # First-run admin account creation
│   ├── support.html    # Support center (chat, phone, email, KB)
│   ├── contact.html    # Contact form + office info
│   ├── faq.html        # Frequently asked questions
│   ├── privacy.html    # Privacy policy
│   ├── 403.html        # Access denied
│   └── 404.html        # Not found
└── .env.example        # Environment variable reference
```

## Routes

| Route | Method | Auth | Description |
|---|---|---|---|---|
| `/` | GET | Public | Homepage |
| `/login` | GET, POST | Public | Login |
| `/register` | GET, POST | Public | Create viewer account |
| `/logout` | GET | Any | Log out |
| `/setup` | GET, POST | Public (first-run) | Create admin account |
| `/list` | GET | Login required | Browse/search properties |
| `/property/<id>` | GET | Login required | Property detail |
| `/add` | GET, POST | Admin only | Add property |
| `/edit/<id>` | GET, POST | Admin only | Edit property |
| `/delete/<id>` | POST | Admin only | Delete property |
| `/favorite/<id>` | POST | Login required | Toggle favorite |
| `/api/favorite/<id>` | POST | Login required | AJAX toggle favorite |
| `/favorites` | GET | Login required | View saved properties |
| `/support` | GET | Public | Support center |
| `/contact` | GET | Public | Contact page |
| `/faq` | GET | Public | FAQ page |
| `/privacy` | GET | Public | Privacy policy |

## Why `mysql_cli.py`?

The project uses a custom MySQL wrapper (`mysql_cli.py`) instead of `pymysql` or `mysql-connector-python` because the development environment has no outbound internet access from the Python virtual environment, making `pip install` unavailable for packages not already cached. The wrapper calls the local `mysql.exe` CLI via `subprocess`, parses tab-delimited output into dict-like row objects, and handles parameter quoting inline.
