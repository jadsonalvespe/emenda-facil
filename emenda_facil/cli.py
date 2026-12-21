"""Interface de linha de comando do Emenda Fácil.

Exemplos:
    python -m emenda_facil consultar --municipio Petrolina
    python -m emenda_facil consultar --municipio Petrolina --area saude
    python -m emenda_facil consultar --autor "Maria Exemplo" --situacao pago
    python -m emenda_facil relatorio --municipio Petrolina
    python -m emenda_facil relatorio
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .api import FonteIndisponivel, buscar_emendas_api
from .dados import (
    AREAS,
    SITUACOES,
    carregar_emendas,
    explicar_situacao,
    filtrar,
    formatar_moeda,
    relatorio_por_area,
    relatorio_por_municipio,
    relatorio_por_situacao,
    rotulo_area,
    rotulo_situacao,
    total,
)

ARQUIVO_PADRAO = Path(__file__).resolve().parent.parent / "examples" / "emendas_exemplo.json"

AVISO_EXEMPLO = (
    "⚠ Dados de EXEMPLO (fictícios), só para demonstrar a ferramenta. "
    "Para dados reais, veja a seção 'Dados reais' do README."
)


def _montar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="emenda-facil",
        description=(
            "Consulta emendas parlamentares por município e traduz em "
            "português simples: quanto veio, para quê, quem é o autor, "
            "a área e a situação do pagamento."
        ),
    )
    parser.add_argument("--version", action="version", version=f"emenda-facil {__version__}")
    sub = parser.add_subparsers(dest="comando", required=True)

    def filtros(p: argparse.ArgumentParser) -> None:
        p.add_argument("--municipio", help="nome do município (ex.: Petrolina)")
        p.add_argument("--area", choices=AREAS, help="área da emenda")
        p.add_argument("--autor", help="autor da emenda (pode ser parte do nome)")
        p.add_argument(
            "--situacao",
            choices=tuple(SITUACOES),
            help="situação do pagamento",
        )
        p.add_argument(
            "--fonte",
            choices=("local", "api"),
            default="local",
            help="local = JSON de exemplo (fictício); api = Portal da Transparência",
        )
        p.add_argument(
            "--arquivo",
            default=str(ARQUIVO_PADRAO),
            help="caminho de um JSON local de emendas (padrão: examples/emendas_exemplo.json)",
        )

    p_consultar = sub.add_parser("consultar", help="lista as emendas, uma a uma")
    filtros(p_consultar)

    p_relatorio = sub.add_parser(
        "relatorio", help="resumo com totais por município, área e situação"
    )
    filtros(p_relatorio)

    return parser


def _obter_emendas(args: argparse.Namespace) -> list[dict] | None:
    """Devolve as emendas da fonte escolhida, ou None se indisponível."""
    if args.fonte == "api":
        try:
            return buscar_emendas_api(municipio=args.municipio)
        except FonteIndisponivel as erro:
            print(f"Fonte pública indisponível: {erro}", file=sys.stderr)
            return None
    caminho = Path(args.arquivo)
    if not caminho.exists():
        print(f"Arquivo de dados não encontrado: {caminho}", file=sys.stderr)
        return None
    print(AVISO_EXEMPLO)
    return carregar_emendas(caminho)


def _imprimir_consulta(emendas: list[dict], args: argparse.Namespace) -> None:
    titulo = "Emendas encontradas"
    if args.municipio:
        titulo += f" para {args.municipio}"
    print(f"\n{titulo}: {len(emendas)}")
    if not emendas:
        print("Nenhuma emenda bate com esses filtros. Tente afrouxar a busca.")
        return
    for emenda in emendas:
        print(f"\n• {formatar_moeda(float(emenda.get('valor', 0)))} — {emenda.get('objeto', '—')}")
        print(f"  Município: {emenda.get('municipio', '—')}/{emenda.get('uf', '—')}")
        print(f"  Autor: {emenda.get('autor', '—')} ({emenda.get('tipo', 'emenda')}, {emenda.get('ano', '—')})")
        print(f"  Área: {rotulo_area(emenda.get('area', 'outras'))}")
        situacao = emenda.get("situacao", "")
        print(f"  Situação: {rotulo_situacao(situacao)} — {explicar_situacao(situacao)}")
    print(f"\nTotal: {formatar_moeda(total(emendas))} em {len(emendas)} emenda(s).")


def _imprimir_relatorio(emendas: list[dict], args: argparse.Namespace) -> None:
    titulo = "Relatório resumido"
    if args.municipio:
        titulo += f" — {args.municipio}"
    print(f"\n{titulo}")
    if not emendas:
        print("Nenhuma emenda bate com esses filtros. Tente afrouxar a busca.")
        return
    print(f"Total geral: {formatar_moeda(total(emendas))} em {len(emendas)} emenda(s).")

    print("\nPor município:")
    for municipio, dados in relatorio_por_municipio(emendas).items():
        print(f"  {municipio}: {formatar_moeda(dados['valor'])} ({dados['quantidade']} emenda(s))")

    print("\nPor área:")
    for area, dados in relatorio_por_area(emendas).items():
        print(f"  {rotulo_area(area)}: {formatar_moeda(dados['valor'])} ({dados['quantidade']} emenda(s))")

    print("\nPor situação do pagamento:")
    for situacao, dados in relatorio_por_situacao(emendas).items():
        print(
            f"  {rotulo_situacao(situacao)}: {formatar_moeda(dados['valor'])} "
            f"({dados['quantidade']} emenda(s)) — {explicar_situacao(situacao)}"
        )


def main(argv: list[str] | None = None) -> int:
    args = _montar_parser().parse_args(argv)
    emendas = _obter_emendas(args)
    if emendas is None:
        return 1
    selecionadas = filtrar(
        emendas,
        municipio=args.municipio,
        area=args.area,
        autor=args.autor,
        situacao=args.situacao,
    )
    if args.comando == "consultar":
        _imprimir_consulta(selecionadas, args)
    else:
        _imprimir_relatorio(selecionadas, args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
