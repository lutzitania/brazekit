"""Tests for brazekit.client — BrazeClient initialization, auth, context manager."""

from __future__ import annotations

import json

import httpx
import pytest

from brazekit.client import BrazeClient
from brazekit.config import BrazeConfig, Instance
from brazekit.endpoints.user_data import UserDataEndpoint
from brazekit.endpoints.messaging import MessagingEndpoint
from brazekit.endpoints.export import ExportEndpoint
from brazekit.batch import BatchProcessor

from tests.conftest import make_mock_transport


class TestBrazeClientInit:
    """Test BrazeClient initialization."""

    def test_creates_with_config(self) -> None:
        config = BrazeConfig(api_key="test-key", instance=Instance.US_01)
        client = BrazeClient(config)
        assert client._config is config
        client.close()

    def test_auth_header_set(self) -> None:
        """The internal httpx client should have the Bearer auth header."""
        config = BrazeConfig(api_key="my-secret-key", instance=Instance.US_01)
        client = BrazeClient(config)
        assert client._http.headers["Authorization"] == "Bearer my-secret-key"
        client.close()

    def test_content_type_header_set(self) -> None:
        config = BrazeConfig(api_key="key", instance=Instance.US_01)
        client = BrazeClient(config)
        assert client._http.headers["Content-Type"] == "application/json"
        client.close()

    def test_timeout_configured(self) -> None:
        config = BrazeConfig(api_key="key", instance=Instance.US_01, timeout=15.0)
        client = BrazeClient(config)
        assert client._http.timeout.read == 15.0
        client.close()


class TestBrazeClientEndpoints:
    """Test that endpoint properties return correct types."""

    def test_users_property(self, braze_client: BrazeClient) -> None:
        assert isinstance(braze_client.users, UserDataEndpoint)

    def test_messaging_property(self, braze_client: BrazeClient) -> None:
        assert isinstance(braze_client.messaging, MessagingEndpoint)

    def test_export_property(self, braze_client: BrazeClient) -> None:
        assert isinstance(braze_client.export, ExportEndpoint)

    def test_endpoints_are_cached(self, braze_client: BrazeClient) -> None:
        """Accessing the property twice should return the same object."""
        assert braze_client.users is braze_client.users
        assert braze_client.messaging is braze_client.messaging
        assert braze_client.export is braze_client.export

    def test_batch_returns_batch_processor(self, braze_client: BrazeClient) -> None:
        bp = braze_client.batch()
        assert isinstance(bp, BatchProcessor)

    def test_batch_custom_size(self, braze_client: BrazeClient) -> None:
        bp = braze_client.batch(max_batch_size=50)
        assert bp._max_batch_size == 50


class TestBrazeClientContextManager:
    """Test context manager behavior."""

    def test_context_manager_returns_client(self) -> None:
        config = BrazeConfig(api_key="key", instance=Instance.US_01)
        with BrazeClient(config) as client:
            assert isinstance(client, BrazeClient)

    def test_context_manager_closes_http_client(self) -> None:
        config = BrazeConfig(api_key="key", instance=Instance.US_01)
        with BrazeClient(config) as client:
            http = client._http
        assert http.is_closed


class TestBrazeClientRequests:
    """Test that the client sends correct HTTP requests."""

    def test_auth_header_sent_in_requests(self) -> None:
        """Verify auth header is present in outgoing requests."""
        captured_requests: list[httpx.Request] = []

        def handler(request: httpx.Request) -> httpx.Response:
            captured_requests.append(request)
            return httpx.Response(
                200,
                json={
                    "message": "success",
                    "attributes_processed": 0,
                    "events_processed": 0,
                    "purchases_processed": 0,
                },
                headers={"Content-Type": "application/json"},
            )

        config = BrazeConfig(api_key="secret-key-789", base_url="https://fake.braze.com")
        client = BrazeClient(config)
        client._http.close()
        client._http = httpx.Client(
            headers={
                "Authorization": f"Bearer {config.api_key}",
                "Content-Type": "application/json",
            },
            transport=httpx.MockTransport(handler),
        )

        from brazekit.models.user_data import UserAttributes

        client.users.track(attributes=[UserAttributes(external_id="u1")])

        assert len(captured_requests) == 1
        assert captured_requests[0].headers["Authorization"] == "Bearer secret-key-789"
        client.close()

    def test_post_request_sends_json_body(self) -> None:
        """Verify POST requests include JSON body."""
        captured_requests: list[httpx.Request] = []

        def handler(request: httpx.Request) -> httpx.Response:
            captured_requests.append(request)
            return httpx.Response(
                200,
                json={
                    "message": "success",
                    "attributes_processed": 1,
                    "events_processed": 0,
                    "purchases_processed": 0,
                },
                headers={"Content-Type": "application/json"},
            )

        config = BrazeConfig(api_key="key", base_url="https://fake.braze.com")
        client = BrazeClient(config)
        client._http.close()
        client._http = httpx.Client(
            headers={
                "Authorization": f"Bearer {config.api_key}",
                "Content-Type": "application/json",
            },
            transport=httpx.MockTransport(handler),
        )

        from brazekit.models.user_data import UserAttributes

        client.users.track(attributes=[UserAttributes(external_id="user-1", email="a@b.com")])

        body = json.loads(captured_requests[0].content)
        assert "attributes" in body
        assert body["attributes"][0]["external_id"] == "user-1"
        client.close()
