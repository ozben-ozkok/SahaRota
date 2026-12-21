from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import STATUS_UPDATE_ROLES, current_user, require_roles
from app.models import Kullanici, Sikayet, SikayetLog
from app.schemas import (
    DuplicateCheckIn,
    DuplicateCheckOut,
    DurumIn,
    SikayetCreate,
    SikayetCreateOut,
    SikayetLogOut,
    SikayetOut,
)
from app.services.duplicate import find_duplicate, get_active_category, resolve_root

router = APIRouter(prefix="/sikayetler", tags=["sikayetler"])


def _log(db: Session, sikayet_id: int, user_id: int, eski: Optional[str], yeni: str, metin: str):
    db.add(
        SikayetLog(
            sikayet_id=sikayet_id,
            degistiren_id=user_id,
            eski_durum=eski,
            yeni_durum=yeni,
            not_metni=metin,
        )
    )


@router.get("", response_model=list[SikayetOut])
def list_complaints(
    durum: Optional[str] = None,
    kategori_id: Optional[int] = None,
    mahalle: Optional[str] = None,
    sadece_tekrar: bool = False,
    db: Session = Depends(get_db),
):
    stmt = select(Sikayet).order_by(Sikayet.olusturulma_tarihi.desc())
    if durum:
        stmt = stmt.where(Sikayet.durum == durum)
    if kategori_id:
        stmt = stmt.where(Sikayet.kategori_id == kategori_id)
    if mahalle:
        stmt = stmt.where(Sikayet.mahalle == mahalle)
    if sadece_tekrar:
        stmt = stmt.where((Sikayet.tekrar_mi == 1) | (Sikayet.tekrar_sayisi > 0))
    return db.scalars(stmt).all()


@router.post("/tekrar-kontrol", response_model=DuplicateCheckOut)
def check_duplicate(data: DuplicateCheckIn, db: Session = Depends(get_db)):
    """Form doldurulurken canlı uyarı için (kayıt oluşturmaz)."""
    kat = get_active_category(db, data.kategori_id)
    match = find_duplicate(db, kat, data.enlem, data.boylam)
    return {"tekrar_var": match is not None, "eslesme": match}


@router.post("", response_model=SikayetCreateOut, status_code=201)
def create_complaint(
    data: SikayetCreate,
    db: Session = Depends(get_db),
    user: Kullanici = Depends(current_user),
):
    kat = get_active_category(db, data.kategori_id)
    # Tekrar kontrolü sunucuda yapılır; istemciye güvenilmez.
    match = find_duplicate(db, kat, data.enlem, data.boylam)
    target = match.sikayet if match else None

    s = Sikayet(
        kategori_id=data.kategori_id,
        ilce=data.ilce.strip(),
        mahalle=data.mahalle.strip(),
        adres_metni=data.adres_metni.strip(),
        enlem=data.enlem,
        boylam=data.boylam,
        durum="beklemede",
        tekrar_mi=1 if target else 0,
        tekrar_edilen_sikayet_id=target.id if target else None,
        tekrar_sayisi=0,
    )
    db.add(s)
    db.flush()  # s.id oluşsun

    if target:
        # Atomik artış: aynı anda gelen ihbarlarda sayaç kaybolmaz
        db.execute(
            update(Sikayet)
            .where(Sikayet.id == target.id)
            .values(tekrar_sayisi=Sikayet.tekrar_sayisi + 1)
        )
        _log(db, target.id, user.id, target.durum, target.durum,
             f"#{s.id} numaralı yeni ihbar bu kayda bağlandı.")
        _log(db, s.id, user.id, None, "beklemede",
             f"Tekrar şikayet: #{target.id} ile ilişkilendirildi ({match.mesafe_m} m).")
    else:
        _log(db, s.id, user.id, None, "beklemede", "Yeni şikayet kaydı oluşturuldu.")

    db.commit()
    db.refresh(s)
    return {"sikayet": s, "tekrar_eslesme": match}


@router.post("/{sikayet_id}/tekrar", response_model=SikayetOut)
def link_duplicate(
    sikayet_id: int,
    db: Session = Depends(get_db),
    user: Kullanici = Depends(current_user),
):
    """Yeni kayıt açmadan mevcut kaydın tekrar sayısını artırır ("yeni ekip çıkarma")."""
    target = db.get(Sikayet, sikayet_id)
    if not target:
        raise HTTPException(404, "Şikayet bulunamadı.")
    target = resolve_root(db, target)
    if target.durum == "reddedildi":
        raise HTTPException(400, "Reddedilmiş kayda tekrar eklenemez.")

    db.execute(
        update(Sikayet).where(Sikayet.id == target.id).values(tekrar_sayisi=Sikayet.tekrar_sayisi + 1)
    )
    db.refresh(target)
    _log(db, target.id, user.id, target.durum, target.durum,
         f"Aynı noktadan yeni ihbar geldi; tekrar_sayisi {target.tekrar_sayisi} oldu, yeni ekip çıkarılmadı.")
    db.commit()
    db.refresh(target)
    return target


@router.patch("/{sikayet_id}/durum", response_model=SikayetOut)
def update_status(
    sikayet_id: int,
    data: DurumIn,
    db: Session = Depends(get_db),
    user: Kullanici = Depends(require_roles(*STATUS_UPDATE_ROLES)),
):
    s = db.get(Sikayet, sikayet_id)
    if not s:
        raise HTTPException(404, "Şikayet bulunamadı.")

    eski = s.durum
    s.durum = data.durum
    s.cozulme_tarihi = datetime.now() if data.durum == "cozuldu" else None
    _log(db, s.id, user.id, eski, data.durum, data.not_metni.strip())
    db.commit()
    db.refresh(s)
    return s


@router.get("/{sikayet_id}/loglar", response_model=list[SikayetLogOut])
def complaint_logs(sikayet_id: int, db: Session = Depends(get_db)):
    return db.scalars(
        select(SikayetLog).where(SikayetLog.sikayet_id == sikayet_id).order_by(SikayetLog.id)
    ).all()
