"""Tabelas do painel: criação do exemplo, leitura de planilhas e cópia da sessão.

O restaurante de exemplo é inventado. Nenhum número daqui veio de um caixa de verdade.
"""

from __future__ import annotations

import io
import zipfile
from datetime import date, timedelta

import numpy as np
import pandas as pd
import streamlit as st

CARDAPIO = [
    # item, categoria, preço, custo, quanto sai
    ("Peixe na brasa", "Pratos", 155, 62, 10), ("Moqueca", "Pratos", 219, 96, 5), ("Risoto de camarão", "Pratos", 189, 82, 7),
    ("Camarão à milanesa", "Pratos", 189, 88, 8), ("Linguado ao molho", "Pratos", 209, 108, 3), ("Strogonoff de frango", "Pratos", 139, 41, 4),
    ("Prato do pescador", "Pratos", 65, 24, 14), ("Isca de peixe", "Petiscos", 81, 29, 11), ("Lula à dorê", "Petiscos", 86, 38, 6),
    ("Ostra gratinada", "Petiscos", 95, 46, 5), ("Fritas", "Petiscos", 45, 9, 13), ("Pastel de camarão", "Petiscos", 22, 7, 20),
    ("Caipirinha", "Bebidas", 27, 7, 22), ("Cerveja 600 ml", "Bebidas", 22, 9, 34), ("Refrigerante", "Bebidas", 9, 3, 26),
    ("Suco natural", "Bebidas", 13, 4, 15), ("Água", "Bebidas", 6, 1.5, 21), ("Petit gâteau", "Sobremesas", 22, 8, 6), ("Café", "Sobremesas", 7, 1.2, 9),
]
ESTOQUE = [
    ("Peixe fresco", "kg", 38, 25, 9, 42), ("Camarão", "kg", 14, 20, 7, 68), ("Lula", "kg", 11, 8, 2.4, 39), ("Ostra", "dúzia", 9, 10, 3.2, 28),
    ("Arroz", "kg", 60, 30, 8, 6), ("Feijão", "kg", 34, 20, 4.5, 8), ("Batata", "kg", 48, 40, 14, 5), ("Óleo", "litro", 18, 15, 5, 8),
    ("Limão", "kg", 7, 8, 3, 6), ("Cachaça", "litro", 16, 10, 2.2, 24), ("Cerveja 600 ml", "garrafa", 210, 150, 42, 9), ("Refrigerante", "lata", 160, 120, 30, 3),
]
EQUIPE = [
    ("Atendente 1", "Salão", 2100, 44), ("Atendente 2", "Salão", 2100, 44), ("Atendente 3", "Salão", 2100, 30), ("Cozinha 1", "Cozinha", 3200, 44),
    ("Cozinha 2", "Cozinha", 2500, 44), ("Cozinha 3", "Cozinha", 2200, 36), ("Bar 1", "Bar", 2200, 40), ("Caixa 1", "Caixa", 2300, 44),
]
# colunas obrigatórias de cada planilha e o tipo de cada uma
FORMATO: dict[str, dict[str, str]] = {
    "vendas": {"data": "data", "hora": "inteiro", "item": "texto", "categoria": "texto", "quantidade": "inteiro", "preco": "valor", "custo": "valor", "atendente": "texto"},
    "clientes": {"data": "data", "clientes": "inteiro"},
    "despesas": {"data": "data", "categoria": "texto", "descricao": "texto", "valor": "valor"},
    "estoque": {"produto": "texto", "unidade": "texto", "quantidade": "valor", "minimo": "valor", "uso_por_dia": "valor", "custo": "valor"},
    "equipe": {"nome": "texto", "setor": "texto", "salario": "valor", "horas_semana": "valor"},
    "reservas": {"data": "data", "hora": "texto", "nome": "texto", "pessoas": "inteiro", "situacao": "texto"},
}
PESO_SEMANA = np.array([0.55, 0.6, 0.7, 0.8, 1.15, 1.6, 1.7])  # segunda a domingo
PESO_MES = np.array([1.7, 1.55, 1.1, 0.9, 0.75, 0.7, 0.8, 0.75, 0.8, 0.9, 1.0, 1.5])
PESO_HORA = {11: 0.5, 12: 1.6, 13: 1.9, 14: 1.3, 15: 0.7, 16: 0.4, 17: 0.4, 18: 0.7, 19: 1.2, 20: 1.4, 21: 0.9, 22: 0.4}


