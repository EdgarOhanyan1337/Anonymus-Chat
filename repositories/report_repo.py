from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload
from models.report import Report, ReportStatus
from repositories.base import BaseRepository

class ReportRepository(BaseRepository[Report]):
    def __init__(self, session: AsyncSession):
        super().__init__(Report, session)

    async def get_pending_reports(self, limit: int = 10, offset: int = 0) -> List[Report]:
        query = (
            select(Report)
            .where(Report.status == ReportStatus.pending)
            .order_by(Report.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_pending_count(self) -> int:
        from sqlalchemy import func
        query = select(func.count(Report.id)).where(Report.status == ReportStatus.pending)
        result = await self.session.execute(query)
        return result.scalar_one() or 0
        
    async def get_report_with_users(self, report_id: int) -> Optional[Report]:
        query = select(Report).where(Report.id == report_id).options(
            joinedload(Report.reporter),
            joinedload(Report.reported_user)
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()
