"""Smoke test MANUAL e opcional contra a API pública JSONPlaceholder.

Este script acessa a rede e NÃO faz parte da suíte unitária. Serve apenas
para conferir, quando houver internet, que os mesmos validadores usados com
mock também aceitam as respostas reais da API pública de estudos.

Uso (na raiz do projeto):
    python scripts/smoke_jsonplaceholder.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from api_contract import ApiClient  # noqa: E402
from api_contract.validators import (  # noqa: E402
    assert_status,
    validate_post,
    validate_post_list,
    validate_user,
)


def main() -> int:
    client = ApiClient("https://jsonplaceholder.typicode.com", timeout=10.0)

    posts = client.get("/posts")
    assert_status(posts, 200)
    validate_post_list(posts.json(), min_items=1)
    print(f"GET /posts -> 200, {len(posts.json())} posts, {posts.elapsed_seconds:.2f}s")

    post = client.get("/posts/1")
    assert_status(post, 200)
    validate_post(post.json(), expected_id=1)
    print("GET /posts/1 -> 200, contrato do post OK")

    user = client.get("/users/1")
    assert_status(user, 200)
    validate_user(user.json(), expected_id=1)
    print("GET /users/1 -> 200, contrato do usuário (e-mail/endereço) OK")

    missing = client.get("/posts/9999")
    assert_status(missing, 404)
    print("GET /posts/9999 -> 404, cenário negativo OK")

    print("Smoke test manual concluído (API pública de estudos).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
