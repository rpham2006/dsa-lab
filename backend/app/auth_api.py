"""Accounts: register, log in, log out, and who am I."""

import re
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from . import security
from .db import get_db, utcnow
from .models import AuthSession, User

router = APIRouter(prefix="/api/auth")
COOKIE = "session"
EMAIL = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
MIN_PASSWORD, MAX_PASSWORD = 10, 128


class Credentials(BaseModel):
    email: str
    password: str


def client_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


def clean_email(email: str) -> str:
    email = email.strip().lower()
    if len(email) > 254 or not EMAIL.fullmatch(email):
        raise HTTPException(422, "Enter a valid email address.")
    return email


def start_session(response: Response, request: Request, db: Session, user: User) -> None:
    settings = request.app.state.settings
    token = security.new_token()
    db.execute(delete(AuthSession).where(AuthSession.user_id == user.id, AuthSession.expires_at < utcnow()))
    db.add(AuthSession(user_id=user.id, token_hash=security.hash_token(token),
                       expires_at=utcnow() + timedelta(days=settings.session_days)))
    db.commit()
    response.set_cookie(COOKIE, token, max_age=settings.session_days * 86400, httponly=True,
                        samesite="lax", secure=settings.cookie_secure, path="/")


def current_user(request: Request, db: Session = Depends(get_db)) -> User | None:
    token = request.cookies.get(COOKIE)
    if not token:
        return None
    session = db.scalar(select(AuthSession).where(AuthSession.token_hash == security.hash_token(token)))
    if session is None:
        return None
    if session.expires_at < utcnow():
        db.delete(session)
        db.commit()
        return None
    return db.get(User, session.user_id)


def require_user(user: User | None = Depends(current_user)) -> User:
    """Progress routes use this. The user always comes from the cookie, never from the request body."""
    if user is None:
        raise HTTPException(401, "Please log in.")
    return user


@router.post("/register", status_code=201)
def register(body: Credentials, request: Request, response: Response, db: Session = Depends(get_db)):
    ip = client_ip(request)
    limiter = request.app.state.register_limiter
    if limiter.blocked(ip):
        raise HTTPException(429, "Too many sign-ups from this address. Try again later.")
    email = clean_email(body.email)
    if not MIN_PASSWORD <= len(body.password) <= MAX_PASSWORD:
        raise HTTPException(422, f"Use a password of {MIN_PASSWORD} to {MAX_PASSWORD} characters.")
    limiter.record(ip)
    user = User(email=email, password_hash=security.hash_password(body.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "An account with that email already exists.") from None
    start_session(response, request, db, user)
    return {"user": {"email": user.email}}


@router.post("/login")
def login(body: Credentials, request: Request, response: Response, db: Session = Depends(get_db)):
    ip, email = client_ip(request), body.email.strip().lower()
    per_account, per_address = request.app.state.login_limiter, request.app.state.login_ip_limiter
    account_key = f"{ip}|{email}"
    if per_account.blocked(account_key) or per_address.blocked(ip):
        raise HTTPException(429, "Too many failed log-ins. Wait a few minutes and try again.")
    user = db.scalar(select(User).where(User.email == email))
    # Always hash-check something, so the answer takes the same time whether or not the email exists.
    ok = security.verify_password(user.password_hash if user else security.DUMMY_HASH, body.password)
    if user is None or not ok:
        per_account.record(account_key)
        per_address.record(ip)
        raise HTTPException(401, "Wrong email or password.")
    per_account.reset(account_key)
    start_session(response, request, db, user)
    return {"user": {"email": user.email}}


@router.post("/logout", status_code=204)
def logout(request: Request, response: Response, db: Session = Depends(get_db)) -> None:
    token = request.cookies.get(COOKIE)
    if token:
        db.execute(delete(AuthSession).where(AuthSession.token_hash == security.hash_token(token)))
        db.commit()
    response.delete_cookie(COOKIE, path="/")


@router.get("/me")
def me(user: User | None = Depends(current_user)):
    return {"user": {"email": user.email} if user else None}
