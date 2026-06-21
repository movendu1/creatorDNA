from abc import ABC, abstractmethod
from typing import List, Dict, Any
from app.models.models import Creator

class PostProvider(ABC):
    @abstractmethod
    def fetch_posts(self, creator: Creator) -> List[Dict[str, Any]]:
        """
        Fetches up to 500 recent posts for the given creator.
        Returns a list of dictionaries containing keys:
            - platform_post_id: Optional[str]
            - content_text: Optional[str]
            - format_type: str
            - posted_at: datetime
            - likes: int
            - comments: int
            - shares: int
            - views: int
            - raw_metadata: dict
        """
        pass
