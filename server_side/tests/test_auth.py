from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4
import jwt
import pytest
from fastapi import Depends, FastAPI, status
from fastapi.testclient import TestClient

from server_side.auth import (
    ALGORITHM,
    SECRET_KEY,
    create_access_token,
    get_current_user_id,
    hash_password,
    verify_password,
)


def test_password_hashing():
    plain_password = "mysecurepassword123"
    hashed = hash_password(plain_password)

    assert hashed != plain_password

    assert isinstance(hashed, str)
    
    assert verify_password(plain_password, hashed) is True
    
    assert verify_password("wrongpassword", hashed) is False


def test_create_access_token():
    user_id = uuid4()
    token = create_access_token(user_id)
    
    assert isinstance(token, str)
    
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    assert payload["sub"] == str(user_id)

    assert "exp" in payload