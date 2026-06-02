from flask import Blueprint, request, jsonify
from database import db
from models.topic_model import Topic
from datetime import datetime

topics_bp = Blueprint('topics', __name__)


@topics_bp.route('/', methods=['GET'])
def get_all_topics():
    category   = request.args.get('category')
    session_id = request.args.get('session_id', type=int)
    skip       = request.args.get('skip', 0, type=int)
    limit      = request.args.get('limit', 50, type=int)

    query = Topic.query
    if category:
        query = query.filter_by(category=category)
    if session_id:
        query = query.filter_by(session_id=session_id)

    topics = query.order_by(Topic.created_at.desc()).offset(skip).limit(limit).all()
    return jsonify([t.to_dict() for t in topics]), 200


@topics_bp.route('/<int:topic_id>', methods=['GET'])
def get_topic(topic_id):
    topic = Topic.query.get_or_404(topic_id, description='Topic not found')
    return jsonify(topic.to_dict()), 200


@topics_bp.route('/', methods=['POST'])
def create_topic():
    data = request.get_json()
    if not data or not data.get('title'):
        return jsonify({'error': 'title is required'}), 400

    topic = Topic(
        title         = data['title'],
        description   = data.get('description'),
        url           = data.get('url'),
        category      = data.get('category'),
        tags          = data.get('tags'),
        image_url     = data.get('image_url'),
        rabbit_depth  = data.get('rabbit_depth', 1),
        interest_score= data.get('interest_score', 0.0),
        session_id    = data.get('session_id'),
    )
    db.session.add(topic)
    db.session.commit()
    return jsonify(topic.to_dict()), 201


@topics_bp.route('/<int:topic_id>', methods=['PUT'])
def update_topic(topic_id):
    topic = Topic.query.get_or_404(topic_id, description='Topic not found')
    data  = request.get_json() or {}

    for field in ('title', 'description', 'url', 'category', 'tags',
                  'image_url', 'rabbit_depth', 'interest_score'):
        if field in data:
            setattr(topic, field, data[field])

    topic.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify(topic.to_dict()), 200


@topics_bp.route('/<int:topic_id>', methods=['DELETE'])
def delete_topic(topic_id):
    topic = Topic.query.get_or_404(topic_id, description='Topic not found')
    db.session.delete(topic)
    db.session.commit()
    return jsonify({'message': 'Topic deleted successfully'}), 200


@topics_bp.route('/stats/categories', methods=['GET'])
def category_stats():
    from sqlalchemy import func
    results = (
        db.session.query(Topic.category, func.count(Topic.id))
        .group_by(Topic.category)
        .all()
    )
    return jsonify([{'category': r[0] or 'Uncategorized', 'count': r[1]} for r in results]), 200


@topics_bp.route('/stats/depth', methods=['GET'])
def depth_stats():
    from sqlalchemy import func
    results = (
        db.session.query(Topic.rabbit_depth, func.count(Topic.id))
        .group_by(Topic.rabbit_depth)
        .all()
    )
    return jsonify([{'depth': r[0], 'count': r[1]} for r in results]), 200
