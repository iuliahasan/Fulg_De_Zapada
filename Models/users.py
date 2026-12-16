from datetime import datetime
from typing import Optional

class User:
    def __init__(self, user_id:Optional[int], name, password, created_at:Optional[datetime], xp:int, streak:int, last_active:str, level:str='beginner'):
        self.user_id = user_id
        self.username = name
        self.password = password
        self.created_at = created_at
        self.current_level = level
        self.xp = xp
        self.streak = streak
        self.last_active = last_active