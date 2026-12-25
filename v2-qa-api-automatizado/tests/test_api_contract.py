"""Testes de contrato com mock: nenhum teste aqui acessa a rede.

Execução (na raiz do projeto):
    python -m unittest discover -s tests -v
"""

import copy
import unittest

from api_contract import (
    ApiClient,
    ApiConnectionError,
    ApiTimeoutError,
    ContractError,
    InvalidJsonError,
    MockTransport,
    json_response,
    raw_response,
)
from api_contract.mocks import SAMPLE_POST, SAMPLE_USER
from api_contract.validators import (
    assert_content_type_json,
    assert_email,
    assert_field_types,
    assert_no_internal_leak,
    assert_response_time,
    assert_status,
    require_fields,
    validate_post,
    validate_post_list,
    validate_user,
)

BASE_URL = "https://api.exemplo.test"


def make_client(transport: MockTransport) -> ApiClient:
    return ApiClient(BASE_URL, transport=transport, timeout=2.0)


class TestCasosPositivos(unittest.TestCase):
    def test_get_post_valido_respeita_contrato(self):
        transport = MockTransport().add("GET", "/posts/1", json_response(200, SAMPLE_POST))
        response = make_client(transport).get("/posts/1")
        assert_status(response, 200)
        assert_content_type_json(response)
        assert_response_time(response, 2.0)
        validate_post(response.json(), expected_id=1)

    def test_get_lista_de_posts(self):
        posts = [SAMPLE_POST, {**SAMPLE_POST, "id": 2, "title": "segundo post"}]
        transport = MockTransport().add("GET", "/posts", json_response(200, posts))
        response = make_client(transport).get("/posts")
        assert_status(response, 200)
        validate_post_list(response.json(), min_items=2)

    def test_get_usuario_valida_email_e_endereco(self):
        transport = MockTransport().add("GET", "/users/1", json_response(200, SAMPLE_USER))
        response = make_client(transport).get("/users/1")
        assert_status(response, 200)
        validate_user(response.json(), expected_id=1)

    def test_post_cria_recurso_e_envia_payload(self):
        payload = {"userId": 1, "title": "novo post", "body": "conteudo"}
        created = {**payload, "id": 101}
        transport = MockTransport().add("POST", "/posts", json_response(201, created))
        response = make_client(transport).post("/posts", payload)
        assert_status(response, 201)
        validate_post(response.json(), expected_id=101)
        self.assertEqual(response.json()["title"], "novo post")
        # O mock prova o que o cliente realmente enviou.
        self.assertEqual(transport.last_call.method, "POST")
        self.assertEqual(transport.last_call.json_body, payload)
        self.assertEqual(transport.last_call.headers["Accept"], "application/json")

    def test_put_atualiza_recurso(self):
        payload = {"userId": 1, "id": 1, "title": "titulo atualizado", "body": "novo corpo"}
        transport = MockTransport().add("PUT", "/posts/1", json_response(200, payload))
        response = make_client(transport).put("/posts/1", payload)
        assert_status(response, 200)
        validate_post(response.json(), expected_id=1)
        self.assertEqual(response.json()["title"], "titulo atualizado")

    def test_delete_retorna_sucesso(self):
        transport = MockTransport().add("DELETE", "/posts/1", json_response(200, {}))
        response = make_client(transport).delete("/posts/1")
        assert_status(response, 200)
        self.assertEqual(transport.last_call.method, "DELETE")

    def test_url_base_e_timeout_sao_aplicados(self):
        transport = MockTransport().add("GET", "/posts/1", json_response(200, SAMPLE_POST))
        make_client(transport).get("posts/1")  # sem barra inicial também funciona
        self.assertEqual(transport.last_call.url, "https://api.exemplo.test/posts/1")
        self.assertEqual(transport.last_call.timeout, 2.0)

    def test_mock_distingue_query_string(self):
        transport = (
            MockTransport()
            .add("GET", "/posts?userId=1", json_response(200, [SAMPLE_POST]))
            .add("GET", "/users", json_response(200, [SAMPLE_USER]))
        )
        client = make_client(transport)

        response = client.get("/posts?userId=1")
        assert_status(response, 200)
        self.assertEqual(response.json()[0]["userId"], 1)
        self.assertEqual(transport.last_call.query, "userId=1")

        # Mesma rota, filtro diferente: não pode reutilizar a resposta.
        response = client.get("/posts?userId=2")
        assert_status(response, 404)
        self.assertEqual(response.json(), {})

        # Rota registrada sem query não casa silenciosamente com query.
        response = client.get("/users?ativo=true")
        assert_status(response, 404)

    def test_mock_query_ignora_ordem_dos_parametros(self):
        transport = MockTransport().add(
            "GET",
            "/posts?userId=1&ativo=true&tag=a&tag=b",
            json_response(200, [SAMPLE_POST]),
        )
        response = make_client(transport).get(
            "/posts?tag=b&ativo=true&tag=a&userId=1"
        )
        assert_status(response, 200)
        self.assertEqual(response.json()[0]["id"], 1)


