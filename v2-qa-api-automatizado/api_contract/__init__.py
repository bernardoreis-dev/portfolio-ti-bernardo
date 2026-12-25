"""Suíte de testes de contrato de API REST — Bernardo da Costa Reis.

Projeto de estudo/portfólio: mocks em memória e API pública de estudos.
Não representa teste em sistema produtivo nem experiência profissional formal.
"""

from .client import (
    ApiClient,
    ApiConnectionError,
    ApiError,
    ApiResponse,
    ApiTimeoutError,
    InvalidJsonError,
    UrllibTransport,
)
from .mocks import MockTransport, json_response, raw_response
from .validators import ContractError

__all__ = [
    "ApiClient",
    "ApiConnectionError",
    "ApiError",
    "ApiResponse",
    "ApiTimeoutError",
    "ContractError",
    "InvalidJsonError",
    "MockTransport",
    "UrllibTransport",
    "json_response",
    "raw_response",
]
