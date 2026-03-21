from typing import Optional, List, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from models.report import Report, ReportStatus
from models.punishment import Punishment, PunishmentType
from models.user import UserStatus
from repositories.report_repo import ReportRepository
from repositories.punishment_repo import PunishmentRepository
from repositories.user_repo import UserRepository
from datetime import datetime, timezone, timedelta

class AdminService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.report_repo = ReportRepository(session)
        self.punishment_repo = PunishmentRepository(session)
        self.user_repo = UserRepository(session)

    async def submit_report(self, chat_id: int, reporter_id: int, reported_user_id: int) -> Report:
        return await self.report_repo.create(
            chat_id=chat_id,
            reporter_id=reporter_id,
            reported_user_id=reported_user_id,
            status=ReportStatus.pending
        )

    async def get_pending_reports(self, page: int = 1, page_size: int = 10) -> Tuple[List[Report], int]:
        offset = (page - 1) * page_size
        reports = await self.report_repo.get_pending_reports(limit=page_size, offset=offset)
        total = await self.report_repo.get_pending_count()
        return reports, total
        
    async def get_report_details(self, report_id: int) -> Optional[Report]:
        return await self.report_repo.get_report_with_users(report_id)

    async def resolve_report(self, report_id: int, action: str, duration_minutes: Optional[int] = None) -> bool:
        report = await self.report_repo.get_by_id(report_id)
        if not report:
            return False

        if action == "ignore":
            await self.report_repo.update(report_id, status=ReportStatus.ignored)
            return True

        if action in ["ban", "mute"]:
            punish_type = PunishmentType.ban if action == "ban" else PunishmentType.mute
            expires_at = datetime.now(timezone.utc) + timedelta(minutes=duration_minutes) if duration_minutes else None
            duration_sec = duration_minutes * 60 if duration_minutes else None
            
            await self.punishment_repo.create(
                user_id=report.reported_user_id,
                type=punish_type,
                duration=duration_sec,
                expires_at=expires_at
            )
            
            # update user status if ban
            if action == "ban":
                await self.user_repo.update(report.reported_user_id, status=UserStatus.banned)

            await self.report_repo.update(report_id, status=ReportStatus.resolved)
            return True
            
        return False
