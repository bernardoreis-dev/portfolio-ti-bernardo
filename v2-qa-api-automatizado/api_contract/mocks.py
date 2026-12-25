"""Mocks em memória para testar contrato sem rede, de forma determinística."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Mapping, Optional, Union
from urllib.parse import parse_qsl, urlencode, urlparse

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
    query: str = ""


def _route_key(path_or_url: str) -> str:
    """Normaliza caminho + query para casar rotas do mock.

    A query faz parte da rota: ``/posts?userId=1`` e ``/posts?userId=2``
    são rotas diferentes, e rota registrada sem query não casa com uma
    requisição que traga query. A ordem dos parâmetros não importa
    (pares repetidos são preservados, só ordenados).
    """
    parsed = urlparse(path_or_url)
    path = parsed.path or "/"
    pairs = sorted(parse_qsl(parsed.query, keep_blank_values=True))
    if not pairs:
        return path
    return f"{path}?{urlencode(pairs)}"


@dataclass
class MockTransport:
    """Transporte falso: rotas (método, caminho+query) -> resposta ou exceção.

    A query string distingue rotas (ver ``_route_key``): registre o filtro
    esperado, ex. ``add("GET", "/posts?userId=1", ...)``. Rota não
    registrada responde 404 com corpo vazio, imitando o comportamento
    observado na API pública de estudos usada na v1 (Postman).
    """

    routes: dict[tuple[str, str], RouteResult] = field(default_factory=dict)
    calls: list[RecordedCall] = field(default_factory=list)

    def add(self, method: str, path: str, result: RouteResult) -> "MockTransport":
        self.routes[(method.upper(), _route_key(path))] = result
        return self

    def __call__(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        json_body: Optional[Any],
        timeout: float,
    ) -> ApiResponse:
        parsed = urlparse(url)
        self.calls.append(
            RecordedCall(
                method,
                url,
                parsed.path,
                dict(headers),
                json_body,
                timeout,
                query=parsed.query,
            )
        )
        result = self.routes.get((method.upper(), _route_key(url)))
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