class TestCasosNegativosHttp(unittest.TestCase):
    def test_post_inexistente_retorna_404(self):
        transport = MockTransport()  # rota não registrada -> 404 do mock
        response = make_client(transport).get("/posts/9999")
        assert_status(response, 404)
        self.assertEqual(response.json(), {})

    def test_rota_invalida_retorna_404_sem_vazamento(self):
        transport = MockTransport()
        response = make_client(transport).get("/rota-inexistente")
        assert_status(response, 404)
        assert_no_internal_leak(response)

    def test_erro_500_com_mensagem_generica(self):
        transport = MockTransport().add(
            "GET", "/posts/1",
            json_response(500, {"error": "INTERNAL_ERROR", "message": "Erro interno"}),
        )
        response = make_client(transport).get("/posts/1")
        assert_status(response, 500)
        assert_no_internal_leak(response)
        require_fields(response.json(), ["error", "message"], context="erro")

    def test_erro_500_com_stack_trace_e_detectado(self):
        corpo = b"Traceback (most recent call last): File \"app.py\", line 10"
        transport = MockTransport().add("GET", "/posts/1", raw_response(500, corpo))
        response = make_client(transport).get("/posts/1")
        assert_status(response, 500)
        with self.assertRaises(ContractError):
            assert_no_internal_leak(response)

    def test_timeout_simulado_vira_erro_claro(self):
        transport = MockTransport().add("GET", "/posts/1", TimeoutError("demorou"))
        with self.assertRaises(ApiTimeoutError):
            make_client(transport).get("/posts/1")

    def test_falha_de_conexao_simulada(self):
        transport = MockTransport().add(
            "GET", "/posts/1", ApiConnectionError("DNS falhou (simulado)")
        )
        with self.assertRaises(ApiConnectionError):
            make_client(transport).get("/posts/1")

    def test_corpo_nao_json_e_detectado(self):
        transport = MockTransport().add(
            "GET", "/posts/1", raw_response(200, b"<html>erro</html>", content_type="text/html")
        )
        response = make_client(transport).get("/posts/1")
        with self.assertRaises(InvalidJsonError):
            response.json()
        with self.assertRaises(ContractError):
            assert_content_type_json(response)

    def test_json_com_constantes_nao_finitas_e_rejeitado(self):
        # NaN/Infinity são extensões do json do Python, não JSON válido.
        for corpo in (
            b'{"valor": NaN}',
            b'{"valor": Infinity}',
            b'{"valor": -Infinity}',
            b'{"valor": 1e999}',  # número JSON que transborda para inf
        ):
            with self.subTest(corpo=corpo):
                response = raw_response(200, corpo, content_type="application/json")
                with self.assertRaises(InvalidJsonError):
                    response.json()

    def test_json_com_numeros_finitos_continua_valido(self):
        response = raw_response(
            200,
            b'{"inteiro": 1, "decimal": -0.5, "cientifico": 1e3}',
            content_type="application/json",
        )
        self.assertEqual(
            response.json(),
            {"inteiro": 1, "decimal": -0.5, "cientifico": 1000.0},
        )

    def test_json_com_inteiro_gigante_vira_erro_controlado(self):
        # Regressão: 5.000 dígitos estouravam o limite interno do Python e
        # vazavam ValueError cru em vez de InvalidJsonError.
        corpo = b'{"valor": ' + b"9" * 5000 + b"}"
        response = raw_response(200, corpo, content_type="application/json")
        with self.assertRaises(InvalidJsonError):
            response.json()

    def test_json_com_inteiro_grande_razoavel_continua_valido(self):
        # 100 dígitos está muito além de IDs/contadores reais, mas dentro do
        # limite documentado de 1.000 dígitos: deve ser aceito sem perda.
        grande = "9" * 100
        response = raw_response(
            200,
            f'{{"valor": {grande}, "negativo": -{grande}}}'.encode(),
            content_type="application/json",
        )
        self.assertEqual(
            response.json(),
            {"valor": int(grande), "negativo": -int(grande)},
        )

    def test_resposta_lenta_acima_do_limite(self):
        transport = MockTransport().add(
            "GET", "/posts/1", json_response(200, SAMPLE_POST, elapsed_seconds=3.5)
        )
        response = make_client(transport).get("/posts/1")
        with self.assertRaises(ContractError):
            assert_response_time(response, 2.0)


