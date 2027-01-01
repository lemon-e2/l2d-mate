from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from settings import settings

# PostgreSQL과 연결하는 엔진
engine = create_engine(settings.SQLALCHEMY_DATABASE_URL)

# SQLAlchemy 모델들이 상속받는 기본 클래스
class Base(DeclarativeBase):
    pass

# DB 작업을 할 때 사용할 세션을 만드는 도구
SessionLocal = sessionmaker(bind=engine)
