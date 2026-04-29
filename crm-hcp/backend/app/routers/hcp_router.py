"""
HCP Router – CRUD endpoints for Healthcare Professionals
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.db.database import get_db
from app.models.db_models import HCP
from app.models.schemas import HCPCreate, HCPResponse

router = APIRouter(prefix="/hcps", tags=["HCPs"])


@router.get("/", response_model=List[HCPResponse])
def list_hcps(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    """List all HCPs with optional pagination."""
    return db.query(HCP).offset(skip).limit(limit).all()


@router.get("/search", response_model=List[HCPResponse])
def search_hcps(q: str, db: Session = Depends(get_db)):
    """Search HCPs by name or institution."""
    return db.query(HCP).filter(
        HCP.name.ilike(f"%{q}%") | HCP.institution.ilike(f"%{q}%")
    ).limit(20).all()


@router.get("/{hcp_id}", response_model=HCPResponse)
def get_hcp(hcp_id: int, db: Session = Depends(get_db)):
    """Get a specific HCP by ID."""
    hcp = db.query(HCP).filter(HCP.id == hcp_id).first()
    if not hcp:
        raise HTTPException(status_code=404, detail="HCP not found")
    return hcp


@router.post("/", response_model=HCPResponse, status_code=201)
def create_hcp(payload: HCPCreate, db: Session = Depends(get_db)):
    """Create a new HCP record."""
    hcp = HCP(**payload.model_dump())
    db.add(hcp)
    db.commit()
    db.refresh(hcp)
    return hcp


@router.put("/{hcp_id}", response_model=HCPResponse)
def update_hcp(hcp_id: int, payload: HCPCreate, db: Session = Depends(get_db)):
    """Update an existing HCP record."""
    hcp = db.query(HCP).filter(HCP.id == hcp_id).first()
    if not hcp:
        raise HTTPException(status_code=404, detail="HCP not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(hcp, k, v)
    db.commit()
    db.refresh(hcp)
    return hcp
