"""Caminho documentado para dados reais (API pública de dados abertos).

Fonte principal: **Portal da Transparência** do Governo Federal
(https://portaldatransparencia.gov.br), que publica as emendas
parlamentares e a execução orçamentária. A API pública dele
(https://api.portaldatransparencia.gov.br) exige uma chave gratuita,
obtida no próprio portal, enviada no cabeçalho
``chave-api-dados``. Fonte complementar: dados abertos da Câmara
dos Deputados (https://dadosabertos.camara.leg.br), úteis para
identificar autores/deputados.

Este módulo é propositalmente tolerante a falhas: sem chave, sem
rede ou com a API fora do ar, ele levanta :class:`FonteIndisponivel`
com uma mensagem clara, e a CLI mostra essa mensagem e sugere usar
os dados locais de exemplo — nunca quebra com um traceback cru.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request

API_BASE = "https://api.portaldatransparencia.gov.br/api-de-dados"
VARIAVEL_CHAVE = "PORTAL_TRANSPARENCIA_API_KEY"


class FonteIndisponivel(RuntimeError):
    """A fonte pública não pôde ser consultada (sem chave/rede/erro)."""


def buscar_emendas_api(
    municipio: str | None = None,
    ano: int | None = None,
    timeout: int = 15,
) -> list[dict]:
    """Consulta emendas na API do Portal da Transparência.

    Requer a variável de ambiente ``PORTAL_TRANSPARENCIA_API_KEY``
    com a chave gratuita do portal. Sem ela — ou sem rede — levanta
    :class:`FonteIndisponivel` explicando o que fazer.
    """
    chave = os.environ.get(VARIAVEL_CHAVE, "").strip()
    if not chave:
        raise FonteIndisponivel(
            "Para consultar dados reais, defina a variável de ambiente "
            f"{VARIAVEL_CHAVE} com a chave gratuita da API do Portal da "
            "Transparência (https://portaldatransparencia.gov.br). "
            "Enquanto isso, use os dados locais de exemplo (fictícios) "
            "com --fonte local."
        )

    parametros: dict[str, str] = {"pagina": "1"}
    if ano:
        parametros["ano"] = str(ano)
    url = f"{API_BASE}/emendas?{urllib.parse.urlencode(parametros)}"
    requisicao = urllib.request.Request(
        url,
        headers={"chave-api-dados": chave, "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(requisicao, timeout=timeout) as resposta:
            dados = json.loads(resposta.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as erro:
        raise FonteIndisponivel(
            f"Não consegui falar com a API pública agora ({erro}). "
            "Confira sua conexão e tente de novo, ou use --fonte local "
            "para ver os dados de exemplo."
        ) from erro

    if not isinstance(dados, list):
        raise FonteIndisponivel(
            "A API pública respondeu em um formato inesperado. "
            "Tente novamente mais tarde ou use --fonte local."
        )
    return dados
