import asyncio
from uuid import uuid4

import pytest
from fastapi import HTTPException

from main import update_current_user


def test_username_update_too_long():
    #Test a username that exceeds the 30-character limit
    long_username = "a" * 31

    with pytest.raises(HTTPException) as error:
        asyncio.run(update_current_user(long_username, uuid4()))

    assert error.value.status_code == 422