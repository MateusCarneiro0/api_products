from flask_sqlalchemy import SQLAlchemy
from contextvars import ContextVar

current_token: ContextVar[str | None] = ContextVar("current_token", default=None)

db = SQLAlchemy()