class TestValidadoresDeContrato(unittest.TestCase):
    def test_campo_obrigatorio_ausente(self):
        post = {key: value for key, value in SAMPLE_POST.items() if key != "title"}
        with self.assertRaisesRegex(ContractError, "title"):
            validate_post(post)

    def test_tipo_errado_em_campo(self):
        post = {**SAMPLE_POST, "id": "1"}  # id como texto quebra o contrato
        with self.assertRaisesRegex(ContractError, "post.id"):
            validate_post(post)

    def test_bool_nao_e_aceito_como_int(self):
        post = {**SAMPLE_POST, "userId": True}
        with self.assertRaisesRegex(ContractError, "bool"):
            validate_post(post)

    def test_titulo_vazio_e_rejeitado(self):
        post = {**SAMPLE_POST, "title": "   "}
        with self.assertRaises(ContractError):
            validate_post(post)

    def test_id_diferente_do_esperado(self):
        with self.assertRaises(ContractError):
            validate_post(SAMPLE_POST, expected_id=2)

    def test_email_invalido_e_rejeitado(self):
        user = copy.deepcopy(SAMPLE_USER)
        user["email"] = "sem-arroba.exemplo"
        with self.assertRaisesRegex(ContractError, "e-mail"):
            validate_user(user)
        with self.assertRaises(ContractError):
            assert_email("a@b")
        assert_email("nome.sobrenome@empresa.com.br")  # válido: não levanta

    def test_endereco_aninhado_incompleto(self):
        user = copy.deepcopy(SAMPLE_USER)
        del user["address"]["city"]
        with self.assertRaisesRegex(ContractError, "city"):
            validate_user(user)

    def test_lista_vazia_ou_item_invalido(self):
        with self.assertRaises(ContractError):
            validate_post_list([])
        with self.assertRaisesRegex(ContractError, r"posts\[1\]"):
            validate_post_list([SAMPLE_POST, {"id": 2}])

    def test_schema_generico_reutilizavel(self):
        payload = {"ticket": 42, "prioridade": "alta", "tags": ["sla"]}
        assert_field_types(payload, {"ticket": int, "prioridade": str, "tags": list})
        with self.assertRaises(ContractError):
            assert_field_types(payload, {"ticket": str})

    def test_status_inesperado_traz_contexto(self):
        transport = MockTransport().add("GET", "/posts/1", json_response(200, SAMPLE_POST))
        response = make_client(transport).get("/posts/1")
        with self.assertRaisesRegex(ContractError, "esperado 201, recebido 200"):
            assert_status(response, 201)


if __name__ == "__main__":
    unittest.main()
