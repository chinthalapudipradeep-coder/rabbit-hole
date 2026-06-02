#pradeep
from database import db
from datetime import datetime

class Bookmark(db.Model):
    __tablename__ = 'bookmarks'

    id         = db.Column(db.Integer, primary_key=True)
    title      = db.Column(db.String(255), nullable=False)
    url        = db.Column(db.String(1000), nullable=False)
    notes      = db.Column(db.Text, nullable=True)
    topic_id   = db.Column(db.Integer, db.ForeignKey('topics.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    topic = db.relationship('Topic', back_populates='bookmarks')

    def to_dict(self):
        return {
            'id':         self.id,
            'title':      self.title,
            'url':        self.url,
            'notes':      self.notes,
            'topic_id':   self.topic_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
