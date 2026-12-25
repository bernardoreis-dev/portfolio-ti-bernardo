"""Validadores reutilizáveis de contrato: status, schema, tipos e regras.

Cada validador levanta ContractError com mensagem legível (útil em relatório
de defeito) em vez de um assert genérico sem contexto.
"""

from __future__ import annotations

import re
from typing import Any, Iterable, Mapping, Union

from .client import ApiResponse

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]{2,}$")
# Sinais comuns de vazamento interno em corpo de erro 5xx.
INTERNAL_LEAK_MARKERS = ("traceback", "stack trace", "exception in thread", "at java.", "file \"")


class ContractError(AssertionError):
    """Violação de contrato detectada por um validador."""


def assert_status(response: ApiResponse, expected: int) -> None:
    if response.status != expected:
        raise ContractError(
            f"Status esperado {expected}, recebido {response.status}. "
            f"Corpo: {response.text[:300]!r}"
        )


def assert_status_in(response: ApiResponse, expected: Iterable[int]) -> None:
    allowed = tuple(expected)
    if response.status not in allowed:
        raise ContractError(
            f"Status esperado um de {allowed}, recebido {response.status}."
        )


def assert_content_type_json(response: ApiResponse) -> None:
    content_type = (response.header("Content-Type") or "").lower()
    if "application/json" not in content_type:
        raise ContractError(
            f"Content-Type esperado contendo application/json, recebido {content_type!r}."
        )


def assert_response_time(response: ApiResponse, max_seconds: float) -> None:
    if response.elapsed_seconds > max_seconds:
        raise ContractError(
            f"Tempo de resposta {response.elapsed_seconds:.3f}s acima do limite "
            f"de {max_seconds:.3f}s."
        )


def require_fields(payload: Any, fields: Iterable[str], *, context: str = "payload") -> None:
    if not isinstance(payload, dict):
        raise ContractError(f"{context}: esperado objeto JSON, recebido {type(payload).__name__}.")
    missing = [name for name in fields if name not in payload]
    if missing:
        raise ContractError(f"{context}: campos obrigatórios ausentes: {', '.join(missing)}.")


def _type_name(expected: Any) -> str:
    if isinstance(expected, tuple):
        return " ou ".join(item.__name__ for item in expected)
    return expected.__name__


def assert_field_types(
    payload: Any,
    schema: Mapping[str, Union[type, tuple, Mapping[str, Any]]],
    *,
    context: str = "payload",
) -> None:
    """Valida tipos por campo; schema aninhado valida objetos internos.

    Exemplo:
        assert_field_types(user, {"id": int, "email": str,
                                  "address": {"city": str, "zipcode": str}})
    Observação: bool não é aceito como int (em Python bool é subclasse de int,
    mas em contrato JSON true != 1).
    """
    require_fields(payload, schema.keys(), context=context)
    for field_name, expected in schema.items():
        value = payload[field_name]
        path = f"{context}.{field_name}"
        if isinstance(expected, Mapping):
            assert_field_types(value, expected, context=path)
            continue
        expected_types = expected if isinstance(expected, tuple) else (expected,)
        if isinstance(value, bool) and int in expected_types and bool not in expected_types:
            raise ContractError(f"{path}: esperado int, recebido bool ({value!r}).")
        if not isinstance(value, expected_types):
            raise ContractError(
                f"{path}: esperado {_type_name(expected)}, "
                f"recebido {type(value).__name__} ({value!r})."
            )


def assert_non_empty_string(payload: Mapping[str, Any], field_name: str, *, context: str = "payload") -> None:
    value = payload.get(field_name)
    if not isinstance(value, str) or not value.strip():
        raise ContractError(f"{context}.{field_name}: esperado texto não vazio, recebido {value!r}.")


def assert_email(value: Any, *, context: str = "email") -> None:
    if not isinstance(value, str) or not EMAIL_RE.match(value):
        raise ContractError(f"{context}: e-mail inválido: {value!r}.")


def assert_no_internal_leak(response: ApiResponse) -> None:
    body = response.text.lower()
    leaked = [marker for marker in INTERNAL_LEAK_MARKERS if marker in body]
    if leaked:
        raise ContractError(
            f"Corpo de erro expõe detalhe interno ({', '.join(leaked)}); "
            "esperado mensagem genérica padronizada."
        )


POST_SCHEMA = {"userId": int, "id": int, "title": str, "body": str}
USER_SCHEMA = {
    "id": int,
    "name": str,
    "username": str,
    "email": str,
    "address": {"street": str, "city": str, "zipcode": str},
    "phone": str,
    "website": str,
}


def validate_post(payload: Any, *, expected_id: int | None = None) -> None:
    assert_field_types(payload, POST_SCHEMA, context="post")
    assert_non_empty_string(payload, "title", context="post")
    assert_non_empty_string(payload, "body", context="post")
    if expected_id is not None and payload["id"] != expected_id:
        raise ContractError(f"post.id: esperado {expected_id}, recebido {payload['id']}.")


def validate_user(payload: Any, *, expected_id: int | None = None) -> None:
    assert_field_types(payload, USER_SCHEMA, context="user")
    assert_non_empty_string(payload, "name", context="user")
    assert_email(payload["email"], context="user.email")
    if expected_id is not None and payload["id"] != expected_id:
        raise ContractError(f"user.id: esperado {expected_id}, recebido {payload['id']}.")


def validate_post_list(payload: Any, *, min_items: int = 1) -> None:
    if not isinstance(payload, list):
        raise ContractError(f"posts: esperado lista JSON, recebido {type(payload).__name__}.")
    if len(payload) < min_items:
        raise ContractError(f"posts: esperado ao menos {min_items} item(ns), recebido {len(payload)}.")
    for index, item in enumerate(payload):
        try:
            validate_post(item)
        except ContractError as exc:
            raise ContractError(f"posts[{index}]: {exc}") from exc
