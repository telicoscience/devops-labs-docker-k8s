from flask import Flask
from flask_restful import Api
from .db import init_db
from .app import CreateUser, User, Users, OlaMundo


def create_app(config):
    app = Flask(__name__)
    app.config.from_object(config)
    api = Api(app)
    init_db(app)

    api.add_resource(Users, '/users')
    api.add_resource(OlaMundo, '/')
    api.add_resource(CreateUser, '/user')
    api.add_resource(User, '/user/<string:cpf>')

    return app
