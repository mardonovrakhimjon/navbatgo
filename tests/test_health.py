import asyncio

from fastapi.testclient import TestClient
from starlette.requests import Request

from app.core.exceptions import BusinessError
from app.main import app, business_error_handler
from app.schemas.common import ErrorResponse, Page


def test_health_check() -> None:
    """/health endpointi 200 OK va {"status": "ok"} qaytarishini tekshiradi."""
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_docs_and_openapi_available() -> None:
    """/docs va /openapi.json endpointlari ochilishini tekshiradi."""
    client = TestClient(app)
    assert client.get("/docs").status_code == 200
    openapi = client.get("/openapi.json")
    assert openapi.status_code == 200
    assert "/health" in openapi.json()["paths"]


def test_page_and_error_schemas() -> None:
    """Umumiy Page[T] va ErrorResponse sxemalarini tekshiradi."""
    page = Page[int](items=[1, 2], total=2, page=1, size=20, pages=1)
    assert page.items == [1, 2]
    assert page.total == 2

    err = ErrorResponse(detail="Xatolik", code="test_error")
    assert err.model_dump() == {"detail": "Xatolik", "code": "test_error"}


def test_business_error_handler() -> None:
    """BusinessError handleri yagona JSON format qaytarishini tekshiradi."""
    exc = BusinessError(code="slot_not_available", message="Bu vaqt band.", status_code=409)
    scope = {"type": "http", "method": "GET", "path": "/"}
    response = asyncio.run(business_error_handler(Request(scope), exc))
    assert response.status_code == 409
    assert response.body == b'{"detail":"Bu vaqt band.","code":"slot_not_available"}'
