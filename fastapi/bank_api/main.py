# main.py
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from sqlmodel import Session
from database import init_db, get_user, create_user, User, engine

app = FastAPI(title="Bank API with GEMINI-CLI")


class AuthRequest(BaseModel):
    name: str
    pin_number: str


class TransferRequest(BaseModel):
    name: str
    pin_number: str
    recipients_name: str
    amount: float


def authenticate_user(payload: AuthRequest) -> User:
    user = get_user(payload.name)
    if not user:
        # Auto-create on first login
        user = create_user(payload.name, payload.pin_number)
    elif user.pin_number != payload.pin_number:
        raise HTTPException(status_code=401, detail="Invalid PIN")
    return user


# ============ 1. /auth ============
@app.post("/auth")
def auth(payload: AuthRequest):
    user = authenticate_user(payload)
    return {
        "message": "Authenticated",
        "name": user.name,
        "bank_balance": user.bank_balance
    }


# ============ 3. /bank-transfer ============
@app.post("/bank-transfer")
def bank_transfer(transfer: TransferRequest):
    sender = authenticate_user(AuthRequest(name=transfer.name, pin_number=transfer.pin_number))

    if transfer.amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be > 0")

    if sender.bank_balance < transfer.amount:
        raise HTTPException(status_code=400, detail="Insufficient funds")

    receiver = get_user(transfer.recipients_name)
    if not receiver:
        receiver = create_user(transfer.recipients_name, pin_number="0000", balance=0.0)

    # Atomic update
    with Session(engine) as session:
        sender.bank_balance -= transfer.amount
        receiver.bank_balance += transfer.amount
        session.add(sender)
        session.add(receiver)
        session.commit()
        session.refresh(sender)
        session.refresh(receiver)

    return {
        "message": "Transfer successful",
        "from": sender.name,
        "to": receiver.name,
        "amount": transfer.amount,
        "sender_new_balance": sender.bank_balance,
        "receiver_new_balance": receiver.bank_balance
    }


# ============ Startup ============
@app.on_event("startup")
def on_startup():
    init_db()