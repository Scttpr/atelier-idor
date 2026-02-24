import uuid as _uuid

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models import Base, Campaign, Invoice, Operator, Payload

DATABASE_URL = "sqlite:///./rwaas.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _make_uuid1():
    """Generate a UUID v1 — predictable by design."""
    return str(_uuid.uuid1())


def seed_database():
    """Populate the database with initial CTF data."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    if db.query(Operator).count() > 0:
        db.close()
        return

    # --- Operators ---
    op1 = Operator(
        id=1,
        username="shadow_byte",
        password="shadow123",
        role="operator",
        codename="Shadow Byte",
        uuid=_make_uuid1(),
        balance=10000.0,
    )
    op2 = Operator(
        id=2,
        username="dark_phoenix",
        password="xK7!pH3#nR9$vQ2@",
        role="operator",
        codename="Dark Phoenix",
        uuid=_make_uuid1(),
        balance=25000.0,
    )
    op3 = Operator(
        id=3,
        username="overlord",
        password="4dm1n_m4st3r_k3y",
        role="admin",
        codename="The Operator",
        uuid=_make_uuid1(),
        balance=999999.0,
    )

    db.add_all([op1, op2, op3])
    db.flush()

    # --- Campaigns ---
    campaigns = [
        # shadow_byte campaigns
        Campaign(id=1, operator_id=1, name="Operation Midnight", target_count=500, ransom_amount=0.5, status="active", operator_notes="Nothing here, this is your own campaign."),
        Campaign(id=2, operator_id=1, name="Project Vortex", target_count=200, ransom_amount=1.0, status="paused", operator_notes="Still your campaign, keep looking."),
        # dark_phoenix campaigns — flag in campaign 3
        Campaign(id=3, operator_id=2, name="Phoenix Rising", target_count=1500, ransom_amount=2.0, status="active", operator_notes="FLAG{IDOR_BASIC_campaign_exposed}"),
        Campaign(id=4, operator_id=2, name="Dark Matter", target_count=800, ransom_amount=0.8, status="completed", operator_notes="No flag here."),
        Campaign(id=5, operator_id=2, name="PhoenixNet", target_count=3000, ransom_amount=5.0, status="active", operator_notes="Nice try, but the flag is elsewhere."),
    ]
    db.add_all(campaigns)

    # --- Payloads ---
    payloads = [
        # shadow_byte payloads
        Payload(id=1, operator_id=1, name="ShadowCrypt v1", malware_type="ransomware", encryption_algo="AES-256", data="def encrypt(): pass  # TODO", operator_notes="Your own payload."),
        Payload(id=2, operator_id=1, name="ShadowCrypt v2", malware_type="ransomware", encryption_algo="ChaCha20", data="def encrypt_v2(): pass", operator_notes="Still yours."),
        # dark_phoenix payloads
        Payload(id=3, operator_id=2, name="PhoenixLocker", malware_type="cryptolocker", encryption_algo="RSA-4096", data="import rsa; # phoenix locker code", operator_notes="dark_phoenix's locker - classified."),
        Payload(id=4, operator_id=2, name="PhoenixCrypt", malware_type="wiper", encryption_algo="AES-256-GCM", data="# PhoenixCrypt source code - TOP SECRET", operator_notes="FLAG{BASE64_is_not_encryption}"),
        Payload(id=5, operator_id=2, name="Phoenix Reborn", malware_type="ransomware", encryption_algo="Serpent-256", data="# classified payload", operator_notes="Backup payload for dark_phoenix."),
        # admin hidden payload — gap in IDs, not visible in any listing
        Payload(id=10, operator_id=3, name="ZeroDayKit", malware_type="rootkit", encryption_algo="XChaCha20-Poly1305", data="# ADMIN ONLY - zero day exploit kit", operator_notes="FLAG{ENUMERATION_via_status_codes}"),
    ]
    db.add_all(payloads)

    # --- Invoices ---
    invoices = [
        # shadow_byte invoices
        Invoice(id=1, operator_id=1, campaign_id=1, amount=250.0, btc_address="bc1q_shadow_001", paid=True, payment_ref="Standard payment."),
        Invoice(id=2, operator_id=1, campaign_id=2, amount=200.0, btc_address="bc1q_shadow_002", paid=False, payment_ref="Pending payment."),
        # dark_phoenix invoices
        Invoice(id=3, operator_id=2, campaign_id=3, amount=3000.0, btc_address="bc1q_phoenix_001", paid=True, payment_ref="Big client payment."),
        Invoice(id=4, operator_id=2, campaign_id=4, amount=640.0, btc_address="bc1q_phoenix_002", paid=True, payment_ref="Regular ops."),
        Invoice(id=5, operator_id=2, campaign_id=5, amount=15000.0, btc_address="bc1q_phoenix_003", paid=True, payment_ref="PhoenixNet revenue."),
    ]
    db.add_all(invoices)

    db.commit()
    db.close()
