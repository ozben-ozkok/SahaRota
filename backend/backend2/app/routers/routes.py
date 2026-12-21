from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import ROUTE_CREATE_ROLES, STATUS_UPDATE_ROLES, require_roles
from app.models import Kullanici, Rota, RotaDurak, Sikayet, SikayetLog
from app.schemas import RotaCreate, RotaDurakOut, RotaOut

router = APIRouter(prefix="/rotalar", tags=["rotalar"])

ACTIVE_STATUSES = ("rotada", "inceleniyor")


def _log(db: Session, sikayet_id, user_id, eski, yeni, metin):
    db.add(SikayetLog(sikayet_id=sikayet_id, degistiren_id=user_id,
                      eski_durum=eski, yeni_durum=yeni, not_metni=metin))


@router.post("", response_model=RotaOut, status_code=201)
def create_route(
    data: RotaCreate,
    db: Session = Depends(get_db),
    user: Kullanici = Depends(require_roles(*ROUTE_CREATE_ROLES)),
):
    ids = data.sikayet_idleri
    if len(set(ids)) != len(ids):
        raise HTTPException(400, "Aynı şikayet birden fazla kez seçilemez.")

    officer = db.get(Kullanici, data.atanan_kullanici_id)
    if not officer or not officer.aktif_mi:
        raise HTTPException(400, "Atanan memur bulunamadı veya pasif.")

    # Satırları kilitle: iki amir aynı şikayeti aynı anda rotaya ekleyemesin
    rows = db.scalars(select(Sikayet).where(Sikayet.id.in_(ids)).with_for_update()).all()
    by_id = {s.id: s for s in rows}

    missing = [i for i in ids if i not in by_id]
    if missing:
        raise HTTPException(404, f"Şikayet bulunamadı: {missing}")

    not_pending = [i for i in ids if by_id[i].durum != "beklemede"]
    if not_pending:
        raise HTTPException(409, f"Bu şikayetler artık 'beklemede' değil: {not_pending}")

    # Tekrar kaydının asıl şikayeti zaten sahadaysa ikinci kez ekip çıkarma
    for s in rows:
        if s.tekrar_mi and s.tekrar_edilen_sikayet_id:
            root = db.get(Sikayet, s.tekrar_edilen_sikayet_id)
            if root and root.durum in ACTIVE_STATUSES:
                raise HTTPException(
                    409,
                    f"#{s.id}, #{root.id} numaralı kaydın tekrarı ve o kayıt zaten "
                    f"'{root.durum}'. Gereksiz saha çıkışı engellendi.",
                )

    rota = Rota(
        baslik=data.baslik.strip(),
        atanan_kullanici_id=data.atanan_kullanici_id,
        olusturan_kullanici_id=user.id,
        vardiya_tarihi=data.vardiya_tarihi,
        durum="planlandi",
    )
    db.add(rota)
    db.flush()

    start = datetime.combine(data.vardiya_tarihi, data.baslangic_saati)
    for idx, sid in enumerate(ids, start=1):
        db.add(RotaDurak(
            rota_id=rota.id,
            sikayet_id=sid,
            durak_sirasi=idx,
            tahmini_varis=start + timedelta(minutes=data.durak_arasi_dk * (idx - 1)),
        ))
        s = by_id[sid]
        eski, s.durum = s.durum, "rotada"
        _log(db, sid, user.id, eski, "rotada", f"Rota #{rota.id} içerisine {idx}. durak olarak eklendi.")

    db.commit()
    db.refresh(rota)
    return rota


@router.get("/{rota_id}/duraklar", response_model=list[RotaDurakOut])
def route_stops(rota_id: int, db: Session = Depends(get_db)):
    return db.scalars(
        select(RotaDurak).where(RotaDurak.rota_id == rota_id).order_by(RotaDurak.durak_sirasi)
    ).all()


@router.patch("/{rota_id}/duraklar/{durak_id}/ziyaret", response_model=RotaDurakOut)
def mark_visited(
    rota_id: int,
    durak_id: int,
    db: Session = Depends(get_db),
    user: Kullanici = Depends(require_roles(*STATUS_UPDATE_ROLES)),
):
    """Sahadaki memur durağa vardığında: durak ziyaret edildi, şikayet 'inceleniyor' olur."""
    stop = db.get(RotaDurak, durak_id)
    if not stop or stop.rota_id != rota_id:
        raise HTTPException(404, "Durak bulunamadı.")
    if stop.ziyaret_tarihi:
        raise HTTPException(409, "Bu durak zaten ziyaret edildi.")

    rota = db.get(Rota, rota_id)
    stop.ziyaret_tarihi = datetime.now()

    s = db.get(Sikayet, stop.sikayet_id)
    if s and s.durum == "rotada":
        s.durum = "inceleniyor"
        _log(db, s.id, user.id, "rotada", "inceleniyor", f"Rota #{rota_id} durağı ziyaret edildi.")

    if rota.durum == "planlandi":
        rota.durum = "devam_ediyor"
    db.flush()

    remaining = db.scalar(
        select(func.count()).select_from(RotaDurak)
        .where(RotaDurak.rota_id == rota_id, RotaDurak.ziyaret_tarihi.is_(None))
    )
    if remaining == 0:
        rota.durum = "tamamlandi"  # Not: şemada bu değer örnek veride yok; yeni bir durum eklendi

    db.commit()
    db.refresh(stop)
    return stop
