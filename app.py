from flask import Flask, request, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__, static_folder='public', static_url_path='')

# Настройка базы данных SQLite
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///forum.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Модели данных
class Topic(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(100), nullable=False)
    content = db.Column(db.Text, nullable=False)

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    topic_id = db.Column(db.Integer, nullable=False)
    author = db.Column(db.String(100), nullable=False)
    text = db.Column(db.Text, nullable=False)

# Создание таблиц при запуске
with app.app_context():
    db.create_all()

# --- МАРШРУТЫ (API) ---

@app.route('/')
def serve_index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/api/topics', methods=['GET'])
def get_topics():
    topics = Topic.query.all()
    return jsonify([{'id': t.id, 'title': t.title, 'author': t.author} for t in topics])

@app.route('/api/topics', methods=['POST'])
def create_topic():
    data = request.json
    new_topic = Topic(title=data['title'], author=data['author'], content=data['content'])
    db.session.add(new_topic)
    db.session.commit()
    return jsonify({'id': new_topic.id})

@app.route('/api/topics/<int:topic_id>', methods=['GET'])
def get_topic(topic_id):
    topic = Topic.query.get_or_404(topic_id)
    comments = Comment.query.filter_by(topic_id=topic_id).all()
    return jsonify({
        'topic': {'title': topic.title, 'author': topic.author, 'content': topic.content},
        'comments': [{'author': c.author, 'text': c.text} for c in comments]
    })

@app.route('/api/comments', methods=['POST'])
def add_comment():
    data = request.json
    new_comment = Comment(topic_id=data['topic_id'], author=data['author'], text=data['text'])
    db.session.add(new_comment)
    db.session.commit()
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    app.run(debug=True, port=3000)