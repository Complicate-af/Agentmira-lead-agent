from pydantic import BaseModel
from typing import Optional, List


class BuyerCriteria(BaseModel):

    lead_id: str

    budget_min: Optional[int] = None
    budget_max: Optional[int] = None
    budget_flexible: bool = False

    beds_min: Optional[int] = None
    baths_min: Optional[float] = None

    locations: List[str] = []

    must_haves: List[str] = []
    nice_to_haves: List[str] = []

    timeline: Optional[str] = None

    buyer_type: Optional[str] = None

    flags: List[str] = []

    notes: Optional[str] = None