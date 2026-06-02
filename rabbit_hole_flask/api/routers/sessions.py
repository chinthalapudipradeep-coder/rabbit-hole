#pradeep
from flask import Blueprint, request, jsonify
from database import db
from models.session_model import Session
from datetime import datetime

sessions_bp = Blueprint('sessions', __name__)


@sessions_bp.route('/', methods=['GET'])
def get_all_sessions():
    sessions = Session.query.order_by(Session.created_at.desc()).all()
    return jsonify([s.to_dict() for s in sessions]), 200


@sessions_bp.route('/<int:session_id>', methods=['GET'])
def get_session(session_id):
    session = Session.query.get_or_404(session_id, description='Session not found')
    return jsonify(session.to_dict(include_topics=True)), 200


@sessions_bp.route('/', methods=['POST'])
def create_session():
    data = request.get_json()
    if not data or not data.get('name'):
        return jsonify({'error': 'name is required'}), 400

    session = Session(
        name        = data['name'],
        description = data.get('description'),
        start_topic = data.get('start_topic'),
        status      = data.get('status', 'active'),
    )
    db.session.add(session)
    db.session.commit()
    return jsonify(session.to_dict()), 201


@sessions_bp.route('/<int:session_id>', methods=['PUT'])
def update_session(session_id):
    session = Session.query.get_or_404(session_id, description='Session not found')
    data    = request.get_json() or {}

    for field in ('name', 'description', 'status'):
        if field in data:
            setattr(session, field, data[field])

    session.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify(session.to_dict()), 200


@sessions_bp.route('/<int:session_id>', methods=['DELETE'])
def delete_session(session_id):
    session = Session.query.get_or_404(session_id, description='Session not found')
    db.session.delete(session)
    db.session.commit()
    return jsonify({'message': 'Session deleted successfully'}), 200


@sessions_bp.route('/<int:session_id>/complete', methods=['POST'])
def complete_session(session_id):
    session = Session.query.get_or_404(session_id, description='Session not found')
    session.status     = 'completed'
    session.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify({'message': 'Session marked as completed'}), 200