@st.cache_data(show_spinner="Preparando o restaurante de exemplo…")
def exemplo(fim: date, dias: int = 730) -> dict[str, pd.DataFrame]:
    r = np.random.default_rng(7)
    nomes, cats, precos, custos, pop = map(np.array, zip(*CARDAPIO))
    precos, custos, pop = precos.astype(float), custos.astype(float), pop.astype(float) / pop.astype(float).sum()
    horas, ph = np.array(list(PESO_HORA)), np.array(list(PESO_HORA.values()))
    ph = ph / ph.sum()
    calendario = [fim - timedelta(days=i) for i in range(dias - 1, -1, -1)]
    partes, publico, despesas = [], [], []
    for i, d in enumerate(calendario):
        aberto = d.weekday() != 0 or r.random() > 0.6
        n = int(r.poisson(62 * PESO_SEMANA[d.weekday()] * PESO_MES[d.month - 1] * (0.95 + 0.15 * i / dias))) if aberto else 0
        if n:
            q = r.poisson(n * 1.9)
            k, h = r.choice(len(nomes), q, p=pop), r.choice(horas, q, p=ph)
            partes.append(pd.DataFrame({"data": d, "hora": h, "i": k, "atendente": r.integers(1, 4, q)}))
            publico.append((d, n))
        poe = lambda c, t, v: despesas.append((d, c, t, round(float(v), 2)))
        if d.day == 5:
            poe("Aluguel", "Aluguel do ponto", 6500)
        if d.day == 12:
            poe("Contas", "Água, luz e gás", 3600 + r.random() * 1500)
        if d.day == 20:
            poe("Impostos", "Guia do mês", 7000 + r.random() * 3000)
        if r.random() < 0.05:
            poe("Manutenção", "Conserto", 200 + r.random() * 900)
    v = pd.concat(partes).groupby(["data", "hora", "i", "atendente"]).size().rename("quantidade").reset_index()
    v = v.assign(item=nomes[v.i], categoria=cats[v.i], preco=precos[v.i], custo=custos[v.i], atendente="Atendente " + v.atendente.astype(str)).drop(columns="i")
    # um ano atrás os preços eram 8% menores
    antigo = pd.to_datetime(v["data"]) < pd.Timestamp(fim) - pd.Timedelta(days=365)
    v.loc[antigo, ["preco", "custo"]] = (v.loc[antigo, ["preco", "custo"]] * 0.92).round(2)
    reservas = [(fim + timedelta(days=int(r.integers(0, 12))), f"{int(r.choice([12, 13, 19, 20]))}:{r.choice(['00', '30'])}", f"Cliente {k + 1}", int(r.integers(2, 11)), str(r.choice(["Confirmada", "Confirmada", "Aguardando"]))) for k in range(16)]
    t = {
        "vendas": v[list(FORMATO["vendas"])],
        "clientes": pd.DataFrame(publico, columns=["data", "clientes"]),
        "despesas": pd.DataFrame(despesas, columns=list(FORMATO["despesas"])),
        "estoque": pd.DataFrame(ESTOQUE, columns=list(FORMATO["estoque"])),
        "equipe": pd.DataFrame(EQUIPE, columns=list(FORMATO["equipe"])),
        "reservas": pd.DataFrame(reservas, columns=list(FORMATO["reservas"])).sort_values(["data", "hora"], ignore_index=True),
    }
    return {n: _tipos(d, n) for n, d in t.items()}


def _tipos(d: pd.DataFrame, nome: str) -> pd.DataFrame:
    d = d.copy()
    for c, tipo in FORMATO[nome].items():
        if tipo == "data":
            d[c] = pd.to_datetime(d[c]).dt.normalize().astype("datetime64[ns]")
        elif tipo == "inteiro":
            d[c] = d[c].astype("int64")
        elif tipo == "valor":
            d[c] = d[c].astype("float64")
        else:
            d[c] = d[c].fillna("").astype(str).str.strip()
    return d


