from flask import Blueprint, request, jsonify
from models import db, Robot, TypeEnum, RobotStatusEnum
from sqlalchemy.exc import IntegrityError
from utils.validators import validate_robot_on_create, validate_robot_on_update

# Blueprint зарегистрирован по адресу '/robots'
robots_bp = Blueprint('robots', __name__)


@robots_bp.route('/', methods=['POST'])
def create_robot():
    """
    Создание нового робота
    Обязательные поля в теле запроса: name, model, type, serial_number
    """
    data = request.get_json()

    # Валидируем данные
    is_valid, errors = validate_robot_on_create(data)
    if not is_valid:
        return jsonify({'errors': errors}), 400

    # Создаем робота
    try:
        new_robot = Robot(
            name=data['name'],
            model=data['model'],
            type=data['type'],
            serial_number=data['serial_number']
        )
        db.session.add(new_robot)
        db.session.commit()

        return jsonify(new_robot.to_dict()), 201

    except IntegrityError:
        db.session.rollback()
        return jsonify({'error': 'Database error'}), 500


@robots_bp.route('/', methods=['GET'])
def get_robots():
    """
    Получение списка роботов с фильтрацией
    Параметры запроса:
    - type: фильтр по типу
    - status: фильтр по статусу
    """
    # Начинаем построение запроса
    query = Robot.query

    # Фильтрация по типу
    type_filter = request.args.get('type')
    if type_filter:
        query = query.filter_by(type=type_filter)

    # Фильтрация по статусу
    status_filter = request.args.get('status')
    if status_filter:
        query = query.filter_by(status=status_filter)

    robots = query.all()

    return jsonify([robot.to_dict() for robot in robots])


@robots_bp.route('/<int:robot_id>', methods=['GET'])
def get_robot(robot_id):
    """
    Получение робота по ID
    """
    robot = Robot.query.get_or_404(robot_id)
    return jsonify(robot.to_dict())


@robots_bp.route('/<int:robot_id>', methods=['PATCH'])
def update_robot(robot_id):
    """
    Частичное обновление робота
    """
    robot = Robot.query.get_or_404(robot_id)

    data = request.get_json()

    # Валидируем данные
    is_valid, errors = validate_robot_on_update(data)
    if not is_valid:
        return jsonify({'errors': errors}), 400

    # Обновляем робота
    try:
        if data.get('name'):
            robot.name = data['name']
        if data.get('model'):
            robot.model = data['model']
        if data.get('type'):
            robot.type = data['type']
        if data.get('serial_number'):
            robot.serial_number = data['serial_number']
        if data.get('status'):
            robot.status = data['status']
        if data.get('battery_level'):
            robot.battery_level = data['battery_level']
        db.session.commit()

        return jsonify(robot.to_dict())

    except IntegrityError:
        db.session.rollback()
        return jsonify({'error': 'Database error'}), 500


@robots_bp.route('/<int:robot_id>', methods=['DELETE'])
def delete_robot(robot_id):
    """
    Удаление робота
    """
    robot = Robot.query.get_or_404(robot_id)

    if robot.missions:
        return jsonify({'error': 'Robot has missions'}), 409

    try:
        db.session.delete(robot)
        db.session.commit()
        return jsonify({'message': 'Robot deleted successfully'})

    except IntegrityError:
        db.session.rollback()
        return jsonify({'error': 'Database error'}), 500
