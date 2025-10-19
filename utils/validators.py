from models import TypeEnum, RobotStatusEnum, MissionStatusEnum


def validate_robot_on_create(data):
    """
    Валидация данных для создания робота
    Обязательные поля: name, model, type, serial_number
    Возвращает кортеж: (is_valid, errors)
    """
    errors = {}

    if not data:
        errors['general'] = 'No data provided'
        return False, errors

    if not data.get('name'):
        errors['name'] = 'Name is required'
    elif len(data.get('name')) > 80:
        errors['name'] = 'Name must be less than 80 characters'

    if not data.get('model'):
        errors['model'] = 'Model is required'
    elif len(data.get('model')) > 80:
        errors['model'] = 'Model must be less than 80 characters'

    if not data.get('type'):
        errors['type'] = 'Type is required'
    elif not (data.get('type') in TypeEnum.__members__):
        errors['type'] = f'Type must be one of: {[attr.name for attr in TypeEnum]}'

    if not data.get('serial_number'):
        errors['serial_number'] = 'Serial number is required'
    elif len(data.get('serial_number')) > 80:
        errors['serial_number'] = 'Serial number must be less than 80 characters'

    return len(errors) == 0, errors


def validate_robot_on_update(data):
    """
    Валидация данных для частичного обновления робота
    Возвращает кортеж: (is_valid, errors)
    """
    errors = {}

    if not data:
        errors['general'] = 'No data provided'
        return False, errors

    if data.get('name') and (len(data.get('name')) > 80):
        errors['name'] = 'Name must be less than 80 characters'

    if data.get('model') and (len(data.get('model')) > 80):
        errors['model'] = 'Model must be less than 80 characters'

    if data.get('type') and not (data.get('type') in TypeEnum.__members__):
        errors['type'] = f'Type must be one of: {[attr.name for attr in TypeEnum]}'

    if data.get('serial_number') and (len(data.get('serial_number')) > 80):
        errors['serial_number'] = 'Serial number must be less than 80 characters'

    if data.get('status') and not (data.get('status') in RobotStatusEnum.__members__):
        errors['status'] = f'Status must be one of: {[attr.name for attr in RobotStatusEnum]}'

    if data.get('battery_level') and not (0 <= data.get('battery_level') <= 100):
        errors['battery_level'] = 'Battery level must be between 0 and 100'

    return len(errors) == 0, errors


def validate_mission_type_on_create(data):
    """
    Валидация данных для создания типа миссии
    Обязательные поля: name
    Возвращает кортеж: (is_valid, errors)
    """
    errors = {}

    if not data:
        errors['general'] = 'No data provided'
        return False, errors

    if not data.get('name'):
        errors['name'] = 'Name is required'
    elif len(data.get('name')) > 80:
        errors['name'] = 'Name must be less than 80 characters'

    return len(errors) == 0, errors


def validate_mission_on_create(data):
    """
    Валидация данных для создания миссии
    Обязательные поля: robot_id, mission_type_id, title
    Возвращает кортеж: (is_valid, errors)
    """
    errors = {}

    if not data:
        errors['general'] = 'No data provided'
        return False, errors

    if not data.get('robot_id'):
        errors['robot_id'] = 'Robot ID is required'

    if not data.get('mission_type_id'):
        errors['mission_type_id'] = 'Mission type ID is required'

    if not data.get('title'):
        errors['title'] = 'Title is required'
    elif len(data.get('title')) > 80:
        errors['title'] = 'Title must be less than 80 characters'

    if data.get('distance_meters') and (data.get('distance_meters') < 0):
        errors['distance_meters'] = 'Distance must be non-negative'

    if data.get('payload_kg') and (data.get('payload_kg') < 0):
        errors['payload_kg'] = 'Payload must be non-negative'

    if data.get('note') and (len(data.get('note')) > 200):
        errors['note'] = 'Note must be less than 200 characters'

    return len(errors) == 0, errors


def validate_mission_on_update(data):
    """
    Валидация данных для частичного обновления миссии
    Возвращает кортеж: (is_valid, errors)
    """
    errors = {}

    if not data:
        errors['general'] = 'No data provided'
        return False, errors

    if data.get('title') and (len(data.get('title')) > 80):
        errors['title'] = 'Title must be less than 80 characters'

    if data.get('status') and not (data.get('status') in MissionStatusEnum.__members__):
        errors['status'] = f'Status must be one of: {[attr.name for attr in MissionStatusEnum]}'

    if data.get('distance_meters') and (data.get('distance_meters') < 0):
        errors['distance_meters'] = 'Distance must be non-negative'

    if data.get('payload_kg') and (data.get('payload_kg') < 0):
        errors['payload_kg'] = 'Payload must be non-negative'

    if data.get('note') and (len(data.get('note')) > 200):
        errors['note'] = 'Note must be less than 200 characters'

    return len(errors) == 0, errors
