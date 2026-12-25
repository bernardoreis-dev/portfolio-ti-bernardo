"""Cliente HTTP mínimo e injetável para testes de contrato de APIs REST.

Somente biblioteca padrão. O transporte é injetável: em produção/manual pode
ser o transporte urllib; nos testes unitários é um mock em memória, portanto
nenhum teste unitário depende de rede.
"""

from __future__ import annotations

import json
import math
import socket
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Any, Callable, Mapping, Optional
from urllib.parse import urljoin


class ApiError(Exception):
    """Erro base do cliente."""


class ApiTimeoutError(ApiError):
    """A requisição excedeu o timeout configurado."""


class ApiConnectionError(ApiError):
    """Falha de conexão/DNS/transporte antes de receber uma resposta HTTP."""


class InvalidJsonError(ApiError):
    """O corpo da resposta não é JSON válido."""


def _reject_non_finite_constant(value: str) -> Any:
    # O json do Python aceita NaN/Infinity por padrão, mas eles não são
    # JSON válido (RFC 8259) e quebram consumidores estritos.
    raise InvalidJsonError(f"Constante JSON não permitida: {value}")


def _parse_finite_float(value: str) -> float:
    number = float(value)
    if not math.isfinite(number):
        raise InvalidJsonError(f"Número JSON não finito: {value}")
    return number


# Limite defensivo para inteiros JSON. APIs REST normais usam IDs/contadores
# muito menores; 1.000 dígitos já é folga ampla e evita depender do limite
# interno de conversão do Python (que vazaria ValueError) ou gastar CPU/memória
# com um inteiro arbitrariamente gigante vindo da rede.
MAX_JSON_INTEGER_DIGITS = 1000


def _parse_bounded_int(value: str) -> int:
    digits = value[1:] if value.startswith("-") else value
    if len(digits) > MAX_JSON_INTEGER_DIGITS:
        raise InvalidJsonError(
            "Inteiro JSON excede o limite de "
            f"{MAX_JSON_INTEGER_DIGITS} dígitos ({len(digits)} recebidos)."
        )
    return int(value)


@dataclass(frozen=True)
class ApiResponse:
    status: int
    headers: Mapping[str, str] = field(default_factory=dict)
    body: bytes = b""
    elapsed_seconds: float = 0.0

    @property
    def text(self) -> str:
        return self.body.decode("utf-8", errors="replace")

    def json(self) -> Any:
        if not self.body:
            raise InvalidJsonError("Resposta sem corpo; JSON esperado.")
        try:
            return json.loads(
                self.body.decode("utf-8"),
                parse_constant=_reject_non_finite_constant,
                parse_float=_parse_finite_float,
                parse_int=_parse_bounded_int,
            )
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise InvalidJsonError(f"Corpo não é JSON válido: {exc}") from exc

    def header(self, name: str) -> Optional[str]:
        wanted = name.lower()
        for key, value in self.headers.items():
            if key.lower() == wanted:
                return value
        return None


# Assinatura do transporte: (método, URL, headers, corpo JSON, timeout) -> resposta
Transport = Callable[[str, str, Mapping[str, str], Optional[Any], float], ApiResponse]


class UrllibTransport:
    """Transporte real usando urllib (uso manual/smoke test, não unitário)."""

    def __call__(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        json_body: Optional[Any],
        timeout: float,
    ) -> ApiResponse:
        data = None
        final_headers = dict(headers)
        if json_body is not None:
            data = json.dumps(json_body).encode("utf-8")
            final_headers.setdefault("Content-Type", "application/json")
        request = urllib.request.Request(
            url, data=data, headers=final_headers, method=method
        )
        started = time.perf_counter()
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return ApiResponse(
                    status=response.status,
                    headers=dict(response.headers.items()),
                    body=response.read(),
                    elapsed_seconds=time.perf_counter() - started,
                )
        except urllib.error.HTTPError as exc:
            # 4xx/5xx são respostas válidas para teste de contrato: não viram exceção.
            return ApiResponse(
                status=exc.code,
                headers=dict(exc.headers.items()) if exc.headers else {},
                body=exc.read(),
                elapsed_seconds=time.perf_counter() - started,
            )
        except (TimeoutError, socket.timeout) as exc:
            raise ApiTimeoutError(f"Timeout após {timeout}s em {method} {url}") from exc
        except urllib.error.URLError as exc:
            if isinstance(exc.reason, (TimeoutError, socket.timeout)):
                raise ApiTimeoutError(
                    f"Timeout após {timeout}s em {method} {url}"
                ) from exc
            raise ApiConnectionError(f"Falha de conexão em {method} {url}: {exc.reason}") from exc


class ApiClient:
    """Cliente REST pequeno, com timeout e headers padrão configuráveis."""

    def __init__(
        self,
        base_url: str,
        transport: Optional[Transport] = None,
        timeout: float = 5.0,
        default_headers: Optional[Mapping[str, str]] = None,
    ) -> None:
        if timeout <= 0:
            raise ValueError("timeout deve ser positivo")
        self.base_url = base_url.rstrip("/") + "/"
        self.transport: Transport = transport or UrllibTransport()
        self.timeout = timeout
        self.default_headers = {
            "Accept": "application/json",
            "User-Agent": "bernardo-qa-api-contract/1.0",
            **dict(default_headers or {}),
        }

    def request(
        self,
        method: str,
        path: str,
        *,
        json_body: Optional[Any] = None,
        headers: Optional[Mapping[str, str]] = None,
        timeout: Optional[float] = None,
    ) -> ApiResponse:
        method = method.upper()
        if method not in {"GET", "POST", "PUT", "PATCH", "DELETE"}:
            raise ValueError(f"Método HTTP não suportado: {method}")
        url = urljoin(self.base_url, path.lstrip("/"))
        merged_headers = {**self.default_headers, **dict(headers or {})}
        effective_timeout = self.timeout if timeout is None else timeout
        if effective_timeout <= 0:
            raise ValueError("timeout deve ser positivo")
        try:
            return self.transport(
                method, url, merged_headers, json_body, effective_timeout
            )
        except (TimeoutError, socket.timeout) as exc:
            # Mocks e transportes alternativos podem levantar o timeout "cru".
            raise ApiTimeoutError(
                f"Timeout após {effective_timeout}s em {method} {url}"
            ) from exc

    def get(self, path: str, **kwargs: Any) -> ApiResponse:
        return self.request("GET", path, **kwargs)

    def post(self, path: str, json_body: Any, **kwargs: Any) -> ApiResponse:
        return self.request("POST", path, json_body=json_body, **kwargs)

    def put(self, path: str, json_body: Any, **kwargs: Any) -> ApiResponse:
        return self.request("PUT", path, json_body=json_body, **kwargs)

    def delete(self, path: str, **kwargs: Any) -> ApiResponse:
        return self.request("DELETE", path, **kwargs)
