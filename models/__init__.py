from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
from .notes import Note
from .users import User