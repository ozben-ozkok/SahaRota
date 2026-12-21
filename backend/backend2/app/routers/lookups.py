from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Kategori, Kullanici, Rota, RotaDurak, Sikayet, SikayetLog
from app.schemas import BootstrapOut

router = APIRouter(tags=["genel"])


@router.get("/bootstrap", response_model=BootstrapOut)
def bootstrap(db: Session = Depends(get_db)):
    """Frontend'in açılışta tek istekle tüm tabloları yüklemesi için."""
    return {
        "kullanicilar": db.scalars(select(Kullanici).order_by(Kullanici.id)).all(),
        "kategoriler": db.scalars(select(Kategori).order_by(Kategori.id)).all(),
        "sikayetler": db.scalars(select(Sikayet).order_by(Sikayet.olusturulma_tarihi.desc())).all(),
        "sikayet_loglari": db.scalars(select(SikayetLog).order_by(SikayetLog.id)).all(),
        "rotalar": db.scalars(select(Rota).order_by(Rota.id)).all(),
        "rota_duraklari": db.scalars(select(RotaDurak).order_by(RotaDurak.rota_id, RotaDurak.durak_sirasi)).all(),
    }
