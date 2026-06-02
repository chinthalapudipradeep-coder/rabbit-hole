#pradeep
from flask import Blueprint, request, jsonify
from database import db
from models.bookmark_model import Bookmark

bookmarks_bp = Blueprint('bookmarks', __name__)


@bookmarks_bp.route('/', methods=['GET'])
def get_all_bookmarks():
    skip  = request.args.get('skip', 0, type=int)
    limit = request.args.get('limit', 100, type=int)
    bms   = Bookmark.query.order_by(Bookmark.created_at.desc()).offset(skip).limit(limit).all()
    return jsonify([b.to_dict() for b in bms]), 200


@bookmarks_bp.route('/<int:bookmark_id>', methods=['GET'])
def get_bookmark(bookmark_id):
    bm = Bookmark.query.get_or_404(bookmark_id, description='Bookmark not found')
    return jsonify(bm.to_dict()), 200


@bookmarks_bp.route('/', methods=['POST'])
def create_bookmark():
    data = request.get_json()
    if not data or not data.get('title') or not data.get('url'):
        return jsonify({'error': 'title and url are required'}), 400

    bm = Bookmark(
        title    = data['title'],
        url      = data['url'],
        notes    = data.get('notes'),
        topic_id = data.get('topic_id'),
    )
    db.session.add(bm)
    db.session.commit()
    return jsonify(bm.to_dict()), 201


@bookmarks_bp.route('/<int:bookmark_id>', methods=['PUT'])
def update_bookmark(bookmark_id):
    bm   = Bookmark.query.get_or_404(bookmark_id, description='Bookmark not found')
    data = request.get_json() or {}

    for field in ('title', 'url', 'notes'):
        if field in data:
            setattr(bm, field, data[field])

    db.session.commit()
    return jsonify(bm.to_dict()), 200


@bookmarks_bp.route('/<int:bookmark_id>', methods=['DELETE'])
def delete_bookmark(bookmark_id):
    bm = Bookmark.query.get_or_404(bookmark_id, description='Bookmark not found')
    db.session.delete(bm)
    db.session.commit()
    return jsonify({'message': 'Bookmark deleted successfully'}), 200
