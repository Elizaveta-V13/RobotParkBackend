import enum
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class TypeEnum(enum.Enum):
    ground = 1
    aerial = 2
    marine = 3


class RobotStatusEnum(enum.Enum):
    idle = 1
    busy = 2
    maintenance = 3
    offline = 4


class MissionStatusEnum(enum.Enum):
    planned = 1
    in_progress = 2
    completed = 3
    failed = 4
    aborted = 5


class Robot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    model = db.Column(db.String(80), nullable=False)
    type = db.Column(db.Enum(TypeEnum), nullable=False)
    serial_number = db.Column(db.String(80), unique=True, nullable=False)
    status = db.Column(db.Enum(RobotStatusEnum), default=RobotStatusEnum.idle, nullable=False)
    battery_level = db.Column(db.Integer, default=100, nullable=False)

    missions = db.relationship('Mission', backref='robot', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'model': self.model,
            'type': self.type.name,
            'serial_number': self.serial_number,
            'status': self.status.name,
            'battery_level': self.battery_level
        }


class MissionType(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)

    missions = db.relationship('Mission', backref='mission_type', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name
        }


class Mission(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    robot_id = db.Column(db.Integer, db.ForeignKey('robot.id'), nullable=False)
    mission_type_id = db.Column(db.Integer, db.ForeignKey('mission_type.id'), nullable=False)
    title = db.Column(db.String(80), nullable=False)
    status = db.Column(db.Enum(MissionStatusEnum), default=MissionStatusEnum.planned, nullable=False)
    start_time = db.Column(db.DateTime)
    end_time = db.Column(db.DateTime)
    distance_meters = db.Column(db.Numeric)
    payload_kg = db.Column(db.Numeric)
    note = db.Column(db.String(200))

    def to_dict(self):
        return {
            'id': self.id,
            'robot_id': self.robot_id,
            'mission_type_id': self.mission_type_id,
            'title': self.title,
            'status': self.status.name,
            'start_time': self.start_time.isoformat() + 'Z' if self.start_time else None,
            'end_time': self.end_time.isoformat() + 'Z' if self.end_time else None,
            'distance_meters': self.distance_meters,
            'payload_kg': self.payload_kg,
            'note': self.note
        }