class PlanilhaInvalida(ValueError):
    """Mensagem pronta para mostrar a quem enviou o arquivo."""


def le_planilha(conteudo: bytes, nome: str) -> pd.DataFrame:
    """Lê um CSV separado por vírgula ou ponto e vírgula, com número e data em formato brasileiro ou ISO."""
    for cod in ("utf-8-sig", "latin-1"):
        try:
            texto = conteudo.decode(cod)
            break
        except UnicodeDecodeError:
            continue
    linhas = texto.splitlines()
    if len(linhas) < 2:
        raise PlanilhaInvalida("O arquivo está vazio.")
    sep = ";" if linhas[0].count(";") > linhas[0].count(",") else ","
    try:
        d = pd.read_csv(io.StringIO(texto), sep=sep, dtype=str, keep_default_na=False)
    except pd.errors.ParserError as e:
        raise PlanilhaInvalida("Não consegui separar as colunas. Salve como CSV e tente de novo.") from e
    d.columns = [c.strip().lower() for c in d.columns]
    faltam = [c for c in FORMATO[nome] if c not in d.columns]
    if faltam:
        raise PlanilhaInvalida(f"Faltam as colunas: {', '.join(faltam)}.")
    d = d[list(FORMATO[nome])]
    d = d[d.ne("").any(axis=1)].reset_index(drop=True)
    for c, tipo in FORMATO[nome].items():
        if tipo == "texto":
            continue
        s = d[c].str.strip()
        if tipo == "data":
            x = pd.to_datetime(s, format="%d/%m/%Y", errors="coerce").fillna(pd.to_datetime(s, format="%Y-%m-%d", errors="coerce"))
        else:
            br = s.str.contains(",")
            x = pd.to_numeric(s.where(~br, s.str.replace(".", "", regex=False).str.replace(",", ".", regex=False)), errors="coerce")
            if tipo == "inteiro":
                x = x.where(x % 1 == 0)
            x = x.where((x >= 0) & (x < 1e9))
        ruim = x.isna()
        if ruim.any():
            i = int(ruim.idxmax())
            raise PlanilhaInvalida(f'Linha {i + 2}, coluna "{c}": não entendi "{d[c][i][:40]}".')
        d[c] = x
    if d.empty:
        raise PlanilhaInvalida("O arquivo não tem nenhuma linha preenchida.")
    if nome == "vendas" and not d["hora"].between(0, 23).all():
        raise PlanilhaInvalida('A coluna "hora" vai de 0 a 23.')
    return _tipos(d, nome)


def csv(d: pd.DataFrame) -> bytes:
    """CSV que o Excel em português abre direto. Texto que viraria fórmula ganha um apóstrofo."""
    d = d.copy()
    for c in d.columns:
        if pd.api.types.is_datetime64_any_dtype(d[c]):
            d[c] = d[c].dt.strftime("%d/%m/%Y")
        elif not pd.api.types.is_numeric_dtype(d[c]):
            d[c] = d[c].astype(str).str.replace(r"^([=+\-@])", r"'\1", regex=True)
    return d.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig")


def pacote(t: dict[str, pd.DataFrame]) -> bytes:
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        for n, d in t.items():
            z.writestr(f"{n}.csv", csv(d))
    return b.getvalue()


def tabelas() -> dict[str, pd.DataFrame]:
    """As tabelas desta visita. Cada pessoa mexe só na própria cópia."""
    if "tabelas" not in st.session_state:
        st.session_state.tabelas = dict(exemplo(date.today() - timedelta(days=1)))
        st.session_state.proprias = set()
    return st.session_state.tabelas


def troca(nome: str, d: pd.DataFrame, propria: bool = False) -> None:
    st.session_state.tabelas[nome] = d
    if propria:
        st.session_state.proprias.add(nome)


def recomeca() -> None:
    for k in ("tabelas", "proprias"):
        st.session_state.pop(k, None)
