#pradeep
from database import db
from datetime import datetime

class Topic(db.Model):
    __tablename__ = 'topics'

    id            = db.Column(db.Integer, primary_key=True)
    title         = db.Column(db.String(255), nullable=False)
    description   = db.Column(db.Text, nullable=True)
    url           = db.Column(db.String(1000), nullable=True)
    category      = db.Column(db.String(100), nullable=True)
    tags          = db.Column(db.String(500), nullable=True)   # comma-separated
    image_url     = db.Column(db.String(1000), nullable=True)
    rabbit_depth  = db.Column(db.Integer, default=1)
    interest_score= db.Column(db.Float, default=0.0)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at    = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    session_id    = db.Column(db.Integer, db.ForeignKey('sessions.id'), nullable=True)

    session   = db.relationship('Session', back_populates='topics')
    bookmarks = db.relationship('Bookmark', back_populates='topic', cascade='all, delete')

    def to_dict(self):
        return {
            'id':             self.id,
            'title':          self.title,
            'description':    self.description,
            'url':            self.url,
            'category':       self.category,
            'tags':           self.tags,
            'image_url':      self.image_url,
            'rabbit_depth':   self.rabbit_depth,
            'interest_score': self.interest_score,
            'session_id':     self.session_id,
            'created_at':     self.created_at.isoformat() if self.created_at else None,
            'updated_at':     self.updated_at.isoformat() if self.updated_at else None,
        }
