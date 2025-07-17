from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.folder import Folder
from app.schemas.folder import FolderCreate, FolderUpdate
from typing import List, Optional
from datetime import datetime

class FolderService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_folders(self, user_id: int) -> List[Folder]:
        result = await self.db.execute(select(Folder).where(Folder.user_id == user_id))
        return result.scalars().all()

    async def get_folder(self, folder_id: int, user_id: int) -> Optional[Folder]:
        folder = await self.db.get(Folder, folder_id)
        if folder and folder.user_id == user_id:
            return folder
        return None

    async def create_folder(self, folder_in: FolderCreate, user_id: int) -> Folder:
        folder = Folder(
            **folder_in.model_dump(),
            user_id=user_id,
            job_num=0,
            create_time=datetime.utcnow(),
            update_time=datetime.utcnow(),
        )
        self.db.add(folder)
        await self.db.commit()
        await self.db.refresh(folder)
        return folder

    async def update_folder(self, folder_id: int, folder_in: FolderUpdate, user_id: int) -> Optional[Folder]:
        folder = await self.db.get(Folder, folder_id)
        if not folder or folder.user_id != user_id:
            return None
        for field, value in folder_in.model_dump(exclude_unset=True).items():
            if hasattr(folder, field):
                setattr(folder, field, value)
        folder.update_time = datetime.utcnow()
        await self.db.commit()
        await self.db.refresh(folder)
        return folder

    async def delete_folder(self, folder_id: int, user_id: int) -> bool:
        folder = await self.db.get(Folder, folder_id)
        if not folder or folder.user_id != user_id:
            return False
        await self.db.delete(folder)
        await self.db.commit()
        return True
