from __future__ import annotations

import uuid
from datetime import datetime, timezone

from brazekit.models.common import UserAlias
from brazekit.models.user_data import Event, Purchase, UserAliasEntry, UserAttributes

__all__ = [
    "make_user_attributes",
    "make_event",
    "make_purchase",
    "make_user_alias",
    "make_user_alias_entry",
]


def make_user_attributes(
    external_id: str | None = None,
    email: str | None = None,
    **kwargs: object,
) -> UserAttributes:
    """Create a UserAttributes instance with sensible defaults."""
    if external_id is None:
        external_id = f"test-user-{uuid.uuid4().hex[:8]}"
    if email is None:
        email = f"{external_id}@example.com"
    return UserAttributes(external_id=external_id, email=email, **kwargs)  # type: ignore[arg-type]


def make_event(
    external_id: str | None = None,
    name: str = "test_event",
    time: datetime | None = None,
    properties: dict | None = None,
    **kwargs: object,
) -> Event:
    """Create an Event instance with sensible defaults."""
    if external_id is None:
        external_id = f"test-user-{uuid.uuid4().hex[:8]}"
    if time is None:
        time = datetime.now(timezone.utc)
    return Event(
        external_id=external_id,
        name=name,
        time=time,
        properties=properties or {},
        **kwargs,  # type: ignore[arg-type]
    )


def make_purchase(
    external_id: str | None = None,
    product_id: str = "test_product",
    price: float = 9.99,
    currency: str = "USD",
    time: datetime | None = None,
    properties: dict | None = None,
    **kwargs: object,
) -> Purchase:
    """Create a Purchase instance with sensible defaults."""
    if external_id is None:
        external_id = f"test-user-{uuid.uuid4().hex[:8]}"
    if time is None:
        time = datetime.now(timezone.utc)
    return Purchase(
        external_id=external_id,
        product_id=product_id,
        price=price,
        currency=currency,
        time=time,
        properties=properties or {},
        **kwargs,  # type: ignore[arg-type]
    )


def make_user_alias(
    alias_name: str | None = None,
    alias_label: str = "default",
) -> UserAlias:
    """Create a UserAlias instance with sensible defaults."""
    if alias_name is None:
        alias_name = f"alias-{uuid.uuid4().hex[:8]}"
    return UserAlias(alias_name=alias_name, alias_label=alias_label)


def make_user_alias_entry(
    external_id: str | None = None,
    alias_name: str | None = None,
    alias_label: str = "default",
) -> UserAliasEntry:
    """Create a UserAliasEntry for /users/alias/new."""
    if external_id is None:
        external_id = f"test-user-{uuid.uuid4().hex[:8]}"
    if alias_name is None:
        alias_name = f"alias-{uuid.uuid4().hex[:8]}"
    return UserAliasEntry(
        external_id=external_id,
        alias_name=alias_name,
        alias_label=alias_label,
    )
