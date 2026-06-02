from flask import Flask
from flask_cors import CORS
from database import db, init_db
from routers.topics import topics_bp
from routers.sessions import sessions_bp
from routers.bookmarks import bookmarks_bp
from routers.search import search_bp
import os

def create_app():
    app = Flask(
        __name__,
        template_folder=os.path.join(os.path.dirname(__file__), '..', 'frontend', 'templates'),
        static_folder=os.path.join(os.path.dirname(__file__), '..', 'frontend', 'static'),
        static_url_path='/static'
    )

    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///rabbit_hole.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = 'rabbit-hole-secret-key'

    CORS(app)
    db.init_app(app)

    # Register blueprints
    app.register_blueprint(topics_bp,    url_prefix='/api/topics')
    app.register_blueprint(sessions_bp,  url_prefix='/api/sessions')
    app.register_blueprint(bookmarks_bp, url_prefix='/api/bookmarks')
    app.register_blueprint(search_bp,    url_prefix='/api/search')

    # Home route — serve frontend
    from flask import render_template
    @app.route('/')
    def index():
        return render_template('index.html')

    # Health check
    @app.route('/health')
    def health():
        return {'status': 'ok', 'message': 'Rabbit Hole Explorer API is running'}

    # Initialize DB tables
    with app.app_context():
        init_db()

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=8000)
