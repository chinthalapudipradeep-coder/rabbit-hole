#pradeep
from flask import Blueprint, request, jsonify
import urllib.request
import urllib.parse
import json
import random

search_bp = Blueprint('search', __name__)

# ── Curated random rabbit-hole topics ─────────────────────────
RANDOM_TOPICS = [
    {
        "title": "The Voynich Manuscript",
        "description": "An illustrated codex hand-written in an unknown writing system — possibly the world's most mysterious book, carbon-dated to the early 15th century.",
        "category": "History & Mystery",
        "tags": ["manuscript", "cryptography", "medieval", "unsolved"],
        "rabbit_holes": ["Medieval manuscripts", "Cryptography history", "Carbon dating artifacts", "Roger Bacon"]
    },
    {
        "title": "Tardigrades",
        "description": "Microscopic animals that can survive in outer space, extreme radiation, complete desiccation, and near absolute zero temperatures.",
        "category": "Biology",
        "tags": ["extremophile", "microscopic", "space", "survival"],
        "rabbit_holes": ["Extremophile organisms", "Panspermia theory", "Cryptobiosis", "Astrobiology"]
    },
    {
        "title": "The Fermi Paradox",
        "description": "If the universe is so vast and old, why haven't we detected extraterrestrial life? Enrico Fermi's famous question still haunts scientists today.",
        "category": "Science & Philosophy",
        "tags": ["space", "alien", "probability", "universe"],
        "rabbit_holes": ["Drake equation", "Great Filter theory", "SETI project", "Dark Forest theory"]
    },
    {
        "title": "Bioluminescence",
        "description": "The natural production and emission of light by living organisms — from deep sea creatures to glowing forests and fireflies.",
        "category": "Biology",
        "tags": ["light", "ocean", "chemistry", "nature"],
        "rabbit_holes": ["Deep sea creatures", "Firefly biology", "Luciferin chemistry", "Marine ecosystems"]
    },
    {
        "title": "The Baghdad Battery",
        "description": "A 2,000-year-old clay jar that some researchers believe was used to generate electricity long before its 'official' discovery in the 18th century.",
        "category": "History & Mystery",
        "tags": ["ancient", "electricity", "archaeology", "controversy"],
        "rabbit_holes": ["Ancient technology", "Parthian Empire", "Electroplating history", "Out-of-place artifacts"]
    },
    {
        "title": "Quantum Entanglement",
        "description": "Two particles can be linked so that measuring one instantly affects the other, regardless of distance — Einstein called it 'spooky action at a distance'.",
        "category": "Physics",
        "tags": ["quantum", "physics", "Einstein", "teleportation"],
        "rabbit_holes": ["Bell's theorem", "Quantum computing", "EPR paradox", "Superposition"]
    },
    {
        "title": "The Antikythera Mechanism",
        "description": "An ancient Greek analog computer from 100 BC that predicted astronomical positions and eclipses with remarkable precision.",
        "category": "History & Technology",
        "tags": ["ancient", "astronomy", "greece", "computer"],
        "rabbit_holes": ["Ancient Greek science", "Astronomical clocks", "Archimedes", "History of computing"]
    },
    {
        "title": "Mycelial Networks",
        "description": "Fungi create vast underground networks that allow trees to communicate and share nutrients — sometimes called the 'Wood Wide Web'.",
        "category": "Biology & Ecology",
        "tags": ["fungi", "forest", "network", "communication"],
        "rabbit_holes": ["Forest ecology", "Symbiosis", "Paul Stamets", "Carbon cycling in forests"]
    },
    {
        "title": "The Overview Effect",
        "description": "Astronauts who see Earth from space often experience a profound cognitive shift — a feeling of awe and unity that permanently changes their worldview.",
        "category": "Psychology & Space",
        "tags": ["space", "psychology", "perspective", "consciousness"],
        "rabbit_holes": ["Astronaut psychology", "Pale Blue Dot", "Space philosophy", "Carl Sagan"]
    },
    {
        "title": "Singing Sand Dunes",
        "description": "Some sand dunes around the world produce mysterious humming, roaring or singing sounds — scientists are still debating exactly why this happens.",
        "category": "Earth Science",
        "tags": ["desert", "sound", "geology", "mystery"],
        "rabbit_holes": ["Acoustic resonance", "Sahara Desert", "Sand physics", "Marco Polo's accounts"]
    },
    {
        "title": "The Mpemba Effect",
        "description": "Hot water sometimes freezes faster than cold water — a phenomenon first formally noted by a Tanzanian student named Erasto Mpemba in 1963.",
        "category": "Physics",
        "tags": ["water", "temperature", "physics", "counterintuitive"],
        "rabbit_holes": ["Aristotle's water observations", "Evaporation physics", "Supercooling", "Thermodynamics"]
    },
    {
        "title": "Cymatics",
        "description": "The study of visible sound and vibration — sand, water, and other materials form stunning geometric patterns when exposed to different sound frequencies.",
        "category": "Science & Art",
        "tags": ["sound", "vibration", "pattern", "visualization"],
        "rabbit_holes": ["Ernst Chladni figures", "Sound physics", "Sacred geometry", "Music and mathematics"]
    },
]


