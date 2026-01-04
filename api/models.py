from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), nullable=False) # 考生姓名 或 考官用户名
    role = db.Column(db.String(20), nullable=False) # 'student' or 'admin'
    # 考生特有字段
    student_id = db.Column(db.String(50))
    age = db.Column(db.Integer)
    # 考官特有字段
    password = db.Column(db.String(120)) # 简单存储，实际应哈希

class ExamConfig(db.Model):
    __tablename__ = 'exam_configs'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    config_data = db.Column(db.Text, nullable=False) # JSON string containing detailed configuration
    version = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Exam(db.Model):
    __tablename__ = 'exams'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    type = db.Column(db.String(20), nullable=False) # 'simple' or 'custom'
    description = db.Column(db.Text)
    is_initial = db.Column(db.Boolean, default=False)
    source_file = db.Column(db.String(200))
    status = db.Column(db.String(20), default='published') # 'draft', 'published', 'archived'
    
    # 关联配置 (对于自定义考卷)
    config_id = db.Column(db.Integer, db.ForeignKey('exam_configs.id'), nullable=True)
    
    questions = db.relationship('Question', backref='exam', lazy=True, cascade="all, delete-orphan")

class Question(db.Model):
    __tablename__ = 'questions'
    id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey('exams.id'), nullable=False)
    content = db.Column(db.Text, nullable=False) # 题干
    q_type = db.Column(db.String(20), nullable=False) # 'single', 'multiple', 'text', 'judge', 'matrix'
    options = db.Column(db.Text) # JSON string for options
    answer = db.Column(db.Text) # JSON string or text for correct answer
    score = db.Column(db.Float, default=0.0)
    order = db.Column(db.Integer, default=0)
    
    # 额外属性，用于自定义考卷的特殊参数
    meta_data = db.Column(db.Text) # JSON string

class ExamRecord(db.Model):
    __tablename__ = 'exam_records'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    exam_id = db.Column(db.Integer, db.ForeignKey('exams.id'), nullable=False)
    start_time = db.Column(db.DateTime, default=datetime.utcnow)
    submit_time = db.Column(db.DateTime)
    score = db.Column(db.Float)
    
    # 完整快照
    snapshot_data = db.Column(db.Text) # JSON string containing all Q&A and user info
    
    # 考官允许复考
    allow_retry = db.Column(db.Boolean, default=False)
    is_valid = db.Column(db.Boolean, default=True) # 是否有效（未作废）

