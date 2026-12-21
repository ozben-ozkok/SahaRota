"""zabita_rota_db tablolarinin SQLAlchemy karsiliklari (mevcut sema aynen korunur)."""
from datetime import date, datetime
from typing import Optional

from sqlalchemy import BigInteger, Date, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Kategori(Base):
    __tablename__ = "kategoriler"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    ad: Mapped[str] = mapped_column(String(100))
    tekrar_pencere_gun: Mapped[int] = mapped_column(Integer, default=30)
    tekrar_yaricap_metre: Mapped[float] = mapped_column(Float, default=50)
    oncelik_katsayisi: Mapped[int] = mapped_column(Integer, default=1)
    aktif_mi: Mapped[int] = mapped_column(Integer, default=1)


class Kullanici(Base):
    __tablename__ = "kullanicilar"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    ad_soyad: Mapped[str] = mapped_column(String(120))
    sicil_no: Mapped[Optional[str]] = mapped_column(String(30))
    rol: Mapped[str] = mapped_column(String(30), default="memur")
    aktif_mi: Mapped[int] = mapped_column(Integer, default=1)
    olusturulma_tarihi: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)


class Sikayet(Base):
    __tablename__ = "sikayetler"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    kategori_id: Mapped[int] = mapped_column(ForeignKey("kategoriler.id"))
    ilce: Mapped[str] = mapped_column(String(80))
    mahalle: Mapped[str] = mapped_column(String(100))
    adres_metni: Mapped[str] = mapped_column(Text)
    enlem: Mapped[Optional[float]] = mapped_column(Float)
    boylam: Mapped[Optional[float]] = mapped_column(Float)
    durum: Mapped[str] = mapped_column(String(25), default="beklemede")
    tekrar_mi: Mapped[int] = mapped_column(Integer, default=0)
    tekrar_edilen_sikayet_id: Mapped[Optional[int]] = mapped_column(ForeignKey("sikayetler.id"))
    tekrar_sayisi: Mapped[int] = mapped_column(Integer, default=0)
    olusturulma_tarihi: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    cozulme_tarihi: Mapped[Optional[datetime]] = mapped_column(DateTime)


class SikayetLog(Base):
    __tablename__ = "sikayet_loglari"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    sikayet_id: Mapped[int] = mapped_column(ForeignKey("sikayetler.id"))
    degistiren_id: Mapped[Optional[int]] = mapped_column(ForeignKey("kullanicilar.id"))
    eski_durum: Mapped[Optional[str]] = mapped_column(String(25))
    yeni_durum: Mapped[str] = mapped_column(String(25))
    not_metni: Mapped[Optional[str]] = mapped_column(Text)
    olusturulma_tarihi: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)


class Rota(Base):
    __tablename__ = "rotalar"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    baslik: Mapped[str] = mapped_column(String(140))
    atanan_kullanici_id: Mapped[Optional[int]] = mapped_column(ForeignKey("kullanicilar.id"))
    olusturan_kullanici_id: Mapped[Optional[int]] = mapped_column(ForeignKey("kullanicilar.id"))
    vardiya_tarihi: Mapped[date] = mapped_column(Date)
    durum: Mapped[str] = mapped_column(String(20), default="planlandi")
    olusturulma_tarihi: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)


class RotaDurak(Base):
    __tablename__ = "rota_duraklari"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    rota_id: Mapped[int] = mapped_column(ForeignKey("rotalar.id"))
    sikayet_id: Mapped[int] = mapped_column(ForeignKey("sikayetler.id"))
    durak_sirasi: Mapped[int] = mapped_column(Integer)
    tahmini_varis: Mapped[Optional[datetime]] = mapped_column(DateTime)
    ziyaret_tarihi: Mapped[Optional[datetime]] = mapped_column(DateTime)
