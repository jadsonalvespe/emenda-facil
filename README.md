# Emenda Fácil 🏛️

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Dependências](https://img.shields.io/badge/depend%C3%AAncias-nenhuma%20(s%C3%B3%20stdlib)-brightgreen)
![Licença](https://img.shields.io/badge/licen%C3%A7a-MIT-green)
![Testes](https://img.shields.io/badge/testes-unittest%20(11%20passando)-brightgreen)
![Status](https://img.shields.io/badge/status-v0.1.0%20(exemplo%20local)-orange)

**Quanto de emenda parlamentar veio para o seu município, para quê, quem mandou e se o dinheiro já foi pago — em português simples, direto no terminal.**

> ⚠️ **Aviso importante:** os dados que acompanham este repositório em
> [`examples/emendas_exemplo.json`](examples/emendas_exemplo.json) são
> **fictícios, apenas de exemplo** (autores, valores e objetos inventados,
> marcados como exemplo). Eles servem para demonstrar a ferramenta.
> Para dados reais, veja [Dados reais](#dados-reais-api-pública-de-dados-abertos).

## O problema

Emenda parlamentar é dinheiro público indicado por deputados e senadores
para obras e serviços nos municípios — a reforma do posto de saúde, a
pavimentação da rua, o ônibus escolar. A informação existe e é pública,
mas costuma vir em planilhas enormes e linguagem orçamentária difícil:
*empenhado*, *liquidado*, *restos a pagar*.

Quem trabalha com assessoria parlamentar, jornalismo local, controle
social ou simplesmente quer saber o que chegou na sua cidade perde tempo
garimpando. O **Emenda Fácil** traduz isso em respostas diretas:

- **Quanto veio** para o município (e o total);
- **Para quê** (o objeto da emenda, em linguagem simples);
- **Quem é o autor** da emenda;
- **Qual a área**: saúde, educação, infraestrutura, assistência social,
  agricultura, esporte e lazer, cultura, segurança ou outras;
- **Situação do pagamento**, explicada: *empenhado* (valor reservado no
  orçamento, ainda não pago), *liquidado* (serviço/obra conferido,
  pagamento autorizado), *pago* (dinheiro já transferido) ou *a pagar*
  (ainda falta pagar — restos a pagar).

## Instalação

Não precisa instalar nada além do Python 3.10+: o projeto usa **só a
biblioteca padrão**.

```bash
git clone https://github.com/jadsonalvespe/emenda-facil.git
cd emenda-facil
python -m emenda_facil --help
```

(Opcional: `pip install .` cria o comando `emenda-facil` no seu sistema.)

## Uso

### Consultar as emendas de um município

```bash
python -m emenda_facil consultar --municipio Petrolina
```

Saída real (com os dados fictícios de exemplo):

```text
⚠ Dados de EXEMPLO (fictícios), só para demonstrar a ferramenta. Para dados reais, veja a seção 'Dados reais' do README.

Emendas encontradas para Petrolina: 4

• R$ 1.250.000,00 — Reforma e equipamentos para unidade básica de saúde do bairro (exemplo)
  Município: Petrolina/PE
  Autor: Maria Exemplo (deputada federal fictícia) (emenda individual, 2026)
  Área: Saúde
  Situação: Pago — dinheiro já transferido

• R$ 3.000.000,00 — Pavimentação de vias urbanas em bairros periféricos (exemplo)
  Município: Petrolina/PE
  Autor: João Exemplo (senador fictício) (emenda de bancada, 2026)
  Área: Infraestrutura
  Situação: Empenhado — valor reservado no orçamento, ainda não pago

• R$ 480.000,00 — Ônibus escolar e kits de robótica para escolas municipais (exemplo)
  Município: Petrolina/PE
  Autor: Maria Exemplo (deputada federal fictícia) (emenda individual, 2026)
  Área: Educação
  Situação: Liquidado — serviço/obra conferido, pagamento autorizado

• R$ 350.000,00 — Reforma do centro de referência de assistência social (exemplo)
  Município: Petrolina/PE
  Autor: Ana Exemplo (deputada estadual fictícia) (emenda individual, 2025)
  Área: Assistência social
  Situação: A pagar — ainda falta pagar (restos a pagar)

Total: R$ 5.080.000,00 em 4 emenda(s).
```

### Filtrar por área, autor e situação

Os filtros combinam entre si e ignoram acentos e maiúsculas. Para autor,
basta um pedaço do nome:

```bash
python -m emenda_facil consultar --municipio Petrolina --area saude
python -m emenda_facil consultar --autor "Maria Exemplo" --situacao pago
python -m emenda_facil consultar --situacao a_pagar
```

Áreas aceitas: `saude`, `educacao`, `infraestrutura`,
`assistencia_social`, `agricultura`, `esporte_e_lazer`, `cultura`,
`seguranca`, `outras`.
Situações aceitas: `empenhado`, `liquidado`, `pago`, `a_pagar`.

### Relatório resumido com totais

```bash
python -m emenda_facil relatorio --municipio Petrolina
```

Saída real (dados fictícios de exemplo):

```text
⚠ Dados de EXEMPLO (fictícios), só para demonstrar a ferramenta. Para dados reais, veja a seção 'Dados reais' do README.

Relatório resumido — Petrolina
Total geral: R$ 5.080.000,00 em 4 emenda(s).

Por município:
  Petrolina: R$ 5.080.000,00 (4 emenda(s))

Por área:
  Infraestrutura: R$ 3.000.000,00 (1 emenda(s))
  Saúde: R$ 1.250.000,00 (1 emenda(s))
  Educação: R$ 480.000,00 (1 emenda(s))
  Assistência social: R$ 350.000,00 (1 emenda(s))

Por situação do pagamento:
  Empenhado: R$ 3.000.000,00 (1 emenda(s)) — valor reservado no orçamento, ainda não pago
  Pago: R$ 1.250.000,00 (1 emenda(s)) — dinheiro já transferido
  Liquidado: R$ 480.000,00 (1 emenda(s)) — serviço/obra conferido, pagamento autorizado
  A pagar: R$ 350.000,00 (1 emenda(s)) — ainda falta pagar (restos a pagar)
```

Sem `--municipio`, o relatório soma todos os municípios do arquivo —
útil para comparar cidades vizinhas (no exemplo: Petrolina/PE,
Juazeiro/BA, Lagoa Grande/PE e Santa Maria da Boa Vista/PE).

### Usar o seu próprio arquivo de dados

```bash
python -m emenda_facil consultar --municipio Petrolina --arquivo minhas_emendas.json
```

O JSON pode ser uma lista de emendas ou um objeto com a chave `"emendas"`,
no mesmo formato de [`examples/emendas_exemplo.json`](examples/emendas_exemplo.json)
(campos: `municipio`, `uf`, `autor`, `tipo`, `ano`, `area`, `objeto`,
`valor`, `situacao`).

## Dados reais (API pública de dados abertos)

A fonte oficial é o **Portal da Transparência** do Governo Federal
(<https://portaldatransparencia.gov.br>), que publica as emendas
parlamentares e a execução orçamentária. A API pública
(<https://api.portaldatransparencia.gov.br>) exige uma **chave gratuita**,
obtida no próprio portal e enviada no cabeçalho `chave-api-dados`.
Como complemento para identificar autores/deputados, há os dados abertos
da **Câmara dos Deputados** (<https://dadosabertos.camara.leg.br>).

O módulo [`emenda_facil/api.py`](emenda_facil/api.py) já implementa esse
caminho. Para usar:

```bash
export PORTAL_TRANSPARENCIA_API_KEY="sua-chave-gratuita"
python -m emenda_facil consultar --municipio Petrolina --fonte api
```

Sem chave, sem rede ou com a API fora do ar, a ferramenta **não quebra**:
ela explica o que faltou e sugere voltar aos dados locais de exemplo.
Nunca versione sua chave — o `.gitignore` já bloqueia `.env`.

> Observação honesta: nesta v0.1.0 o foco é a experiência local
> (consulta, filtros e relatório). A normalização completa dos campos
> da API real para o formato interno é o próximo passo do roadmap.

## Testes

```bash
python -m unittest discover -s tests -v
```

São 11 testes cobrindo carregamento do exemplo, filtros (município,
área, autor, situação), relatórios por área/situação/município,
formatação de moeda, a CLI de ponta a ponta e a falha elegante sem
chave de API.

## Estrutura do projeto

```text
emenda-facil/
├── emenda_facil/
│   ├── __init__.py     # versão e descrição do pacote
│   ├── __main__.py     # permite `python -m emenda_facil`
│   ├── cli.py          # comandos consultar / relatorio
│   ├── dados.py        # leitura, filtros, totais e tradução simples
│   └── api.py          # caminho para a API pública (dados reais)
├── examples/
│   └── emendas_exemplo.json   # dados FICTÍCIOS de exemplo
├── tests/
│   └── test_emenda_facil.py   # testes (unittest)
├── pyproject.toml
├── LICENSE             # MIT
└── README.md
```

## Roadmap

- [ ] Normalizar a resposta real da API do Portal da Transparência
      (paginação, filtro por município/UF e ano) para o formato interno
- [ ] Cruzar autores com os dados abertos da Câmara dos Deputados
- [ ] Exportar relatório em CSV e em texto pronto para WhatsApp
- [ ] Comparar municípios vizinhos lado a lado (ex.: Vale do São Francisco)
- [ ] Alerta de mudança de situação (empenhado → pago) por município
- [ ] Interface web simples, sem dependências pesadas

## Como contribuir

Contribuições são bem-vindas — de código, de dados de exemplo de outras
regiões e de tradução para linguagem ainda mais simples:

1. Faça um fork e crie uma branch (`git checkout -b minha-melhoria`).
2. Mantenha a regra de ouro: **só biblioteca padrão do Python**.
3. Rode os testes (`python -m unittest discover -s tests -v`) e, se
   mudar comportamento, adicione um teste.
4. Abra um pull request explicando o que mudou e por quê.

Achou um erro ou tem uma ideia? Abra uma *issue*.

## English summary

**Emenda Fácil** ("Easy Amendment") is a small open-source Python CLI
(standard library only) that looks up Brazilian parliamentary budget
amendments (*emendas parlamentares*) by municipality and explains them
in plain Portuguese: how much money came, what it is for, who authored
it, which area it belongs to (health, education, infrastructure…) and
the payment status (committed, liquidated, paid, or still payable).
It ships with clearly-labeled fictional sample data and documents the
path to real data via Brazil's Portal da Transparência open-data API,
failing gracefully when no API key or network is available. MIT licensed.

## Licença

[MIT](LICENSE) © 2026 Jadson Alves — assessor parlamentar, Petrolina/PE.
Use, copie, adapte para a sua cidade. Só não confunda os dados de
exemplo com dados reais. 😉
