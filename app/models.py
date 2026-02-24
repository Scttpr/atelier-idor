import uuid as _uuid

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text, Boolean, func
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


class Operator(Base):
    __tablename__ = "operators"

    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    password = Column(String(128), nullable=False)  # plain text, it's a CTF
    role = Column(String(20), default="operator")  # operator | admin
    codename = Column(String(100))
    uuid = Column(String(36), default=lambda: str(_uuid.uuid1()), unique=True)
    created_at = Column(DateTime, server_default=func.now())
    balance = Column(Float, default=10000.0)

    campaigns = relationship("Campaign", back_populates="operator")
    payloads = relationship("Payload", back_populates="operator")
    invoices = relationship("Invoice", back_populates="operator")


class Campaign(Base):
    __tablename__ = "campaigns"

    id = Column(Integer, primary_key=True)
    operator_id = Column(Integer, ForeignKey("operators.id"), nullable=False)
    name = Column(String(200), nullable=False)
    target_count = Column(Integer, default=0)
    ransom_amount = Column(Float, default=0.0)
    status = Column(String(50), default="active")
    operator_notes = Column(Text, default="")

    operator = relationship("Operator", back_populates="campaigns")
    invoices = relationship("Invoice", back_populates="campaign")


class Payload(Base):
    __tablename__ = "payloads"

    id = Column(Integer, primary_key=True)
    operator_id = Column(Integer, ForeignKey("operators.id"), nullable=False)
    name = Column(String(200), nullable=False)
    malware_type = Column(String(100))  # ransomware, cryptolocker, wiper...
    encryption_algo = Column(String(50))  # AES-256, ChaCha20...
    data = Column(Text, default="")
    operator_notes = Column(Text, default="")

    operator = relationship("Operator", back_populates="payloads")


class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True)
    operator_id = Column(Integer, ForeignKey("operators.id"), nullable=False)
    campaign_id = Column(Integer, ForeignKey("campaigns.id"), nullable=False)
    amount = Column(Float, default=0.0)
    btc_address = Column(String(100))
    paid = Column(Boolean, default=False)
    payment_ref = Column(Text, default="")

    operator = relationship("Operator", back_populates="invoices")
    campaign = relationship("Campaign", back_populates="invoices")


