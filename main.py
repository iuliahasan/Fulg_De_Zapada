from GUI.login_window import LoginWindow
from GUI.chatbot_window import ChatbotWindow
from Database.database import init_pool, close_pool

if __name__ == "__main__":
    try:
        init_pool()
        print("Baza de date pornita!")
    except Exception as e:
        print(f"Conexiunea nu se realizeaza: {e}")
        exit(1)

    try:
        user = LoginWindow().run()

        if user is not None:
            ChatbotWindow(user).run()
    finally:
        close_pool()