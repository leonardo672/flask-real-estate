import sqlite3
import random

DATABASE = 'database.db'

properties = [
    "Modern Apartment", "Cozy Studio", "Spacious Family Home", "Luxury Villa",
    "Downtown Loft", "Suburban House", "Beachfront Condo", "Mountain Cabin",
    "City Penthouse", "Garden Cottage", "Townhouse", "Duplex",
    "Executive Mansion", "Lake House", "Country Estate",
]

descriptions = [
    "Bright and airy with floor-to-ceiling windows and an open-plan layout.",
    "Recently renovated with hardwood floors and stainless steel appliances.",
    "Quiet neighborhood, close to schools and public transport.",
    "Panoramic views, private pool, and landscaped gardens.",
    "Modern finishes, smart home features, and secure parking included.",
    "Charming character home with original fireplaces and high ceilings.",
    "Steps from the beach with direct ocean views and a large balcony.",
    "Surrounded by nature, perfect for weekend getaways or full-time living.",
    "Prime downtown location with rooftop terrace and gym access.",
    "Gated community with 24/7 security and clubhouse facilities.",
    "Energy-efficient design with solar panels and smart thermostat.",
    "Corner unit with abundant natural light and premium finishes.",
]

locations = [
    "Manhattan, NY", "Brooklyn, NY", "San Francisco, CA", "Los Angeles, CA",
    "Austin, TX", "Seattle, WA", "Chicago, IL", "Miami, FL",
    "Denver, CO", "Portland, OR", "Nashville, TN", "Boston, MA",
    "Atlanta, GA", "San Diego, CA", "Dallas, TX",
]

areas = [
    (250, 450, 0, 1),     # studio / small apt
    (500, 900, 1, 1),     # 1-bed
    (900, 1400, 2, 1),    # 2-bed / 1-bath
    (1000, 1600, 2, 2),   # 2-bed / 2-bath
    (1400, 2000, 3, 2),   # 3-bed / 2-bath
    (1600, 2500, 3, 3),   # 3-bed / 3-bath
    (2000, 3500, 4, 3),   # 4-bed / 3-bath
    (2500, 5000, 4, 4),   # 4-bed / 4-bath
    (3000, 6000, 5, 4),   # 5-bed / 4-bath
    (3500, 8000, 5, 5),   # 5-bed / 5-bath
]

def random_price(area, bedrooms, location):
    base_per_sqft = random.randint(200, 800)
    premium = 1.0 + (bedrooms * 0.05)
    loc_premiums = {
        "Manhattan": 2.0, "San Francisco": 1.8, "Brooklyn": 1.4,
        "Los Angeles": 1.3, "Miami": 1.3, "Boston": 1.3,
        "Seattle": 1.2, "Austin": 1.0, "Denver": 1.0,
        "Portland": 0.95, "Nashville": 0.9, "Atlanta": 0.85,
        "Dallas": 0.85, "Chicago": 1.1, "San Diego": 1.3,
    }
    loc_mult = next((v for k, v in loc_premiums.items() if k in location), 1.0)
    price = area * base_per_sqft * premium * loc_mult
    price = round(price / 10000) * 10000
    return max(price, 50000)

def seed():
    conn = sqlite3.connect(DATABASE)
    conn.execute("""CREATE TABLE IF NOT EXISTS properties (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT,
        price REAL,
        location TEXT,
        bedrooms INTEGER,
        bathrooms INTEGER,
        area REAL
    )""")
    conn.execute("DELETE FROM properties")
    for _ in range(30):
        title = random.choice(properties)
        desc = random.choice(descriptions)
        loc = random.choice(locations)
        area_range = random.choice(areas)
        area = random.randint(area_range[0], area_range[1])
        bedrooms = area_range[2]
        bathrooms = area_range[3]
        # occasionally tweak bedrooms/bathrooms for variety
        if random.random() < 0.3:
            bedrooms += random.choice([-1, 0, 1])
            bedrooms = max(0, bedrooms)
        if random.random() < 0.3:
            bathrooms += random.choice([-1, 0, 1])
            bathrooms = max(1, bathrooms)
        price = random_price(area, bedrooms, loc)
        conn.execute(
            "INSERT INTO properties (title, description, price, location, bedrooms, bathrooms, area) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (title, desc, price, loc, bedrooms, bathrooms, area),
        )
    conn.commit()
    count = conn.execute("SELECT COUNT(*) FROM properties").fetchone()[0]
    print(f"Seeded {count} properties.")
    conn.close()

if __name__ == "__main__":
    seed()
