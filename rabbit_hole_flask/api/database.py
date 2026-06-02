from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

def init_db():
    """Create all tables if they don't exist."""
    from models.topic_model import Topic
    from models.session_model import Session
    from models.bookmark_model import Bookmark
    db.create_all()
    print("✅ Database tables created.")
