from datetime import datetime
from typing import Optional

class Discussion:
    def __init__(self, discussion_id: Optional[int], username: str, title: str = 'Conversație nouă',
                 created_at: Optional[datetime] = None, updated_at: Optional[datetime] = None):
        self.discussion_id = discussion_id
        self.username = username
        self.title = title
        self.created_at = created_at
        self.updated_at = updated_at