# backend/app/api/routes/verfuegbarkeit.py

from fastapi import APIRouter, Depends, Query
from typing import Optional
from sqlalchemy.orm import Session

from ...database import get_db
from ...services.verfuegbarkeits_service import (
    VerfuegbarkeitsService, FilterOptionen,
)
from ..deps import get_current_user

router = APIRouter(
    prefix="/api/verfuegbarkeit",
    tags=["Verfügbarkeit"],
)


def parse_filter(
    jahr: Optional[int] = Query(None),
    kalenderwoche: Optional[int] = Query(None),
    lehrgang_id: Optional[int] = Query(None),
    klasse_id: Optional[int] = Query(None),
    fachabteilung_id: Optional[int] = Query(None),
    nur_verfuegbare: bool = Query(False),
    nur_passende: bool = Query(True),
    raum_typ: Optional[str] = Query(None),
    teilnehmer: Optional[int] = Query(None),
) -> FilterOptionen:
    return FilterOptionen(
        jahr=jahr,
        kalenderwoche=kalenderwoche,
        lehrgang_id=lehrgang_id,
        klasse_id=klasse_id,
        fachabteilung_id=fachabteilung_id,
        nur_verfuegbare=nur_verfuegbare,
        nur_passende=nur_passende,
        raum_typ=raum_typ,
        teilnehmer_anzahl=teilnehmer,
    )


def format_response(eintraege):
    return {
        "anzahl_gesamt": len(eintraege),
        "anzahl_verfuegbar": sum(
            1 for r in eintraege if r.status.ist_verfuegbar
        ),
        "eintraege": [r.to_dict() for r in eintraege],
    }


@router.get("/ausbilder")
def ausbilder(
    filter: FilterOptionen = Depends(parse_filter),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    service = VerfuegbarkeitsService(db)
    return format_response(service.ausbilder_liste(filter))


@router.get("/raeume")
def raeume(
    filter: FilterOptionen = Depends(parse_filter),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    service = VerfuegbarkeitsService(db)
    return format_response(service.raum_liste(filter))


@router.get("/klassen")
def klassen(
    filter: FilterOptionen = Depends(parse_filter),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    service = VerfuegbarkeitsService(db)
    return format_response(service.klassen_liste(filter))


@router.get("/lehrgaenge")
def lehrgaenge(
    filter: FilterOptionen = Depends(parse_filter),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    service = VerfuegbarkeitsService(db)
    return format_response(service.lehrgang_liste(filter))