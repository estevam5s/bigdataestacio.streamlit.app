"""Contas do painel, sem nada de tela. É o que os testes conferem."""

from __future__ import annotations

import numpy as np
import pandas as pd

SEMANA = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def reais(v: float, centavos: bool = False) -> str:
    t = f"{abs(v):,.{2 if centavos else 0}f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"{'-' if v < 0 and t.strip('0,.') else ''}R$ {t}"


def numero(v: float, casas: int = 0) -> str:
    return f"{v:,.{casas}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def com_valores(v: pd.DataFrame) -> pd.DataFrame:
    return v.assign(receita=v.quantidade * v.preco, gasto=v.quantidade * v.custo, lucro=v.quantidade * (v.preco - v.custo))


def recorte(d: pd.DataFrame, de, ate) -> pd.DataFrame:
    return d[(d["data"] >= pd.Timestamp(de)) & (d["data"] <= pd.Timestamp(ate))]


def variacao(agora: float, antes: float) -> str | None:
    return f"{(agora / antes - 1) * 100:+.1f}%".replace(".", ",") if antes > 0 else None


def lucro_por_mes(vendas: pd.DataFrame, despesas: pd.DataFrame, equipe: pd.DataFrame, encargos: float = 0.0) -> pd.DataFrame:
    """Receita, custo dos pratos, despesas e folha de cada mês. A folha é proporcional aos dias do período."""
    mes = lambda s: s.dt.to_period("M")
    v = com_valores(vendas)
    g = v.groupby(mes(v["data"]))[["receita", "gasto"]].sum()
    g["despesas"] = despesas.groupby(mes(despesas["data"]))["valor"].sum().reindex(g.index).fillna(0)
    dias = v.groupby(mes(v["data"]))["data"].agg(["min", "max"])
    primeiro, ultimo = g.index.min(), g.index.max()
    parte = []
    for m in g.index:
        de = dias.loc[m, "min"] if m == primeiro else m.start_time
        ate = dias.loc[m, "max"] if m == ultimo else m.end_time
        parte.append(((ate.normalize() - de.normalize()).days + 1) / m.days_in_month)
    g["folha"] = float(equipe["salario"].sum()) * (1 + encargos) * np.array(parte)
    g["bruto"] = g.receita - g.gasto
    g["liquido"] = g.bruto - g.despesas - g.folha
    return g


def classe_do_cardapio(vendas: pd.DataFrame) -> pd.DataFrame:
    """Compara cada item com os da mesma categoria: vende muito? sobra muito por venda?"""
    v = com_valores(vendas)
    g = v.groupby(["categoria", "item"], as_index=False)[["quantidade", "receita", "gasto", "lucro"]].sum()
    g["margem"] = g.lucro / g.quantidade
    g["margem_pct"] = np.where(g.receita > 0, g.lucro / g.receita.where(g.receita > 0, 1) * 100, 0)
    sai = g.quantidade >= g.groupby("categoria").quantidade.transform("median")
    rende = g.margem >= g.groupby("categoria").margem.transform("median")
    g["classe"] = np.select([sai & rende, sai & ~rende, ~sai & rende], ["Carro-chefe", "Vende, mas rende pouco", "Rende, mas vende pouco"], "Repensar")
    return g.sort_values("lucro", ascending=False, ignore_index=True)


def _palpite(h: pd.Series, alvo: pd.Timestamp) -> float:
    """Média das últimas 6 vezes que esse dia da semana aconteceu, com mais peso nas recentes."""
    x = h[(h.index < alvo) & (h.index.day_of_week == alvo.day_of_week)].tail(6)
    return float(np.average(x, weights=np.arange(1, len(x) + 1))) if len(x) else float("nan")


def preve_clientes(clientes: pd.DataFrame, dias: int = 14, teste: int = 56) -> tuple[pd.DataFrame, float] | None:
    """Prevê os próximos dias e mede o erro médio refazendo a conta para os últimos 56 dias, sem olhar o futuro."""
    if clientes.empty:
        return None
    h = clientes.groupby("data")["clientes"].sum().sort_index()
    h = h.reindex(pd.date_range(h.index.min(), h.index.max()), fill_value=0)
    if len(h) < 90:
        return None
    # A previsão enxerga até 14 dias adiante, então o teste também só usa o que já se sabia com essa antecedência.
    real = h.tail(teste)
    p = np.array([_palpite(h[h.index <= d - pd.Timedelta(days=dias)], d) for d in real.index])
    erro = float(np.abs(p - real.to_numpy()).sum() / real.sum()) if real.sum() else 1.0
    fut = pd.date_range(h.index.max() + pd.Timedelta(days=1), periods=dias)
    f = pd.DataFrame({"data": fut, "clientes": [_palpite(h, d) for d in fut]})
    f["min"], f["max"] = f.clientes * max(0, 1 - erro), f.clientes * (1 + erro)
    return f, erro


def compras(estoque: pd.DataFrame, dias: int) -> pd.DataFrame:
    """Quantos dias cada produto dura e quanto comprar para chegar ao fim do prazo sem furar o mínimo."""
    e = estoque.copy()
    e["dura"] = np.where(e.uso_por_dia > 0, e.quantidade / e.uso_por_dia.where(e.uso_por_dia > 0, 1), np.inf)
    e["comprar"] = np.ceil((e.uso_por_dia * dias + e.minimo - e.quantidade).clip(lower=0))
    e["valor"] = e.comprar * e.custo
    e["situacao"] = np.select([e.quantidade < e.minimo, e.dura < dias], ["Abaixo do mínimo", f"Acaba em menos de {dias} dias"], "Em dia")
    return e.sort_values("dura", ignore_index=True)
