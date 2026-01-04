import os
import sys
import json
import re

# 添加项目根目录到 path 以便导入 api 模块
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from api import create_app
from api.models import db, Exam, Question, ExamConfig, User

def parse_simple_exam(file_path, exam_type='simple'):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    questions = []
    lines = [l.strip() for l in content.split('\n') if l.strip()]
    
    if 'GSES' in file_path:
        # GSES量表解析 (简单单选)
        # 强制使用 1-7 选项
        for line in lines:
            # 过滤掉说明文字
            if '评价和判断' in line or '非常不同意' in line:
                continue
                
            match = re.match(r'^(\d+)\.(.+)', line) # 注意这里的正则改为匹配点号
            if match:
                q_id = int(match.group(1))
                q_content = match.group(2)
                questions.append({
                    'content': q_content,
                    'q_type': 'matrix', # 改为 matrix 以便在前端横排显示
                    'options': json.dumps([str(i) for i in range(1, 8)]),
                    'score': 0,
                    'order': q_id
                })
    elif 'PANAS' in file_path:
        # PANAS 解析
        # 强制使用 1-5 选项 (PANAS通常是1-5分)
        # 格式改为 matrix 以横排显示
        for line in lines:
            # 尝试匹配带点的格式 (如 "1. 兴趣") 或 不带点 (如 "兴趣")
            # 优先匹配带序号的
            match = re.match(r'^(\d+)\.(.+)', line)
            if match:
                # 限制20题
                if len(questions) >= 20:
                    break
                    
                q_content = match.group(2).strip()
                questions.append({
                    'content': q_content,
                    'q_type': 'input',
                    'options': json.dumps([]),
                    'score': 0,
                    # order 由后续 enumerate 生成
                })
    elif 'PSET' in file_path:
        # PSET 解析
        for line in lines:
            # 匹配 (1) 或 （1） 或 1.
            if re.match(r'^[（\(]\d+[）\)]', line) or re.match(r'^\d+\.', line):
                # 去掉前面的序号和可能的标点
                q_content = re.sub(r'^[（\(]\d+[）\)]\s*|^\d+\.\s*', '', line)
                questions.append({
                    'content': q_content,
                    'q_type': 'single',
                    'options': json.dumps(['没有', '有时', '经常']),
                    'score': 0
                })
    elif '食物频率' in file_path:
        # 食物频率解析
        current_options = ['1天≥2次', '1天1次', '1周4-6次', '1周2-3次', '1周1次', '1周＜1次', '几乎不吃']
        
        for line in lines:
            # 检查是否需要切换单位（表头行）
            if '1天≥4杯' in line:
                current_options = ['1天≥4杯', '1天2-3杯', '1天1杯', '1周4-6杯', '1周2-3杯', '1周1杯', '1周＜1次']
                continue
            elif '1天≥2次' in line and '1天1次' in line: # 再次出现食物频率表头
                current_options = ['1天≥2次', '1天1次', '1周4-6次', '1周2-3次', '1周1次', '1周＜1次', '几乎不吃']
                continue

            # 匹配题目：数字+空格+内容
            match = re.match(r'^(\d+)\s+([^\t\s]+)', line)
            if match:
                q_id = int(match.group(1))
                q_content = match.group(2)
                questions.append({
                    'content': q_content,
                    'q_type': 'matrix', 
                    'options': json.dumps(current_options),
                    'score': 0,
                    'order': q_id # 显式设置 order
                })
    
    return questions

