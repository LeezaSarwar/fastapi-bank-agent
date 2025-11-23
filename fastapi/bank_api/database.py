# database.py
from sqlmodel import SQLModel, Field, Session, create_engine, select
from typing import Optional

DATABASE_URL = "sqlite:///./bank.db"
engine = create_engine(DATABASE_URL, echo=False)


class User(SQLModel, table=True):
    name: str = Field(primary_key=True)
    pin_number: str = Field()
    bank_balance: float = Field(default=1000.0)


def init_db():
    SQLModel.metadata.create_all(engine)


def get_user(name: str) -> Optional[User]:
    with Session(engine) as session:
        return session.exec(select(User).where(User.name == name)).first()


def create_user(name: str, pin: str, balance: float = 1000.0):
    user = User(name=name, pin_number=pin, bank_balance=balance)
    with Session(engine) as session:
        session.add(user)
        session.commit()
        session.refresh(user)
    return user