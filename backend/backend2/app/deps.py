from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Kullanici

# Hangi rol hangi islemi yapabilir? Politikaya gore buradan degistir.
ROUTE_CREATE_ROLES = ("amir",)
STATUS_UPDATE_ROLES = ("memur", "amir")


def current_user(
    x_user_id: int = Header(..., alias="X-User-Id"),
    db: Session = Depends(get_db),
) -> Kullanici:
    # NOT: Bu basit bir kimlik tasimasidir (frontend'deki "aktif kullanici" secimi).
    # Canli ortamda JWT / oturum dogrulamasi ile degistirilmelidir.
    user = db.get(Kullanici, x_user_id)
    if not user or not user.aktif_mi:
        raise HTTPException(401, "Geçersiz veya pasif kullanıcı.")
    return user


def require_roles(*roles: str):
    def checker(user: Kullanici = Depends(current_user)) -> Kullanici:
        if user.rol not in roles:
            raise HTTPException(
                403, f"Bu işlem için yetkiniz yok (gerekli rol: {', '.join(roles)})."
            )
        return user

    return checker
