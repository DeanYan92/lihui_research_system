from flask import Blueprint, request, jsonify, current_app
from .models import db, User, Exam, Question, ExamRecord, ExamConfig
from datetime import datetime
import json

bp = Blueprint('api', __name__, url_prefix='/api')

@bp.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'})

# ---------------- 用户相关 ----------------

@bp.route('/login/student', methods=['POST'])
def login_student():
    data = request.json
    name = data.get('name')
    student_id = data.get('student_id')
    age = data.get('age')
    
    if not all([name, student_id, age]):
        return jsonify({'error': 'Missing required fields'}), 400
        
    user = User.query.filter_by(student_id=student_id, role='student').first()
    if not user:
        user = User(username=name, role='student', student_id=student_id, age=age)
        db.session.add(user)
        db.session.commit()
    else:
        # 更新信息
        user.username = name
        user.age = age
        db.session.commit()
        
    return jsonify({'id': user.id, 'name': user.username, 'role': 'student'})

@bp.route('/login/admin', methods=['POST'])
def login_admin():
    data = request.json
    password = data.get('password')
    # 简单验证，实际应读取配置文件
    # 这里假设默认 adminLH
    if password == 'adminLH':
        user = User.query.filter_by(role='admin').first()
        if not user:
            user = User(username='Admin', role='admin')
            db.session.add(user)
            db.session.commit()
        return jsonify({'id': user.id, 'name': user.username, 'role': 'admin'})
    return jsonify({'error': 'Invalid password'}), 401

# ---------------- 考卷相关 ----------------

@bp.route('/exams', methods=['GET'])
def get_exams():
    # 考官可以看到所有，考生只能看到发布的
    # 这里简化，都返回，前端根据角色过滤或展示状态
    exams = Exam.query.filter_by(status='published').all()
    result = []
    for exam in exams:
        result.append({
            'id': exam.id,
            'title': exam.title,
            'type': exam.type,
            'description': exam.description,
            'is_initial': exam.is_initial
        })
    return jsonify(result)

@bp.route('/exams/<int:exam_id>', methods=['GET'])
def get_exam_detail(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    questions = Question.query.filter_by(exam_id=exam.id).order_by(Question.order).all()
    
    q_list = []
    for q in questions:
        q_list.append({
            'id': q.id,
            'content': q.content,
            'q_type': q.q_type,
            'options': json.loads(q.options) if q.options else [],
            'meta_data': json.loads(q.meta_data) if q.meta_data else {},
            'score': q.score,
            'order': q.order  # 添加 order 字段
        })
        
    config = None
    if exam.config_id:
        conf = ExamConfig.query.get(exam.config_id)
        if conf:
            config = json.loads(conf.config_data)

    return jsonify({
        'id': exam.id,
        'title': exam.title,
        'type': exam.type,
        'questions': q_list,
        'config': config
    })

# ---------------- 考试记录相关 ----------------

@bp.route('/submit', methods=['POST'])
def submit_exam():
    data = request.json
    user_id = data.get('user_id')
    exam_id = data.get('exam_id')
    answers = data.get('answers') # 考生答案
    score = data.get('score', 0) # 前端或后端计算的分数
    snapshot = data.get('snapshot') # 完整快照
    
    record = ExamRecord(
        user_id=user_id,
        exam_id=exam_id,
        submit_time=datetime.utcnow(),
        score=score,
        snapshot_data=json.dumps(snapshot),
        is_valid=True
    )
    db.session.add(record)
    db.session.commit()
    return jsonify({'status': 'success', 'record_id': record.id})

@bp.route('/records/check', methods=['POST'])
def check_record():
    # 检查考生是否已参加过某考试
    data = request.json
    user_id = data.get('user_id')
    exam_id = data.get('exam_id')
    
    record = ExamRecord.query.filter_by(
        user_id=user_id, 
        exam_id=exam_id, 
        is_valid=True
    ).order_by(ExamRecord.submit_time.desc()).first()
    
    if record and not record.allow_retry:
        return jsonify({'has_taken': True, 'allow_retry': False})
    elif record and record.allow_retry:
        return jsonify({'has_taken': True, 'allow_retry': True})
    
    return jsonify({'has_taken': False})

# ---------------- 考官管理相关 ----------------

@bp.route('/admin/stats', methods=['GET'])
def get_admin_stats():
    # 简单的统计数据
    student_count = User.query.filter_by(role='student').count()
    exam_count = Exam.query.count()
    record_count = ExamRecord.query.count()
    return jsonify({
        'student_count': student_count,
        'exam_count': exam_count,
        'record_count': record_count
    })

@bp.route('/admin/records', methods=['GET'])
def get_all_records():
    # 获取所有答卷记录
    records = ExamRecord.query.order_by(ExamRecord.submit_time.desc()).all()
    result = []
    for r in records:
        user = User.query.get(r.user_id)
        exam = Exam.query.get(r.exam_id)
        result.append({
            'id': r.id,
            'student_name': user.username if user else 'Unknown',
            'student_id': user.student_id if user else '',
            'exam_title': exam.title if exam else 'Unknown',
            'submit_time': r.submit_time.strftime('%Y-%m-%d %H:%M:%S'),
            'score': r.score,
            'is_valid': r.is_valid
        })
    return jsonify(result)

@bp.route('/admin/records/<int:record_id>', methods=['GET'])
def get_record_detail(record_id):
    record = ExamRecord.query.get_or_404(record_id)
    user = User.query.get(record.user_id)
    exam = Exam.query.get(record.exam_id)
    
    return jsonify({
        'id': record.id,
        'student_name': user.username if user else 'Unknown',
        'student_id': user.student_id if user else '',
        'exam_title': exam.title if exam else 'Unknown',
        'submit_time': record.submit_time.strftime('%Y-%m-%d %H:%M:%S'),
        'score': record.score,
        'snapshot': json.loads(record.snapshot_data) if record.snapshot_data else {}
    })

@bp.route('/admin/exams', methods=['GET'])
def get_admin_exams():
    # 获取所有考卷（包括未发布的）
    exams = Exam.query.all()
    result = []
    for exam in exams:
        result.append({
            'id': exam.id,
            'title': exam.title,
            'type': exam.type,
            'status': exam.status,
            'description': exam.description
        })
    return jsonify(result)

@bp.route('/admin/exams/<int:exam_id>/status', methods=['POST'])
def update_exam_status(exam_id):
    data = request.json
    status = data.get('status')
    if status not in ['published', 'draft', 'archived']:
        return jsonify({'error': 'Invalid status'}), 400
        
    exam = Exam.query.get_or_404(exam_id)
    exam.status = status
    db.session.commit()
    return jsonify({'status': 'success'})
