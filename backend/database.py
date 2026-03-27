from sqlalchemy import create_engine, Column, String, Integer, Boolean, DateTime, Text, JSON, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
from config import DATABASE_URL

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, default="")
    gmail_connected = Column(Boolean, default=False)
    gmail_token_encrypted = Column(Text, nullable=True)  # Encrypted JSON token
    created_at = Column(DateTime, default=datetime.utcnow)

    emails = relationship("Email", back_populates="user")
    applications = relationship("Application", back_populates="user")
    resume_sessions = relationship("ResumeSession", back_populates="user")


class Email(Base):
    __tablename__ = "emails"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    message_id = Column(String, index=True)
    thread_id = Column(String)
    sender = Column(String)
    subject = Column(String)
    date = Column(DateTime)
    body_text = Column(Text)
    processed = Column(Boolean, default=False)
    classified_stage = Column(String, nullable=True)
    classification_result = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="emails")


class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    company = Column(String, index=True)
    role = Column(String)
    current_stage = Column(String, default="Applied")
    last_updated = Column(DateTime, default=datetime.utcnow)
    notes = Column(Text, default="")
    next_action = Column(String, default="")
    source_message_id = Column(String, nullable=True)
    status_history = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="applications")


class ResumeSession(Base):
    __tablename__ = "resume_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    uploaded_resume_text = Column(Text)
    job_description = Column(Text)
    revision_output = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="resume_sessions")


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
