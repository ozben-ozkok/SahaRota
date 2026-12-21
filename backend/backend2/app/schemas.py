from datetime import date, datetime, time
from typing import Annotated, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, PlainSerializer


def _fmt(v: Optional[datetime]) -> Optional[str]:
    # Frontend tarihleri "YYYY-MM-DD HH:MM:SS" bekliyor (replace(" ", "T") yapiyor)
    return v.strftime("%Y-%m-%d %H:%M:%S") if v else None


DT = Annotated[Optional[datetime], PlainSerializer(_fmt, return_type=Optional[str], when_used="json")]

Durum = Literal["beklemede", "rotada", "inceleniyor", "cozuldu", "reddedildi"]


class ORM(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# ---------- cikti ----------
class KategoriOut(ORM):
    id: int
    ad: str
    tekrar_pencere_gun: int
    tekrar_yaricap_metre: float
    oncelik_katsayisi: int
    aktif_mi: int


class KullaniciOut(ORM):
    id: int
    ad_soyad: str
    sicil_no: Optional[str]
    rol: str
    aktif_mi: int
    olusturulma_tarihi: DT


class SikayetOut(ORM):
    id: int
    kategori_id: int
    ilce: str
    mahalle: str
    adres_metni: str
    enlem: Optional[float]
    boylam: Optional[float]
    durum: str
    tekrar_mi: int
    tekrar_edilen_sikayet_id: Optional[int]
    tekrar_sayisi: int
    olusturulma_tarihi: DT
    cozulme_tarihi: DT


class SikayetLogOut(ORM):
    id: int
    sikayet_id: int
    degistiren_id: Optional[int]
    eski_durum: Optional[str]
    yeni_durum: str
    not_metni: Optional[str]
    olusturulma_tarihi: DT


class RotaOut(ORM):
    id: int
    baslik: str
    atanan_kullanici_id: Optional[int]
    olusturan_kullanici_id: Optional[int]
    vardiya_tarihi: date
    durum: str
    olusturulma_tarihi: DT


class RotaDurakOut(ORM):
    id: int
    rota_id: int
    sikayet_id: int
    durak_sirasi: int
    tahmini_varis: DT
    ziyaret_tarihi: DT


class BootstrapOut(BaseModel):
    """Frontend'deki DB nesnesiyle birebir ayni anahtarlar."""
    kullanicilar: list[KullaniciOut]
    kategoriler: list[KategoriOut]
    sikayetler: list[SikayetOut]
    sikayet_loglari: list[SikayetLogOut]
    rotalar: list[RotaOut]
    rota_duraklari: list[RotaDurakOut]


class DuplicateMatchOut(ORM):
    sikayet: SikayetOut
    mesafe_m: int
    cozulmus_mu: bool
    pencere_gun: int
    yaricap_m: float


class DuplicateCheckOut(BaseModel):
    tekrar_var: bool
    eslesme: Optional[DuplicateMatchOut] = None


class SikayetCreateOut(BaseModel):
    sikayet: SikayetOut
    tekrar_eslesme: Optional[DuplicateMatchOut] = None


# ---------- girdi ----------
class DuplicateCheckIn(BaseModel):
    kategori_id: int
    enlem: float = Field(ge=-90, le=90)
    boylam: float = Field(ge=-180, le=180)


class SikayetCreate(DuplicateCheckIn):
    ilce: str = Field(min_length=1, max_length=80)
    mahalle: str = Field(min_length=1, max_length=100)
    adres_metni: str = Field(min_length=1)


class DurumIn(BaseModel):
    durum: Durum
    not_metni: str = Field(min_length=1)


class RotaCreate(BaseModel):
    baslik: str = Field(min_length=1, max_length=140)
    atanan_kullanici_id: int
    vardiya_tarihi: date
    sikayet_idleri: list[int] = Field(min_length=1)  # liste sirasi = durak sirasi
    baslangic_saati: time = time(9, 30)
    durak_arasi_dk: int = Field(default=30, ge=5, le=240)
