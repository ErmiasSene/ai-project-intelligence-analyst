"""SQLAlchemy ORM models — MySQL-compatible."""
from sqlalchemy import (
    Column, Integer, String, Float, Date, DateTime, Text, ForeignKey, Numeric
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.database import Base


# NOTE: Using plain String columns for status fields instead of SQLAlchemy Enum.
# MySQL's native ENUM is rigid (requires ALTER TABLE to add values), and
# SQLAlchemy's Enum emulation can be flaky across migrations. String + validation
# is the pragmatic choice for a SaaS that may evolve its status taxonomy.

class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False, index=True)
    description = Column(Text)
    budget = Column(Numeric(15, 2), nullable=False, default=0.0)
    revenue = Column(Numeric(15, 2), nullable=False, default=0.0)
    start_date = Column(Date)
    end_date = Column(Date)
    status = Column(String(30), default="PLANNING", index=True)  # PLANNING|IN_PROGRESS|ON_HOLD|COMPLETED|AT_RISK
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    costs = relationship("ProjectCost", back_populates="project", cascade="all, delete-orphan")
    tasks = relationship("ProjectTask", back_populates="project", cascade="all, delete-orphan")
    timesheets = relationship("Timesheet", back_populates="project", cascade="all, delete-orphan")


class ProjectCost(Base):
    __tablename__ = "project_costs"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    category = Column(String(100), nullable=False, index=True)  # labor|material|equipment|overhead
    amount = Column(Numeric(15, 2), nullable=False)
    description = Column(Text)
    date = Column(Date, nullable=False)

    project = relationship("Project", back_populates="costs")


class ProjectTask(Base):
    __tablename__ = "project_tasks"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(200), nullable=False)
    status = Column(String(50), default="TODO")  # TODO|IN_PROGRESS|DONE|BLOCKED
    due_date = Column(Date)
    completion_pct = Column(Numeric(5, 2), default=0.0)

    project = relationship("Project", back_populates="tasks")


class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    role = Column(String(100), nullable=False)
    hourly_rate = Column(Numeric(10, 2), nullable=False)
    department = Column(String(100), index=True)

    timesheets = relationship("Timesheet", back_populates="employee", cascade="all, delete-orphan")


class Timesheet(Base):
    __tablename__ = "timesheets"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    hours = Column(Numeric(6, 2), nullable=False)
    date = Column(Date, nullable=False)

    employee = relationship("Employee", back_populates="timesheets")
    project = relationship("Project", back_populates="timesheets")