def parse_custom_exam(file_path):
    # 自定义考卷解析
    # 这里我们创建 5 个大题，对应 5 个子测验
    questions = []
    
    # 1. 数字符号
    questions.append({
        'content': '数字符号测验',
        'q_type': 'custom_digit_symbol',
        'options': json.dumps([]),
        'meta_data': json.dumps({
            'time_limit': 90, # 默认90秒
            'mapping': [ # 1-9 对应的符号，前端需要有对应的图片或字符
                {'digit': 1, 'symbol': '—'},
                {'digit': 2, 'symbol': '⊥'},
                {'digit': 3, 'symbol': '⊐'},
                {'digit': 4, 'symbol': 'L'},
                {'digit': 5, 'symbol': '∪'},
                {'digit': 6, 'symbol': 'O'},
                {'digit': 7, 'symbol': '∧'},
                {'digit': 8, 'symbol': '×'},
                {'digit': 9, 'symbol': '='}
            ],
            'practice': [5, 4, 8, 6, 9, 7, 1, 8, 1, 4, 3, 7, 2, 3, 2, 6, 5, 9], # 练习题序列
            'test': [ # 测试题序列，这里简化，实际应更长或随机生成
                1, 5, 2, 9, 3, 4, 8, 6, 7, 2, 8, 5, 1, 3, 9, 4, 6, 7, 2, 5,
                1, 3, 8, 4, 9, 7, 6, 2, 5, 1, 9, 3, 4, 8, 6, 7, 2, 5, 1, 3
            ]
        })
    })
    
    # 2. 数字划消
    questions.append({
        'content': '数字划消测验',
        'q_type': 'custom_digit_cancellation',
        'options': json.dumps([]),
        'meta_data': json.dumps({
            'time_limit': 120,
            'target_rule': '3_7', # 划掉3和7之间的数字
            'matrix_size': [10, 20], # 10行20列
            # 实际矩阵可能由前端生成或后端生成，这里由后端生成一个示例
            # 'matrix': ... 
        })
    })
    
    # 3. 心算词语回忆
    # 解析文档中的题目
    # 2题第1组: 5+3=?板栗, 7-6=?菠萝
    # ...
    # 这里硬编码一部分作为示例，实际应解析文本
    memory_tasks = [
        {
            'group_name': '2题第1组',
            'items': [
                {'calc': '5 + 3 = ?', 'answer': 8, 'word': '板栗'},
                {'calc': '7 - 6 = ?', 'answer': 1, 'word': '菠萝'}
            ]
        },
        {
            'group_name': '2题第2组',
            'items': [
                {'calc': '3 + 3 = ?', 'answer': 6, 'word': '青菜'},
                {'calc': '4 - 2 = ?', 'answer': 2, 'word': '衣柜'}
            ]
        }
        # ... 更多题目
    ]
    
    questions.append({
        'content': '心算词语回忆测验',
        'q_type': 'custom_memory_calc',
        'options': json.dumps([]),
        'meta_data': json.dumps({
            'tasks': memory_tasks,
            'show_time': 5,
            'recall_time': 30
        })
    })
    
    # 4. 无意义图形再认
    # 需要扫描目录
    img_base_path = 'exam_questions/无意义图形再认'
    questions.append({
        'content': '无意义图形再认测验',
        'q_type': 'custom_image_recognition',
        'options': json.dumps([]),
        'meta_data': json.dumps({
            'memory_phase_path': f'{img_base_path}/记忆阶段',
            'recognition_phase_path': f'{img_base_path}/再认阶段',
            # 实际应用中，这里应该是具体的文件列表
            'memory_images': [f'图片{i}.png' for i in range(1, 17)], # 假设1-16
            'recognition_images': [f'图片{i}.png' for i in range(16, 32)], # 假设16-31
            'show_time': 5,
            'response_time': 8
        })
    })
    
    # 5. 折纸测验
    questions.append({
        'content': '折纸测验',
        'q_type': 'custom_paper_folding',
        'options': json.dumps([]),
        'meta_data': json.dumps({
            'example_path': 'exam_questions/折纸测验/例子',
            'question_path': 'exam_questions/折纸测验/题目',
            'questions': [
                {'id': 1, 'image': '1.png', 'answer': 'A'}, # 答案需要确认，这里占位
                {'id': 2, 'image': '2.png', 'answer': 'B'},
                # ...
            ]
        })
    })
    
    return questions

def seed_database():
    app = create_app()
    with app.app_context():
        db.create_all()
        
        # 检查是否已存在
        if Exam.query.first():
            print("Database already seeded.")
            return

        # 创建默认考官
        admin = User(username='adminLH', role='admin', password='adminLH') # 实际应加密
        db.session.add(admin)
        
        base_dir = os.path.join(os.path.dirname(__file__), '..', 'exam_questions')
        files = os.listdir(base_dir)
        
        for file in files:
            if not file.endswith('.txt'):
                continue
                
            file_path = os.path.join(base_dir, file)
            print(f"Processing {file}...")
            
            if '自定义' in file:
                exam = Exam(
                    title=file.replace('.txt', ''),
                    type='custom',
                    description='包含数字符号、数字划消、心算词语回忆、无意义图形再认、折纸测验',
                    is_initial=True,
                    source_file=file,
                    status='published'
                )
                db.session.add(exam)
                db.session.flush() # 获取ID
                
                questions = parse_custom_exam(file_path)
                for idx, q_data in enumerate(questions):
                    q = Question(
                        exam_id=exam.id,
                        content=q_data['content'],
                        q_type=q_data['q_type'],
                        options=q_data['options'],
                        meta_data=q_data.get('meta_data'),
                        order=idx + 1
                    )
                    db.session.add(q)
                    
            else:
                # 简单考卷
                exam = Exam(
                    title=file.replace('.txt', ''),
                    type='simple',
                    description='简单量表测试',
                    is_initial=True,
                    source_file=file,
                    status='published'
                )
                db.session.add(exam)
                db.session.flush()
                
                questions = parse_simple_exam(file_path)
                for idx, q_data in enumerate(questions):
                    q = Question(
                        exam_id=exam.id,
                        content=q_data['content'],
                        q_type=q_data['q_type'],
                        options=q_data['options'],
                        score=q_data['score'],
                        order=q_data.get('order', idx + 1) # 优先使用 q_data 中的 order
                    )
                    db.session.add(q)
        
        db.session.commit()
        print("Database seeded successfully!")

if __name__ == '__main__':
    seed_database()
