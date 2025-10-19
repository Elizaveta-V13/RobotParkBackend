from flask import Blueprint, request, jsonify
from models import db, Mission, Robot, MissionType, MissionStatusEnum
from datetime import datetime

# Blueprint зарегистрирован по адресу '/reports'
reports_bp = Blueprint('reports', __name__)


@reports_bp.route('/monthly', methods=['GET'])
def get_monthly_report():
    """
    Получение отчета за месяц
    Обязательные параметры запроса:
    - year
    - month
    """
    year = request.args.get('year')
    month = request.args.get('month')
    if not (year and month):
        return jsonify({'error': 'Year and month are required'}), 400

    query = Mission.query.filter(
        db.and_(
            db.extract('year', Mission.start_time) == int(year),
            db.extract('month', Mission.start_time) == int(month)
        )
    )

    total_missions = query.count()
    completed = query.filter_by(status=MissionStatusEnum.completed).count()
    failed = query.filter_by(status=MissionStatusEnum.failed).count()
    in_progress = query.filter_by(status=MissionStatusEnum.in_progress).count()
    total_distance_m = query.with_entities(db.func.sum(Mission.distance_meters)).scalar()

    by_mission_type_table = query.join(MissionType, Mission.mission_type_id == MissionType.id).with_entities(
        MissionType.name.label('mission_type'),
        db.func.count(Mission.id).label('count'),
        db.func.sum(Mission.distance_meters).label('distance_m')
    ).group_by(MissionType.name).all()

    by_robot_table = query.join(Robot, Mission.robot_id == Robot.id).with_entities(
        Robot.id.label('robot_id'),
        Robot.name.label('name'),
        db.func.count(Mission.id).label('count'),
        db.func.sum(Mission.distance_meters).label('distance_m')
    ).group_by(Robot.id, Robot.name).all()

    by_mission_type = []
    for row in by_mission_type_table:
        by_mission_type.append({
            'mission_type': row.mission_type,
            'count': row.count,
            'distance_m': row.distance_m
        })

    by_robot = []
    for row in by_robot_table:
        by_robot.append({
            'robot_id': row.robot_id,
            'robot_name': row.name,
            'count': row.count,
            'distance_m': row.distance_m
        })

    return jsonify({
        'month': datetime(year=int(year), month=int(month), day=1).strftime('%Y-%m'),
        'total_missions': total_missions,
        'completed': completed,
        'failed': failed,
        'in_progress': in_progress,
        'total_distance_m': total_distance_m,
        'by_mission_type': by_mission_type,
        'by_robot': by_robot
    })
