import os
from flask import Flask, jsonify, redirect, render_template, request, url_for
from sqlalchemy import Column, Integer, MetaData, String, Table, Text, create_engine, insert, select, text
from sqlalchemy.exc import SQLAlchemyError


def clean_note(title, body):
    title, body = title.strip(), body.strip()
    if not title or not body or len(title) > 120 or len(body) > 5000:
        raise ValueError('Provide a title (1–120 characters) and body (1–5000 characters).')
    return title, body


def create_app(database_url=None):
    app = Flask(__name__)
    engine = create_engine(database_url or os.getenv('DATABASE_URL', 'sqlite:////tmp/campus-notes.db'), pool_pre_ping=True)
    metadata = MetaData()
    notes = Table('notes', metadata,
                  Column('id', Integer, primary_key=True),
                  Column('title', String(120), nullable=False),
                  Column('body', Text, nullable=False))
    with engine.begin() as conn:
        if engine.dialect.name == 'postgresql':
            conn.execute(text('SELECT pg_advisory_xact_lock(872510)'))
        metadata.create_all(conn)

    @app.get('/')
    def index():
        with engine.connect() as conn:
            rows = conn.execute(select(notes).order_by(notes.c.id.desc())).mappings().all()
        return render_template('index.html', notes=rows, version=os.getenv('APP_VERSION', 'dev'))

    @app.post('/notes')
    def add_note():
        data = request.get_json() if request.is_json else request.form
        if not isinstance(data, dict) and request.is_json:
            return jsonify(error='Expected an object'), 400
        title, body = data.get('title', ''), data.get('body', '')
        if not isinstance(title, str) or not isinstance(body, str):
            return jsonify(error='Expected strings'), 400
        try:
            title, body = clean_note(title, body)
        except ValueError as exc:
            return jsonify(error=str(exc)), 400
        with engine.begin() as conn:
            result = conn.execute(insert(notes).values(title=title, body=body))
            note_id = result.inserted_primary_key[0]
        if request.is_json:
            return jsonify(id=note_id, title=title, body=body), 201
        return redirect(url_for('index'), code=303)

    @app.get('/api/notes')
    def list_notes():
        with engine.connect() as conn:
            return jsonify([dict(row) for row in conn.execute(select(notes)).mappings()])

    @app.get('/health')
    def health():
        try:
            with engine.connect() as conn:
                conn.execute(text('SELECT 1'))
            return jsonify(status='healthy', database='connected', version=os.getenv('APP_VERSION', 'dev'))
        except SQLAlchemyError:
            return jsonify(status='unhealthy', database='unavailable'), 503

    return app
