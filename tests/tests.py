import pytest
from app import create_app
from models import db


# Фикстуры
@pytest.fixture
def app():
    """Создание тестового приложения Flask с SQLite in-memory"""
    class ConfigInMem:
        SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
        SQLALCHEMY_TRACK_MODIFICATIONS = False
        TESTING = True

    app = create_app(ConfigInMem)
    yield app

    with app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """Возвращает тестовый клиент Flask"""
    return app.test_client()


# Юнит-тесты
def test_create_mission_type(client):
    """Успешное создание типа миссии"""
    resp = client.post('/mission_types/', json={'name': 'Exploration'})
    assert resp.status_code == 201
    data = resp.get_json()
    assert data['name'] == 'Exploration'


def test_create_mission_validation_error(client):
    """Ошибка при создании миссии без обязательных полей"""
    resp = client.post('/missions/', json={})
    assert resp.status_code == 400
    assert 'errors' in resp.get_json()


def test_reports_missing_params(client):
    """Ошибка при вызове отчета без year/month"""
    resp = client.get('/reports/monthly')
    assert resp.status_code == 400
    assert 'error' in resp.get_json()


# Интеграционные тесты
def test_full_mission_flow(client):
    """Полный сценарий: создание типа миссии, создание робота, создание миссии, запрос списка"""
    # Создаем тип миссии
    resp_type = client.post('/mission_types/', json={'name': 'Inspection'})
    assert resp_type.status_code == 201
    mission_type_id = resp_type.get_json()['id']

    # Создаем робота
    resp_robot = client.post('/robots/', json={
        'name': 'R2D2',
        'model': 'Astromech',
        'type': 'ground',
        'serial_number': 'SN-001'
    })
    assert resp_robot.status_code == 201
    robot_id = resp_robot.get_json()['id']

    # Создаем миссию
    mission_data = {
        'robot_id': robot_id,
        'mission_type_id': mission_type_id,
        'title': 'Inspect corridor A',
        'start_time': '2025-10-16T09:00:00Z'
    }
    resp_mission = client.post('/missions/', json=mission_data)
    assert resp_mission.status_code == 201
    mission_id = resp_mission.get_json()['id']

    # Проверяем, что миссия есть в списке
    resp_list = client.get('/missions/')
    assert resp_list.status_code == 200
    missions = resp_list.get_json()
    assert any(m['id'] == mission_id for m in missions)

    # Обновляем статус миссии
    resp_patch = client.patch(f'/missions/{mission_id}', json={
        'status': 'completed',
        'end_time': '2025-10-16T16:00:00Z',
        'distance_meters': 500
    })
    assert resp_patch.status_code == 200
    assert resp_patch.get_json()['status'] == 'completed'
