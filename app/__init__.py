from flask import Flask, render_template
from app.webhook.routes import webhook_bp
from app.extensions import mongo
import os

def create_app():
    app = Flask(__name__)
    
    app.config["MONGO_URI"] = os.getenv("MONGO_URI", "mongodb://localhost:27017/webhookDB")
    
    mongo.init_app(app)

    app.register_blueprint(webhook_bp)

    @app.route('/')
    def index():
        return render_template('index.html')

    return app
