import pytest
from mongoengine import disconnect
from mongomock import MongoClient

from application import create_app


class TestConfig:
    TESTING = True
    MONGODB_SETTINGS = {
        'db': 'lab_test',
        'mongo_client_class': MongoClient,
        'uuidRepresentation': 'standard',
    }


@pytest.fixture
def client():
    app = create_app(TestConfig)
    try:
        with app.test_client() as client:
            yield client
    finally:
        disconnect(alias='default')


@pytest.fixture
def user():
    return {
        'first_name': 'Test',
        'last_name': 'Example',
        'cpf': '123.456.789-09',
        'email': 'test@example.org',
        'birth_date': '2000-01-01',
    }


def test_home(client):
    assert client.get('/').get_json() == 'Olá mundo'


def test_empty_list(client):
    response = client.get('/users')
    assert response.status_code == 200
    assert response.get_json() == []


def test_create_and_read_user(client, user):
    created = client.post('/user', json=user)
    assert created.status_code == 200
    assert 'successfully' in created.get_json()['message']
    response = client.get('/user/' + user['cpf'])
    assert response.status_code == 200
    record, = response.get_json()
    for field in ('first_name', 'last_name', 'cpf', 'email'):
        assert record[field] == user[field]
    assert record['birth_date']['$date'] == '2000-01-01T00:00:00Z'
    assert client.get('/users').get_json() == [record]


def test_missing_user(client, user):
    response = client.get('/user/' + user['cpf'])
    assert response.status_code == 400
    assert 'does not exist' in response.get_json()['message']


def test_duplicate_user(client, user):
    assert client.post('/user', json=user).status_code == 200
    duplicate = client.post('/user', json=user)
    assert duplicate.status_code == 400
    assert 'already exists' in duplicate.get_json()['message']
    assert len(client.get('/users').get_json()) == 1


@pytest.mark.parametrize('cpf', [
    '123.456.789-00', '000.000.000-00', '123.456.789-09extra',
])
def test_invalid_cpf(client, user, cpf):
    user['cpf'] = cpf
    assert client.post('/user', json=user).status_code == 400
    assert client.get('/users').get_json() == []


def test_invalid_email(client, user):
    user['email'] = 'not-an-email'
    assert client.post('/user', json=user).status_code == 400


def test_disallowed_methods(client, user):
    assert client.get('/user').status_code == 405
    assert client.post('/user/' + user['cpf'], json=user).status_code == 405
