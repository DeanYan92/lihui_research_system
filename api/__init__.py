import os
from flask import Flask
from flask_cors import CORS
from .models import db

def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    
    # 数据库路径配置
    # 在生产环境(exe)中，数据库可能位于特定目录
    db_path = os.path.join(app.root_path, '..', 'instance', 'lihui_research.sqlite')
    if not os.path.exists(os.path.dirname(db_path)):
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
    app.config.from_mapping(
        SECRET_KEY='dev',
        SQLALCHEMY_DATABASE_URI=f'sqlite:///{db_path}',
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
    )

    if test_config is None:
        app.config.from_pyfile('config.py', silent=True)
    else:
        app.config.from_mapping(test_config)

    CORS(app, resources={r"/api/*": {"origins": "*"}})
    db.init_app(app)

    from . import routes
    app.register_blueprint(routes.bp)

    return app
