from datetime import datetime
from typing import Dict, List, Optional, Tuple

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models import PortfolioItem, ProfileView, RatingSnapshot, Review, Specialist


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
    """Persist a new specialist record. Raises IntegrityError if duplicate telegram_id."""
    specialist = Specialist(
        telegram_id=telegram_id,
        full_name=full_name,
        profession=profession,
        region=region,
        district=district,
        phone_number=phone_number,
    )
    session.add(specialist)
    try:
        await session.commit()
        await session.refresh(specialist)
    except IntegrityError:
        await session.rollback()
        raise
    return specialist


async def get_specialist_by_id(
    session: AsyncSession, specialist_id: int
) -> Specialist | None:
    result = await session.execute(select(Specialist).where(Specialist.id == specialist_id))
    return result.scalar_one_or_none()


async def get_specialist_by_telegram_id(
    session: AsyncSession, telegram_id: int
) -> Specialist | None:
    result = await session.execute(
        select(Specialist).where(Specialist.telegram_id == telegram_id)
    )
    return result.scalar_one_or_none()


async def create_review(
    session: AsyncSession,
    specialist_id: int,
    customer_telegram_id: int,
    rating: int,
    comment: str | None,
) -> Review:
    review = Review(
        specialist_id=specialist_id,
        customer_telegram_id=customer_telegram_id,
        rating=rating,
        comment=comment,
    )
    session.add(review)
    await session.commit()
    await session.refresh(review)
    return review


async def has_reviewed(
    session: AsyncSession, specialist_id: int, customer_telegram_id: int
) -> bool:
    stmt = select(Review.id).where(
        Review.specialist_id == specialist_id,
        Review.customer_telegram_id == customer_telegram_id,
    )
    result = await session.execute(stmt)
    return result.scalar_one_or_none() is not None


async def get_rating_stats_bulk(
    session: AsyncSession, specialist_ids: List[int]
) -> Dict[int, Tuple[float, int]]:
    if not specialist_ids:
        return {}

    stmt = (
        select(
            Review.specialist_id,
            func.round(func.avg(Review.rating), 2),
            func.count(Review.id),
        )
        .where(Review.specialist_id.in_(specialist_ids))
        .group_by(Review.specialist_id)
    )
    result = await session.execute(stmt)
    rows = result.all()
    return {specialist_id: (float(avg), int(count)) for specialist_id, avg, count in rows}


async def get_top_specialists(
    session: AsyncSession, limit: int = 10, min_reviews: int = 1
) -> List[Tuple[Specialist, float, int]]:
    stmt = (
        select(
            Specialist,
            func.round(func.avg(Review.rating), 2).label("avg_rating"),
            func.count(Review.id).label("review_count"),
        )
        .join(Review, Review.specialist_id == Specialist.id)
        .group_by(Specialist.id)
        .having(func.count(Review.id) >= min_reviews)
        .order_by(func.avg(Review.rating).desc(), func.count(Review.id).desc())
        .limit(limit)
    )
    result = await session.execute(stmt)
    rows = result.all()
    return [(s, float(avg), int(count)) for s, avg, count in rows]


async def record_profile_view(
    session: AsyncSession, specialist_id: int, viewer_telegram_id: int
) -> None:
    session.add(
        ProfileView(specialist_id=specialist_id, viewer_telegram_id=viewer_telegram_id)
    )
    await session.commit()


async def get_weekly_view_count(
    session: AsyncSession, specialist_id: int, since: datetime
) -> int:
    stmt = select(func.count(func.distinct(ProfileView.viewer_telegram_id))).where(
        ProfileView.specialist_id == specialist_id,
        ProfileView.viewed_at >= since,
    )
    return (await session.execute(stmt)).scalar() or 0


async def get_current_rating(
    session: AsyncSession, specialist_id: int
) -> Tuple[Optional[float], int]:
    stmt = select(func.avg(Review.rating), func.count(Review.id)).where(
        Review.specialist_id == specialist_id
    )
    avg, count = (await session.execute(stmt)).one()
    return (round(avg, 2) if avg is not None else None, count or 0)


async def get_latest_snapshot(
    session: AsyncSession, specialist_id: int
) -> Optional[RatingSnapshot]:
    stmt = (
        select(RatingSnapshot)
        .where(RatingSnapshot.specialist_id == specialist_id)
        .order_by(RatingSnapshot.week_start.desc())
        .limit(1)
    )
    return (await session.execute(stmt)).scalar_one_or_none()


async def save_snapshot(
    session: AsyncSession,
    specialist_id: int,
    week_start: datetime,
    avg_rating: Optional[float],
    review_count: int,
) -> None:
    session.add(
        RatingSnapshot(
            specialist_id=specialist_id,
            week_start=week_start,
            avg_rating=avg_rating,
            review_count=review_count,
        )
    )
    await session.commit()


async def create_portfolio_item(
    session: AsyncSession,
    specialist_id: int,
    file_id: str,
    media_type: str,
    caption: Optional[str] = None,
    file_path: Optional[str] = None,
) -> PortfolioItem:
    item = PortfolioItem(
        specialist_id=specialist_id,
        file_id=file_id,
        media_type=media_type,
        caption=caption,
        file_path=file_path,
    )
    session.add(item)
    await session.commit()
    await session.refresh(item)
    return item


async def get_portfolio_items(
    session: AsyncSession, specialist_id: int
) -> List[PortfolioItem]:
    result = await session.execute(
        select(PortfolioItem)
        .where(PortfolioItem.specialist_id == specialist_id)
        .order_by(PortfolioItem.created_at.desc())
    )
    return list(result.scalars().all())
