"""Seed the MySQL database with sample project data for the PoC."""
from datetime import date, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.database.database import SessionLocal, engine, Base, init_db
from app.database.models import (
    Project, ProjectCost, ProjectTask, Employee, Timesheet
)


def seed():
    # 1. Ensure the database exists (MySQL-specific)
    with engine.connect() as conn:
        conn.execute(text(
            "CREATE DATABASE IF NOT EXISTS ai_project_analyst "
            "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        ))
        conn.commit()

    # 2. ✅ CREATE THE TABLES (this was missing!)
    print("📋 Creating database tables...")
    init_db()  # calls Base.metadata.create_all(bind=engine)
    print("✅ Tables created.")

    db: Session = SessionLocal()
    try:
        if db.query(Project).count() > 0:
            print("ℹ️  Database already seeded. Skipping.")
            return

        # Employees
        employees = [
            Employee(name="Alice Chen", role="Senior Engineer", hourly_rate=120, department="Engineering"),
            Employee(name="Bob Martinez", role="Engineer", hourly_rate=95, department="Engineering"),
            Employee(name="Carol Singh", role="Technician", hourly_rate=55, department="Field Ops"),
            Employee(name="David Kim", role="Project Manager", hourly_rate=140, department="PMO"),
            Employee(name="Eva Rossi", role="Engineer", hourly_rate=95, department="Engineering"),
            Employee(name="Frank Okafor", role="Technician", hourly_rate=55, department="Field Ops"),
            Employee(name="Grace Liu", role="Senior Engineer", hourly_rate=125, department="Engineering"),
            Employee(name="Henry Patel", role="Technician", hourly_rate=55, department="Field Ops"),
        ]
        db.add_all(employees)
        db.flush()

        # ---------- Project 1: Solar Plant Alpha (AT RISK) ----------
        p1 = Project(
            name="Solar Plant Alpha",
            description="Utility-scale 50MW solar installation in Nevada.",
            budget=2_450_000, revenue=3_200_000,
            start_date=date.today() - timedelta(days=180),
            end_date=date.today() + timedelta(days=60),
            status="AT_RISK",
        )
        db.add(p1); db.flush()

        for cat, amt, desc, offset in [
            ("labor", 620_000, "Engineering and field labor", -150),
            ("material", 540_000, "Solar panels and inverters", -120),
            ("equipment", 310_000, "Crane and heavy machinery rental", -90),
            ("material", 180_000, "Cabling and mounting hardware", -60),
            ("labor", 140_000, "Additional field technicians", -30),
        ]:
            db.add(ProjectCost(project_id=p1.id, category=cat, amount=amt,
                               description=desc, date=date.today() + timedelta(days=offset)))

        for name, status, pct, offset in [
            ("Site preparation", "DONE", 100.0, -120),
            ("Foundation work", "DONE", 100.0, -90),
            ("Panel installation", "IN_PROGRESS", 68.0, 30),
            ("Electrical wiring", "IN_PROGRESS", 45.0, 45),
            ("Grid connection", "TODO", 0.0, 60),
            ("Testing & commissioning", "TODO", 0.0, 75),
        ]:
            db.add(ProjectTask(project_id=p1.id, name=name, status=status,
                               completion_pct=pct, due_date=date.today() + timedelta(days=offset)))

        for emp in employees[:4]:
            for week_offset in range(8):
                db.add(Timesheet(
                    employee_id=emp.id, project_id=p1.id,
                    hours=40 if emp.role != "Project Manager" else 35,
                    date=date.today() - timedelta(weeks=8 - week_offset),
                ))

        # ---------- Project 2: Hospital Expansion (HEALTHY) ----------
        p2 = Project(
            name="Hospital Expansion Wing B",
            description="New 120-bed wing for regional hospital.",
            budget=8_500_000, revenue=10_200_000,
            start_date=date.today() - timedelta(days=90),
            end_date=date.today() + timedelta(days=270),
            status="IN_PROGRESS",
        )
        db.add(p2); db.flush()
        for cat, amt, desc, offset in [
            ("labor", 1_200_000, "Construction labor", -60),
            ("material", 800_000, "Steel and concrete", -45),
            ("equipment", 250_000, "Heavy equipment", -30),
        ]:
            db.add(ProjectCost(project_id=p2.id, category=cat, amount=amt,
                               description=desc, date=date.today() + timedelta(days=offset)))
        for name, status, pct, offset in [
            ("Foundation", "DONE", 100.0, -45),
            ("Structural frame", "IN_PROGRESS", 55.0, 30),
            ("MEP installation", "TODO", 0.0, 120),
            ("Interior fit-out", "TODO", 0.0, 200),
        ]:
            db.add(ProjectTask(project_id=p2.id, name=name, status=status,
                               completion_pct=pct, due_date=date.today() + timedelta(days=offset)))

        # ---------- Project 3: Warehouse Delta (OVER BUDGET) ----------
        p3 = Project(
            name="Logistics Warehouse Delta",
            description="Automated distribution center.",
            budget=1_800_000, revenue=2_100_000,
            start_date=date.today() - timedelta(days=200),
            end_date=date.today() - timedelta(days=10),
            status="AT_RISK",
        )
        db.add(p3); db.flush()
        for cat, amt, desc, offset in [
            ("labor", 780_000, "Labor", -180),
            ("material", 620_000, "Materials", -140),
            ("equipment", 340_000, "Automation equipment", -100),
            ("overhead", 180_000, "Overruns and rework", -40),
        ]:
            db.add(ProjectCost(project_id=p3.id, category=cat, amount=amt,
                               description=desc, date=date.today() + timedelta(days=offset)))
        for name, status, pct, offset in [
            ("Foundation", "DONE", 100.0, -150),
            ("Structure", "DONE", 100.0, -90),
            ("Automation install", "BLOCKED", 40.0, 20),
            ("Commissioning", "TODO", 0.0, 40),
        ]:
            db.add(ProjectTask(project_id=p3.id, name=name, status=status,
                               completion_pct=pct, due_date=date.today() + timedelta(days=offset)))

        # ---------- Project 4: Office Tower (PLANNING) ----------
        p4 = Project(
            name="Downtown Office Tower",
            description="Class-A 20-story office building.",
            budget=25_000_000, revenue=32_000_000,
            start_date=date.today() + timedelta(days=30),
            end_date=date.today() + timedelta(days=730),
            status="PLANNING",
        )
        db.add(p4)

        db.commit()
        print("✅ Database seeded successfully with 4 projects.")
    except Exception as e:
        db.rollback()
        print(f"❌ Seed error: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()