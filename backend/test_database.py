from uuid import uuid4

from sqlalchemy import inspect, text

from app.database.connection import (
    engine,
    SessionLocal,
    Base,
)

from app.models import Scan, Finding


def test_database_connection():

    with engine.connect() as connection:

        result = connection.execute(
            text("SELECT 1")
        )

        assert result.scalar() == 1


def test_database_tables_created():

    Base.metadata.create_all(bind=engine)

    table_names = set(
        inspect(engine).get_table_names()
    )

    assert "scans" in table_names

    assert "findings" in table_names


def test_scan_and_finding_creation():

    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    scan_id = str(uuid4())

    try:

        scan = Scan(

            scan_id=scan_id,

            owner_id="test-owner",

            profile_name="test-profile",

            status="completed",

            total_findings=1,

            risk_score=50,

            risk_level="medium",

        )

        db.add(scan)

        db.flush()

        finding = Finding(

            finding_id=str(uuid4()),

            scan_id=scan_id,

            title="Test wildcard finding",

            severity="high",

            status="open",

            risk_points=20,

        )

        db.add(finding)

        db.commit()

        saved_scan = (
            db.query(Scan)
            .filter(Scan.scan_id == scan_id)
            .first()
        )

        saved_finding = (
            db.query(Finding)
            .filter(Finding.scan_id == scan_id)
            .first()
        )

        assert saved_scan is not None

        assert saved_finding is not None

        assert saved_finding.scan_id == scan_id

    finally:

        db.query(Finding).filter(
            Finding.scan_id == scan_id
        ).delete()

        db.query(Scan).filter(
            Scan.scan_id == scan_id
        ).delete()

        db.commit()

        db.close()