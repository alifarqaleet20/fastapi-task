import json
import os
from urllib.parse import quote_plus

# Resolve path to config.json relative to the project root (two levels up from this file)
_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_CONFIG_PATH = os.path.join(_BASE_DIR, "config.json")

with open(_CONFIG_PATH, "r") as _f:
    _raw = json.load(_f)


class _DatabaseSettings:
    host: str = _raw["database"]["host"]
    port: int = _raw["database"]["port"]
    name: str = _raw["database"]["name"]
    user: str = _raw["database"]["user"]
    password: str = _raw["database"]["password"]


class _JWTSettings:
    secret_key: str = _raw["jwt"]["secret_key"]
    algorithm: str = _raw["jwt"]["algorithm"]
    access_token_expire_minutes: int = _raw["jwt"]["access_token_expire_minutes"]


class Settings:
    database = _DatabaseSettings()
    jwt = _JWTSettings()

    @property
    def database_url(self) -> str:
        db = self.database
        # URL-encode user and password to handle special characters (e.g. @ # %)
        user = quote_plus(db.user)
        password = quote_plus(db.password)
        return f"postgresql://{user}:{password}@{db.host}:{db.port}/{db.name}"


settings = Settings()
