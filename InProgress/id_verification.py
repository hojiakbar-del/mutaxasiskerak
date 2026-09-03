from dataclasses import dataclass
from enum import Enum
from typing import Optional


class VerificationStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


@dataclass(slots=True)
class VerificationRequest:
    """Temporary in-progress representation of a specialist verification request."""

    specialist_telegram_id: int
    full_name: str
    id_card_front_file_id: Optional[str] = None
    id_card_back_file_id: Optional[str] = None
    selfie_with_id_file_id: Optional[str] = None
    status: VerificationStatus = VerificationStatus.PENDING
    admin_comment: Optional[str] = None


def create_verification_request(
    specialist_telegram_id: int,
    full_name: str,
    id_card_front_file_id: Optional[str] = None,
    id_card_back_file_id: Optional[str] = None,
    selfie_with_id_file_id: Optional[str] = None,
) -> VerificationRequest:
    """Build a verification request object for the future DB flow."""
    return VerificationRequest(
        specialist_telegram_id=specialist_telegram_id,
        full_name=full_name,
        id_card_front_file_id=id_card_front_file_id,
        id_card_back_file_id=id_card_back_file_id,
        selfie_with_id_file_id=selfie_with_id_file_id,
    )


def approve_verification(request: VerificationRequest, admin_comment: str | None = None) -> VerificationRequest:
    request.status = VerificationStatus.APPROVED
    request.admin_comment = admin_comment
    return request


def reject_verification(request: VerificationRequest, admin_comment: str | None = None) -> VerificationRequest:
    request.status = VerificationStatus.REJECTED
    request.admin_comment = admin_comment
    return request

