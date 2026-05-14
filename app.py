from flask import Flask, request, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__, static_folder='public', static_url_path='')

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///forum.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)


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


class Feedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), nullable=False)
    message = db.Column(db.Text, nullable=False)



@app.route('/api/feedback', methods=['POST'])
def save_feedback():
    data = request.json
    if not data or 'email' not in data or 'message' not in data:
        return jsonify({'error': 'Не все поля заполнены'}), 400

    new_feedback = Feedback(email=data['email'], message=data['message'])
    db.session.add(new_feedback)
    db.session.commit()
    return jsonify({'status': 'success', 'message': 'Сообщение отправлено!'})


with app.app_context():
    db.create_all()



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
        # ОБЯЗАТЕЛЬНО добавь 'id': c.id сюда:
        'comments': [{'id': c.id, 'author': c.author, 'text': c.text} for c in comments]
    })

@app.route('/api/comments', methods=['POST'])
def add_comment():
    data = request.json
    new_comment = Comment(topic_id=data['topic_id'], author=data['author'], text=data['text'])
    db.session.add(new_comment)
    db.session.commit()
    return jsonify({'status': 'ok'})


@app.route('/api/topics/<int:topic_id>', methods=['DELETE'])
def delete_topic(topic_id):
    topic = Topic.query.get_or_404(topic_id)
    Comment.query.filter_by(topic_id=topic_id).delete()

    db.session.delete(topic)
    db.session.commit()
    return jsonify({'status': 'deleted'})


@app.route('/api/comments/<int:comment_id>', methods=['DELETE'])
def delete_comment(comment_id):
    comment = Comment.query.get_or_404(comment_id)
    db.session.delete(comment)
    db.session.commit()
    return jsonify({'status': 'deleted'})
@app.route('/admin_messages')
def view_messages():
    messages = Feedback.query.all()

    html = "<h1>Сообщения из формы обратной связи</h1>"
    for msg in messages:
        html += f"<div style='border: 1px solid #ccc; margin-bottom: 10px; padding: 10px;'>"
        html += f"<b>От:</b> {msg.email}"
        html += f"<b>Текст:</b> {msg.message}"
        html += f"</div>"

    if not messages:
        html += "<p>Сообщений пока нет.</p>"

    return html
if __name__ == '__main__':
    app.run(debug=True, port=3000)