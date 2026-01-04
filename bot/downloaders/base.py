# region imports

from abc import ABC, abstractmethod
from pydantic import BaseModel, HttpUrl
from typing import List, Optional

# endregion


class Media(BaseModel):
    download_url: Optional[str] = None
    media_path: Optional[str] = None
    media_type: Optional[str] = None
    duration: Optional[int] = None
    thumbnail: Optional[str | HttpUrl] = None
    width: Optional[int] = None
    height: Optional[int] = None
    info: Optional[dict] = None
    
    
class Medias(BaseModel):
    
    STATUS : bool | int | None = None  # None : Not found | False : Error | True : Downloaded
    MEDIAS: Optional[List[Media]] = []
    TITLE: Optional[str] = None
    DESCRIPTION: Optional[str] = None
    
    
class BaseDownloaders(ABC):
    
    def __init__(self, url: str) -> None:
        self.url = url
        self.medias = Medias()


    @abstractmethod
    async def get_medias(self) -> Medias:
        pass

    @abstractmethod
    async def download_media(self, index: int) -> Media | None:
        pass
