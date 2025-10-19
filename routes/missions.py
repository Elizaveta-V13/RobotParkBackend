from flask import Blueprint, request, jsonify
from models import db, Mission
from sqlalchemy.exc import IntegrityError
from utils.validators import validate_mission_on_create, validate_mission_on_update
from datetime import datetime, timezone

# Blueprint зарегистрирован по адресу '/missions'
missions_bp = Blueprint('missions', __name__)


@missions_bp.route('/', methods=['POST'])
def create_mission():
    """
    Создание новой миссии
    Обязательные поля в теле запроса: robot_id, mission_type_id, title
    """
    data = request.get_json()

    # Валидируем данные
    is_valid, errors = validate_mission_on_create(data)
    if not is_valid:
        return jsonify({'errors': errors}), 400

    # Создаем миссию
    try:
        new_mission = Mission(
            robot_id=data['robot_id'],
            mission_type_id=data['mission_type_id'],
            title=data['title']
        )

        if data.get('start_time'):
            new_mission.start_time = datetime.fromisoformat(data['start_time']).astimezone(timezone.utc)
        if not (data.get('distance_meters') is None):
            new_mission.distance_meters = data['distance_meters']
        if not (data.get('payload_kg') is None):
            new_mission.payload_kg = data['payload_kg']
        if data.get('note'):
            new_mission.note = data['note']

        db.session.add(new_mission)
        db.session.commit()

        return jsonify(new_mission.to_dict()), 201

    except IntegrityError:
        db.session.rollback()
        return jsonify({'error': 'Database error'}), 500


@missions_bp.route('/', methods=['GET'])
def get_missions():
    """
    Получение списка миссий с фильтрацией
    Параметры фильтрации:
    - date_from: фильтр по start_time
    - date_to: фильтр по end_time
    - robot_id
    - mission_type_id
    - status
    """
    # Начинаем построение запроса
    query = Mission.query

    # Фильтрация по start_time
    start_time_filter = request.args.get('date_from')
    if start_time_filter:
        query = query.filter_by(start_time=datetime.fromisoformat(start_time_filter))

    # Фильтрация по end_time
    end_time_filter = request.args.get('date_to')
    if end_time_filter:
        query = query.filter_by(end_time=datetime.fromisoformat(end_time_filter))

    # Фильтрация по robot_id
    robot_id_filter = request.args.get('robot_id')
    if robot_id_filter:
        query = query.filter_by(robot_id=robot_id_filter)

    # Фильтрация по mission_type_id
    mission_type_id_filter = request.args.get('mission_type_id')
    if mission_type_id_filter:
        query = query.filter_by(mission_type_id=mission_type_id_filter)

    # Фильтрация по статусу
    status_filter = request.args.get('status')
    if status_filter:
        query = query.filter_by(status=status_filter)

    missions = query.all()

    return jsonify([mission.to_dict() for mission in missions])


@missions_bp.route('/<int:mission_id>', methods=['GET'])
def get_mission(mission_id):
    """
    Получение миссии по ID
    """
    mission = Mission.query.get_or_404(mission_id)
    return jsonify(mission.to_dict())


@missions_bp.route('/<int:mission_id>', methods=['PATCH'])
def update_mission(mission_id):
    """
    Частичное обновление миссии
    """
    mission = Mission.query.get_or_404(mission_id)

    data = request.get_json()

    # Валидируем данные
    is_valid, errors = validate_mission_on_update(data)
    if not is_valid:
        return jsonify({'errors': errors}), 400

    # Обновляем миссию
    try:
        if data.get('robot_id'):
            mission.robot_id = data['robot_id']
        if data.get('mission_type_id'):
            mission.mission_type_id = data['mission_type_id']
        if data.get('title'):
            mission.title = data['title']
        if data.get('status'):
            mission.status = data['status']
            if data['status'] == 'in_progress':
                mission.start_time = datetime.now(timezone.utc)
        if data.get('end_time'):
            end_time = datetime.fromisoformat(data.get('end_time')).astimezone(timezone.utc)
            if (mission.start_time and (mission.start_time.replace(tzinfo=timezone.utc) <= end_time)) or \
                    (not mission.start_time):
                mission.end_time = end_time
            else:
                return jsonify({'error': 'End time must not exceed start time'}), 400
        if not (data.get('distance_meters') is None):
            mission.distance_meters = data['distance_meters']
        if not (data.get('payload_kg') is None):
            mission.payload_kg = data['payload_kg']
        if data.get('note'):
            mission.note = data['note']
        db.session.commit()

        return jsonify(mission.to_dict())

    except IntegrityError:
        db.session.rollback()
        return jsonify({'error': 'Database error'}), 500


@missions_bp.route('/<int:mission_id>', methods=['DELETE'])
def delete_mission(mission_id):
    """
    Удаление миссии
    """
    mission = Mission.query.get_or_404(mission_id)

    try:
        db.session.delete(mission)
        db.session.commit()
        return jsonify({'message': 'Mission deleted successfully'})

    except IntegrityError:
        db.session.rollback()
        return jsonify({'error': 'Database error'}), 500
