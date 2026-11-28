from dataclasses import asdict, dataclass


@dataclass
class Person:
    id: str
    name: str
    age: int
    male: bool

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Bar:
    id: str
    name: str
    city: str
    rating: float

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Cocktail:
    id: str
    name: str
    base_spirit: str
    volume_dl: float
    alcohol_percent: float
    price_huf: int
    bartender_id: str
    bar_id: str

    def to_dict(self) -> dict:
        return asdict(self)