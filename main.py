from GUI.login_window import LoginWindow
from GUI.chatbot_window import ChatbotWindow
from Database.database import init_pool, close_pool
from Services.sync_service import start_background_sync

import subprocess
import sys
import threading

if __name__ == "__main__":
    try:
        init_pool()
        print("Baza de date pornita!")
    except Exception as e:
        print(f"Conexiunea nu se realizeaza: {e}")
        exit(1)

    web_process = subprocess.Popen([sys.executable, "server.py"], cwd="Web")
    stop_sync_event = threading.Event()
    start_background_sync(stop_sync_event, interval_seconds=10)

    try:
        user = LoginWindow().run()

        if user is not None:
            ChatbotWindow(user).run()
    finally:
        stop_sync_event.set()
        web_process.terminate()
        close_pool()