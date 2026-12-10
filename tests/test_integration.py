import os
import uuid
import http.client
import json


def test_live_app_and_database():
    conn = http.client.HTTPConnection(os.getenv('TEST_HOST', '127.0.0.1'), 8000, timeout=10)
    try:
        conn.request('GET', '/health')
        res = conn.getresponse()
        assert res.status == 200
        assert json.loads(res.read())['database'] == 'connected'
        title = f'integration-{uuid.uuid4()}'
        conn.request('POST', '/notes', json.dumps({'title': title, 'body': 'PostgreSQL integration'}), {'Content-Type': 'application/json'})
        res = conn.getresponse()
        assert res.status == 201
        note_id = json.loads(res.read())['id']
        conn.request('GET', '/api/notes')
        res = conn.getresponse()
        assert res.status == 200
        assert any(n['id'] == note_id and n['title'] == title for n in json.loads(res.read()))
    finally:
        conn.close()
