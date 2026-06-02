#pradeep
from database import db
from datetime import datetime

class Session(db.Model):
    __tablename__ = 'sessions'

    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=True)
    start_topic = db.Column(db.String(255), nullable=True)
    status      = db.Column(db.String(50), default='active')  # active | paused | completed
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at  = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    topics = db.relationship('Topic', back_populates='session', cascade='all, delete')

    def to_dict(self, include_topics=False):
        data = {
            'id':          self.id,
            'name':        self.name,
            'description': self.description,
            'start_topic': self.start_topic,
            'status':      self.status,
            'topic_count': len(self.topics),
            'created_at':  self.created_at.isoformat() if self.created_at else None,
            'updated_at':  self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_topics:
            data['topics'] = [t.to_dict() for t in self.topics]
        return data
