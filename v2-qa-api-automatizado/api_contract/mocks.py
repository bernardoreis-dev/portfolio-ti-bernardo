"""Mocks em memória para testar contrato sem rede, de forma determinística."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Mapping, Optional, Union
from urllib.parse import urlparse

from .client import ApiResponse

RouteResult = Union[ApiResponse, BaseException]


def json_response(
    status: int,
    payload: Any,
    *,
    elapsed_seconds: float = 0.01,
    headers: Optional[Mapping[str, str]] = None,
) -> ApiResponse:
    return ApiResponse(
        status=status,
        headers={"Content-Type": "application/json; charset=utf-8", **dict(headers or {})},
        body=json.dumps(payload).encode("utf-8"),
        elapsed_seconds=elapsed_seconds,
    )


def raw_response(
    status: int,
    body: bytes,
    *,
    content_type: str = "text/plain",
    elapsed_seconds: float = 0.01,
) -> ApiResponse:
    return ApiResponse(
        status=status,
        headers={"Content-Type": content_type},
        body=body,
        elapsed_seconds=elapsed_seconds,
    )


@dataclass
class RecordedCall:
    method: str
    url: str
    path: str
    headers: Mapping[str, str]
    json_body: Optional[Any]
    timeout: float


@dataclass
class MockTransport:
    """Transporte falso: rotas (método, caminho) -> resposta ou exceção.

    Rota não registrada responde 404 com corpo vazio, imitando o comportamento
    observado na API pública de estudos usada na v1 (Postman).
    """

    routes: dict[tuple[str, str], RouteResult] = field(default_factory=dict)
    calls: list[RecordedCall] = field(default_factory=list)

    def add(self, method: str, path: str, result: RouteResult) -> "MockTransport":
        self.routes[(method.upper(), path)] = result
        return self

    def __call__(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        json_body: Optional[Any],
        timeout: float,
    ) -> ApiResponse:
        path = urlparse(url).path
        self.calls.append(
            RecordedCall(method, url, path, dict(headers), json_body, timeout)
        )
        result = self.routes.get((method.upper(), path))
        if result is None:
            return json_response(404, {})
        if isinstance(result, BaseException):
            raise result
        return result

    @property
    def last_call(self) -> RecordedCall:
        if not self.calls:
            raise AssertionError("Nenhuma chamada registrada no mock.")
        return self.calls[-1]


# Payloads de exemplo no formato da API pública JSONPlaceholder (dados fictícios).
SAMPLE_POST = {
    "userId": 1,
    "id": 1,
    "title": "sunt aut facere repellat provident",
    "body": "quia et suscipit\nsuscipit recusandae consequuntur expedita et cum",
}

SAMPLE_USER = {
    "id": 1,
    "name": "Leanne Graham",
    "username": "Bret",
    "email": "Sincere@april.biz",
    "address": {
        "street": "Kulas Light",
        "suite": "Apt. 556",
        "city": "Gwenborough",
        "zipcode": "92998-3874",
        "geo": {"lat": "-37.3159", "lng": "81.1496"},
    },
    "phone": "1-770-736-8031 x56442",
    "website": "hildegard.org",
    "company": {"name": "Romaguera-Crona"},
}
