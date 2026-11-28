import random

from faker import Faker

from data.basic.model_dataclasses import Bar, Cocktail, Person


DEBRECEN_BARS = [
    ("Ibolya Presszó", "Debrecen"),
    ("Incognito Club", "Debrecen"),
    ("Stay Beer Bar", "Debrecen"),
    ("Bakelit Music Café", "Debrecen"),
    ("Sheldon's", "Debrecen"),
    ("Maszek", "Debrecen"),
    ("Nagyerdei Víztorony", "Debrecen"),
    ("Víg Kend", "Debrecen"),
    ("Kálvin Söröző", "Debrecen"),
    ("Füredi Söröző", "Debrecen"),
]

COCKTAIL_NAMES = [
    "Mojito", "Piña Colada", "Margarita", "Cosmopolitan", "Daiquiri",
    "Negroni", "Aperol Spritz", "Mai Tai", "Sex on the Beach", "Tequila Sunrise",
    "Long Island Iced Tea", "Espresso Martini", "Whiskey Sour", "Bloody Mary",
]

BASE_SPIRITS = ["Rum", "Vodka", "Gin", "Tequila", "Whiskey", "Prosecco", "Alkoholmentes"]
VOLUMES_DL = [1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0]


def generate_people(n: int, min_age: int = 18, max_age: int = 65, locale: str = "hu_HU") -> list[Person]:
    if n <= 0:
        raise ValueError("n must be greater than 0")
    if not 18 <= min_age <= max_age:
        raise ValueError("invalid age range")

    fake = Faker(locale)
    people: list[Person] = []
    for i in range(n):
        people.append(
            Person(
                id=f"PER-{i + 1:04d}",
                name=fake.name(),
                age=random.randint(min_age, max_age),
                male=random.choice([True, False]),
            )
        )
    return people


def generate_bars(n: int, min_rating: float = 3.0, max_rating: float = 5.0) -> list[Bar]:
    if n <= 0:
        raise ValueError("n must be greater than 0")
    if not 1.0 <= min_rating <= max_rating <= 5.0:
        raise ValueError("invalid rating range")

    bars: list[Bar] = []
    for i in range(n):
        if i < len(DEBRECEN_BARS):
            name, city = DEBRECEN_BARS[i]
        else:
            name = f"Bar #{i + 1}"
            city = "Debrecen"
        bars.append(
            Bar(
                id=f"BAR-{i + 1:04d}",
                name=name,
                city=city,
                rating=round(random.uniform(min_rating, max_rating), 1),
            )
        )
    return bars


def generate_cocktails(
    n: int,
    people: list[Person],
    bars: list[Bar],
    min_alcohol: float = 4.0,
    max_alcohol: float = 35.0,
    min_price: int = 1600,
    max_price: int = 4800,
) -> list[Cocktail]:
    if n <= 0:
        raise ValueError("n must be greater than 0")
    if not people:
        raise ValueError("people list cannot be empty")
    if not bars:
        raise ValueError("bars list cannot be empty")
    if not 0.0 <= min_alcohol <= max_alcohol <= 100.0:
        raise ValueError("invalid alcohol range")
    if not 0 < min_price <= max_price:
        raise ValueError("invalid price range")

    cocktails: list[Cocktail] = []
    for i in range(n):
        spirit = random.choice(BASE_SPIRITS)
        is_alcoholic = spirit != "Alkoholmentes"
        alcohol = round(random.uniform(min_alcohol, max_alcohol), 1) if is_alcoholic else 0.0
        bartender = random.choice(people)
        bar = random.choice(bars)
        cocktails.append(
            Cocktail(
                id=f"CKT-{i + 1:04d}",
                name=f"{random.choice(COCKTAIL_NAMES)} #{i + 1}",
                base_spirit=spirit,
                volume_dl=random.choice(VOLUMES_DL),
                alcohol_percent=alcohol,
                price_huf=random.randrange(min_price, max_price + 1, 100),
                bartender_id=bartender.id,
                bar_id=bar.id,
            )
        )
    return cocktails