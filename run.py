import os
import threading
import time
from flask import Flask

# ===============================
# 1️⃣ Flask blueprints
# ===============================
from routes.mvp.auth import auth_bp
from routes.mvp.pages import page_bp

# 1. Import the DB engine and Base
from db import engine, Base
# 2. IMPORTANT: Import your models so SQLAlchemy "sees" them
from models import User
# 3. Import your Flask blueprints and Bot instance
from bot.bot_instance import bot

# from routes.api import api_bp
# 4. IMPORTANT: Import handlers to register them to the bot
# import handlers.commands

from db import Session



app = Flask(__name__)

app.secret_key = os.getenv('SECRET_KEY')

@app.teardown_appcontext
def shutdown_session(exception=None):
    Session.remove()
    
# app.register_blueprint(api_bp)
app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(page_bp)

def setup_database():
    print("⏳ Initializing database...")
    # This creates the .db file and all tables (users, etc.) 
    # only if they don't exist yet.
    print(Base.metadata.create_all(bind=engine))
    print("✅ Database tables created successfully.")

def run_bot():
    print("🤖 Starting Telegram Bot...")
    # This will now have the 'users' table ready for queries
    bot.infinity_polling()
    

if __name__ == '__main__':
    # STEP 1: Always setup database first
    setup_database()
    
    # STEP 2: Start Bot in a background thread
    bot_thread = threading.Thread(target=run_bot, daemon=True)
    bot_thread.start()
    
    # Give the bot 1 second to connect
    time.sleep(1)
    
    # STEP 3: Run Flask in the main thread
    print("🌐 Starting Flask server on http://localhost:5000")
    # use_reloader=False is mandatory when using threads
    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)