def wiki_get(url):
    """Simple HTTP GET using stdlib urllib (no extra dependencies)."""
    req = urllib.request.Request(url, headers={'User-Agent': 'RabbitHoleExplorer/1.0'})
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode())


@search_bp.route('/random', methods=['GET'])
def get_random_topic():
    """Return a random curated rabbit-hole topic."""
    topic = random.choice(RANDOM_TOPICS)
    return jsonify(topic), 200


@search_bp.route('/wikipedia', methods=['GET'])
def search_wikipedia():
    """Search Wikipedia using its OpenSearch API."""
    q = request.args.get('q', '').strip()
    if len(q) < 2:
        return jsonify({'error': 'Query must be at least 2 characters'}), 400

    url = (
        'https://en.wikipedia.org/w/api.php?action=opensearch'
        f'&search={urllib.parse.quote(q)}&limit=8&namespace=0&format=json'
    )
    try:
        data    = wiki_get(url)
        titles  = data[1] if len(data) > 1 else []
        descs   = data[2] if len(data) > 2 else []
        urls    = data[3] if len(data) > 3 else []
        results = [
            {
                'title':       titles[i],
                'description': descs[i] if i < len(descs) else '',
                'url':         urls[i]  if i < len(urls)  else '',
            }
            for i in range(len(titles))
        ]
        return jsonify({'query': q, 'results': results}), 200
    except Exception as e:
        return jsonify({'error': f'Wikipedia search failed: {str(e)}'}), 503


@search_bp.route('/wikipedia/summary', methods=['GET'])
def get_wikipedia_summary():
    """Fetch a Wikipedia article summary via the REST API."""
    title = request.args.get('title', '').strip()
    if not title:
        return jsonify({'error': 'title parameter is required'}), 400

    url = f'https://en.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(title)}'
    try:
        data = wiki_get(url)
        return jsonify({
            'title':       data.get('title', ''),
            'description': data.get('description', ''),
            'extract':     data.get('extract', ''),
            'url':         data.get('content_urls', {}).get('desktop', {}).get('page', ''),
            'image_url':   data.get('thumbnail', {}).get('source', '') if data.get('thumbnail') else '',
        }), 200
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return jsonify({'error': 'Article not found'}), 404
        return jsonify({'error': f'Wikipedia error: {e.code}'}), 503
    except Exception as e:
        return jsonify({'error': f'Wikipedia summary failed: {str(e)}'}), 503


@search_bp.route('/suggestions', methods=['GET'])
def get_suggestions():
    """Return curated topic suggestions matching the query."""
    q     = request.args.get('q', '').strip().lower()
    words = q.split()
    found = []
    for topic in RANDOM_TOPICS:
        tl = topic['title'].lower()
        tg = ' '.join(topic['tags'])
        if any(w in tl or w in tg for w in words):
            found.append(topic)
    if not found:
        found = random.sample(RANDOM_TOPICS, min(3, len(RANDOM_TOPICS)))
    return jsonify({'query': q, 'suggestions': found}), 200


@search_bp.route('/categories', methods=['GET'])
def get_categories():
    cats = sorted({t['category'] for t in RANDOM_TOPICS})
    return jsonify({'categories': cats}), 200
