from typing import List
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models import Specialist


async def find_specialists(
    session: AsyncSession,
    profession: str,
    region: str,
    district: str,
) -> List[Specialist]:
    """Return all specialists matching profession + region + district."""
    stmt = (
        select(Specialist)
        .where(
            Specialist.profession == profession,
            Specialist.region == region,
            Specialist.district == district,
        )
        .order_by(Specialist.created_at.desc())
    )
    result = await session.execute(stmt)
    return list(result.scalars().all())


async def specialist_exists(session: AsyncSession, telegram_id: int) -> bool:
    """Check if a specialist with this telegram_id is already registered."""
    stmt = select(Specialist.id).where(Specialist.telegram_id == telegram_id)
    result = await session.execute(stmt)
    return result.scalar() is not None


async def create_specialist(
    session: AsyncSession,
    telegram_id: int,
    full_name: str,
    profession: str,
    region: str,
    district: str,
    phone_number: str,
) -> Specialist:
    """Persist a new specialist record."""
    specialist = Specialist(
        telegram_id=telegram_id,
        full_name=full_name,
        profession=profession,
        region=region,
        district=district,
        phone_number=phone_number,
    )
    session.add(specialist)
    await session.commit()
    await session.refresh(specialist)
    return specialist
