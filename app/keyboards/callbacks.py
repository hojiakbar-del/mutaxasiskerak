from aiogram.filters.callback_data import CallbackData


class JobDoneCallback(CallbackData, prefix="job_done"):
    specialist_id: int


class RateCallback(CallbackData, prefix="rate"):
    specialist_id: int
    value: int


class SkipCommentCallback(CallbackData, prefix="skip_cmt"):
    specialist_id: int
    value: int


class SpecialistProfileCallback(CallbackData, prefix="sp_prof"):
    specialist_id: int


class SpecialistPortfolioCallback(CallbackData, prefix="sp_portfolio"):
    specialist_id: int


class SpecialistSearchPageCallback(CallbackData, prefix="sp_page"):
    profession: str
    region: str
    district: str
    page: int


class SpecialistPortfolioPageCallback(CallbackData, prefix="sp_port_page"):
    specialist_id: int
    page: int
