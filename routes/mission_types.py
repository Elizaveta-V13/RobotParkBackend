from flask import Blueprint, request, jsonify
from models import db, MissionType
from sqlalchemy.exc import IntegrityError
from utils.validators import validate_mission_type_on_create

# Blueprint зарегистрирован по адресу '/mission_types'
mission_types_bp = Blueprint('mission_types', __name__)


@mission_types_bp.route('/', methods=['POST'])
def create_mission_type():
    """
    Создание нового типа миссии
    Обязательные поля в теле запроса: name
    """
    data = request.get_json()

    # Валидируем данные
    is_valid, errors = validate_mission_type_on_create(data)
    if not is_valid:
        return jsonify({'errors': errors}), 400

    # Создаем тип миссии
    try:
        new_mission_type = MissionType(name=data['name'])
        db.session.add(new_mission_type)
        db.session.commit()

        return jsonify(new_mission_type.to_dict()), 201

    except IntegrityError:
        db.session.rollback()
        return jsonify({'error': 'Database error'}), 500


@mission_types_bp.route('/', methods=['GET'])
def get_mission_types():
    """
    Получение списка типов миссий
    """
    mission_types = MissionType.query.all()

    return jsonify([mission_type.to_dict() for mission_type in mission_types])


@mission_types_bp.route('/<int:mission_type_id>', methods=['DELETE'])
def delete_mission_type(mission_type_id):
    """
    Удаление типа миссии
    """
    mission_type = MissionType.query.get_or_404(mission_type_id)

    if mission_type.missions:
        return jsonify({'error': 'Mission type is used'}), 409

    try:
        db.session.delete(mission_type)
        db.session.commit()
        return jsonify({'message': 'Mission type deleted successfully'})

    except IntegrityError:
        db.session.rollback()
        return jsonify({'error': 'Database error'}), 500
