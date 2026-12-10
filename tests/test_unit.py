import pytest
from app import clean_note, create_app


def test_clean_note():
    assert clean_note('  DevOps  ', ' Docker ') == ('DevOps', 'Docker')


def test_empty_note():
    with pytest.raises(ValueError):
        clean_note('', 'Docker')


def test_long_title():
    with pytest.raises(ValueError):
        clean_note('a' * 121, 'Docker')


def test_api_with_local_database(tmp_path):
    app = create_app(f'sqlite:///{tmp_path / "notes.db"}')
    client = app.test_client()
    assert client.get('/health').status_code == 200
    assert client.post('/notes', json={'title': '', 'body': 'Docker'}).status_code == 400
    response = client.post('/notes', json={'title': 'DevOps', 'body': 'Docker'})
    assert response.status_code == 201
    assert client.get('/api/notes').json[0]['title'] == 'DevOps'
