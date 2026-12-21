"""Tekrar eden sikayet tespiti: ayni kategori + yaricap + zaman penceresi."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from math import asin, cos, radians, sin, sqrt
from typing import Optional

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Kategori, Sikayet


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6_371_000
    d_lat, d_lon = radians(lat2 - lat1), radians(lon2 - lon1)
    a = sin(d_lat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(d_lon / 2) ** 2
    return 2 * r * asin(sqrt(a))


@dataclass
class Match:
    sikayet: Sikayet
    mesafe_m: int
    cozulmus_mu: bool
    pencere_gun: int
    yaricap_m: float


def get_active_category(db: Session, kategori_id: int) -> Kategori:
    kat = db.get(Kategori, kategori_id)
    if not kat or not kat.aktif_mi:
        raise HTTPException(400, "Geçersiz veya pasif kategori.")
    return kat


def resolve_root(db: Session, s: Sikayet) -> Sikayet:
    """Tekrar kaydi ise asil (ilk) sikayeti dondurur; zincir olusmasini engeller."""
    if s.tekrar_mi and s.tekrar_edilen_sikayet_id:
        root = db.get(Sikayet, s.tekrar_edilen_sikayet_id)
        if root:
            return root
    return s


def find_duplicate(
    db: Session, kat: Kategori, enlem: float, boylam: float, now: Optional[datetime] = None
) -> Optional[Match]:
    now = now or datetime.now()
    radius = kat.tekrar_yaricap_metre
    cutoff = now - timedelta(days=kat.tekrar_pencere_gun)

    # 1) SQL'de hizli on eleme: sinirlayici kutu (idx_sikayetler_koordinat kullanilir)
    d_lat = radius / 111_320
    d_lon = d_lat / max(cos(radians(enlem)), 0.01)
    ref_date = func.coalesce(Sikayet.cozulme_tarihi, Sikayet.olusturulma_tarihi)

    candidates = db.scalars(
        select(Sikayet).where(
            Sikayet.kategori_id == kat.id,
            Sikayet.durum != "reddedildi",
            Sikayet.enlem.between(enlem - d_lat, enlem + d_lat),
            Sikayet.boylam.between(boylam - d_lon, boylam + d_lon),
            ref_date >= cutoff,
        )
    ).all()

    # 2) Python'da kesin mesafe (Haversine); en yakin kayit kazanir
    best, best_dist = None, float("inf")
    for c in candidates:
        dist = haversine_m(enlem, boylam, c.enlem, c.boylam)
        if dist <= radius and dist < best_dist:
            best, best_dist = c, dist

    if best is None:
        return None

    target = resolve_root(db, best)
    return Match(
        sikayet=target,
        mesafe_m=round(best_dist),
        cozulmus_mu=target.durum == "cozuldu",
        pencere_gun=kat.tekrar_pencere_gun,
        yaricap_m=radius,
    )
