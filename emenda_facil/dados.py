"""Leitura, filtros e totais das emendas.

Os dados locais de exemplo ficam em ``examples/emendas_exemplo.json``
e são **fictícios** (marcados como exemplo no próprio arquivo).
Para dados reais, veja ``emenda_facil.api`` e a seção "Dados reais"
do README: o caminho documentado é a API pública de dados abertos
do Portal da Transparência (e, como complemento, os dados abertos
da Câmara dos Deputados).
"""

from __future__ import annotations

import json
import unicodedata
from collections import defaultdict
from pathlib import Path

# Situações possíveis do pagamento, traduzidas para português simples.
SITUACOES = {
    "empenhado": "valor reservado no orçamento, ainda não pago",
    "liquidado": "serviço/obra conferido, pagamento autorizado",
    "pago": "dinheiro já transferido",
    "a_pagar": "ainda falta pagar (restos a pagar)",
}

AREAS = (
    "saude",
    "educacao",
    "infraestrutura",
    "assistencia_social",
    "agricultura",
    "esporte_e_lazer",
    "cultura",
    "seguranca",
    "outras",
)

_ROTULOS_AREA = {
    "saude": "Saúde",
    "educacao": "Educação",
    "infraestrutura": "Infraestrutura",
    "assistencia_social": "Assistência social",
    "agricultura": "Agricultura",
    "esporte_e_lazer": "Esporte e lazer",
    "cultura": "Cultura",
    "seguranca": "Segurança",
    "outras": "Outras",
}

_ROTULOS_SITUACAO = {
    "empenhado": "Empenhado",
    "liquidado": "Liquidado",
    "pago": "Pago",
    "a_pagar": "A pagar",
}


def normalizar(texto: str) -> str:
    """Remove acentos e baixa a caixa, para comparar sem tropeçar."""
    sem_acento = unicodedata.normalize("NFKD", texto or "")
    sem_acento = "".join(c for c in sem_acento if not unicodedata.combining(c))
    return sem_acento.strip().lower().replace(" ", "_")


def rotulo_area(area: str) -> str:
    return _ROTULOS_AREA.get(normalizar(area), area)


def rotulo_situacao(situacao: str) -> str:
    return _ROTULOS_SITUACAO.get(normalizar(situacao), situacao)


def explicar_situacao(situacao: str) -> str:
    """Explicação curta e simples do que a situação significa."""
    return SITUACOES.get(normalizar(situacao), "situação não reconhecida")


def formatar_moeda(valor: float) -> str:
    """Formata em reais: 1250000 -> 'R$ 1.250.000,00'."""
    texto = f"{valor:,.2f}"  # 1,250,000.00
    texto = texto.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


def carregar_emendas(caminho: str | Path) -> list[dict]:
    """Lê o JSON de emendas e devolve a lista de registros.

    Aceita tanto uma lista pura quanto um objeto com a chave
    ``"emendas"`` (formato do arquivo de exemplo, que carrega o
    aviso de dados fictícios no topo).
    """
    dados = json.loads(Path(caminho).read_text(encoding="utf-8"))
    if isinstance(dados, dict):
        return list(dados.get("emendas", []))
    return list(dados)


def filtrar(
    emendas: list[dict],
    municipio: str | None = None,
    area: str | None = None,
    autor: str | None = None,
    situacao: str | None = None,
) -> list[dict]:
    """Filtra por município, área, autor e/ou situação do pagamento.

    A comparação ignora acentos e maiúsculas. Para autor, basta um
    pedaço do nome (ex.: ``--autor maria`` encontra "Maria Exemplo").
    """
    resultado = []
    for emenda in emendas:
        if municipio and normalizar(emenda.get("municipio", "")) != normalizar(municipio):
            continue
        if area and normalizar(emenda.get("area", "")) != normalizar(area):
            continue
        if autor and normalizar(autor) not in normalizar(emenda.get("autor", "")):
            continue
        if situacao and normalizar(emenda.get("situacao", "")) != normalizar(situacao):
            continue
        resultado.append(emenda)
    return resultado


def total(emendas: list[dict]) -> float:
    return sum(float(e.get("valor", 0)) for e in emendas)


def relatorio_por_area(emendas: list[dict]) -> dict[str, dict]:
    """Agrupa por área: quantidade de emendas e valor total."""
    agrupado: dict[str, dict] = defaultdict(lambda: {"quantidade": 0, "valor": 0.0})
    for emenda in emendas:
        chave = normalizar(emenda.get("area", "outras"))
        agrupado[chave]["quantidade"] += 1
        agrupado[chave]["valor"] += float(emenda.get("valor", 0))
    return dict(sorted(agrupado.items(), key=lambda item: -item[1]["valor"]))


def relatorio_por_situacao(emendas: list[dict]) -> dict[str, dict]:
    """Agrupa por situação do pagamento: quantidade e valor total."""
    agrupado: dict[str, dict] = defaultdict(lambda: {"quantidade": 0, "valor": 0.0})
    for emenda in emendas:
        chave = normalizar(emenda.get("situacao", ""))
        agrupado[chave]["quantidade"] += 1
        agrupado[chave]["valor"] += float(emenda.get("valor", 0))
    return dict(sorted(agrupado.items(), key=lambda item: -item[1]["valor"]))


def relatorio_por_municipio(emendas: list[dict]) -> dict[str, dict]:
    """Agrupa por município: quantidade de emendas e valor total."""
    agrupado: dict[str, dict] = defaultdict(lambda: {"quantidade": 0, "valor": 0.0})
    for emenda in emendas:
        chave = emenda.get("municipio", "—")
        agrupado[chave]["quantidade"] += 1
        agrupado[chave]["valor"] += float(emenda.get("valor", 0))
    return dict(sorted(agrupado.items(), key=lambda item: -item[1]["valor"]))
