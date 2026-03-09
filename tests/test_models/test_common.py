"""Tests for brazekit.models.common — BrazeResponse, ErrorDetail, Identifier."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from brazekit.models.common import BrazeResponse, ErrorDetail, Identifier, UserAlias


class TestErrorDetail:
    """Tests for ErrorDetail model."""

    def test_defaults(self) -> None:
        err = ErrorDetail()
        assert err.type is None
        assert err.input_array is None
        assert err.index is None
        assert err.message == ""

    def test_with_all_fields(self) -> None:
        err = ErrorDetail(
            type="invalid_field",
            input_array="attributes",
            index=3,
            message="Field 'email' is invalid",
        )
        assert err.type == "invalid_field"
        assert err.input_array == "attributes"
        assert err.index == 3
        assert err.message == "Field 'email' is invalid"

    def test_partial_fields(self) -> None:
        err = ErrorDetail(message="Something went wrong")
        assert err.message == "Something went wrong"
        assert err.type is None


class TestBrazeResponse:
    """Tests for BrazeResponse model."""

    def test_success_response(self) -> None:
        resp = BrazeResponse(message="success")
        assert resp.ok is True
        assert resp.errors == []

    def test_error_response(self) -> None:
        resp = BrazeResponse(message="error")
        assert resp.ok is False

    def test_with_errors(self) -> None:
        resp = BrazeResponse(
            message="error",
            errors=[ErrorDetail(message="bad request")],
        )
        assert resp.ok is False
        assert len(resp.errors) == 1
        assert resp.errors[0].message == "bad request"

    def test_extra_fields_allowed(self) -> None:
        resp = BrazeResponse.model_validate(
            {"message": "success", "some_extra": "data"}
        )
        assert resp.ok is True

    def test_empty_message_is_not_ok(self) -> None:
        resp = BrazeResponse()
        assert resp.ok is False

    def test_from_dict(self) -> None:
        resp = BrazeResponse.model_validate(
            {
                "message": "success",
                "errors": [
                    {"type": "err_type", "message": "something failed"},
                ],
            }
        )
        assert resp.ok is True
        assert len(resp.errors) == 1
        assert resp.errors[0].type == "err_type"


class TestUserAlias:
    """Tests for UserAlias model."""

    def test_valid_alias(self) -> None:
        alias = UserAlias(alias_name="my-alias", alias_label="my-label")
        assert alias.alias_name == "my-alias"
        assert alias.alias_label == "my-label"

    def test_requires_alias_name(self) -> None:
        with pytest.raises(ValidationError):
            UserAlias(alias_label="label")  # type: ignore[call-arg]

    def test_requires_alias_label(self) -> None:
        with pytest.raises(ValidationError):
            UserAlias(alias_name="name")  # type: ignore[call-arg]


class TestIdentifier:
    """Tests for Identifier model."""

    def test_with_external_id(self) -> None:
        ident = Identifier(external_id="ext-1")
        assert ident.external_id == "ext-1"
        assert ident.braze_id is None
        assert ident.user_alias is None

    def test_with_braze_id(self) -> None:
        ident = Identifier(braze_id="brz-1")
        assert ident.braze_id == "brz-1"

    def test_with_user_alias(self) -> None:
        alias = UserAlias(alias_name="a", alias_label="l")
        ident = Identifier(user_alias=alias)
        assert ident.user_alias is not None
        assert ident.user_alias.alias_name == "a"

    def test_all_none_is_valid(self) -> None:
        """Identifier itself does not require at least one field."""
        ident = Identifier()
        assert ident.external_id is None

    def test_serialization(self) -> None:
        ident = Identifier(external_id="u1")
        data = ident.model_dump(exclude_none=True)
        assert data == {"external_id": "u1"}
