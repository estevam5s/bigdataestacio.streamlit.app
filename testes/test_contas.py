from datetime import date

import pandas as pd
import pytest

from painel import contas as c
from painel.dados import FORMATO, PlanilhaInvalida, csv, exemplo, le_planilha

FIM = date(2026, 6, 30)


@pytest.fixture(scope="session")
def t():
    return exemplo(FIM)


def test_exemplo_tem_o_formato_certo(t):
    assert set(t) == set(FORMATO)
    for n, d in t.items():
        assert list(d.columns) == list(FORMATO[n]) and len(d) and not d.isna().any().any()
    assert t["vendas"]["data"].max() == pd.Timestamp(FIM)


def test_dinheiro_em_portugues():
    assert c.reais(1234567.891, True) == "R$ 1.234.567,89"
    assert c.reais(-1500) == "-R$ 1.500" and c.reais(-0.2) == "R$ 0"


def test_lucro_fecha_com_as_partes(t):
    g = c.lucro_por_mes(t["vendas"], t["despesas"], t["equipe"], 0.35)
    v = t["vendas"]
    assert g.receita.sum() == pytest.approx((v.quantidade * v.preco).sum())
    assert (g.receita - g.gasto - g.despesas - g.folha).sum() == pytest.approx(g.liquido.sum())
    assert g.folha.iloc[5] == pytest.approx(t["equipe"].salario.sum() * 1.35)


def test_folha_de_mes_incompleto_e_proporcional(t):
    v = c.recorte(t["vendas"], "2026-06-01", "2026-06-15")
    g = c.lucro_por_mes(v, t["despesas"], t["equipe"])
    dias = (v["data"].max() - v["data"].min()).days + 1
    assert g.folha.iloc[0] == pytest.approx(t["equipe"].salario.sum() * dias / 30)


def test_cardapio_classifica_dentro_da_categoria():
    v = pd.DataFrame([("a", "P", 100, 10, 1), ("b", "P", 100, 10, 9), ("d", "P", 1, 10, 1), ("e", "P", 1, 10, 9)], columns=["item", "categoria", "quantidade", "preco", "custo"])
    k = c.classe_do_cardapio(v).set_index("item").classe
    assert k.to_dict() == {"a": "Carro-chefe", "b": "Vende, mas rende pouco", "d": "Rende, mas vende pouco", "e": "Repensar"}


def test_previsao_acerta_semana_repetida():
    d = pd.date_range("2026-01-01", periods=140)
    f, erro = c.preve_clientes(pd.DataFrame({"data": d, "clientes": [10 + 5 * x.day_of_week for x in d]}))
    assert erro < 0.01 and len(f) == 14 and f["data"].iloc[0] == d[-1] + pd.Timedelta(days=1)
    assert f.clientes.tolist() == pytest.approx([10 + 5 * x.day_of_week for x in f["data"]])


def test_previsao_do_exemplo_tem_erro_aceitavel(t):
    assert c.preve_clientes(t["clientes"])[1] < 0.35
    assert c.preve_clientes(t["clientes"].tail(30)) is None


def test_compras_cobre_o_prazo_e_o_minimo():
    e = pd.DataFrame([("x", "kg", 10, 5, 2, 3), ("y", "kg", 100, 5, 0, 3)], columns=list(FORMATO["estoque"]))
    r = c.compras(e, 7).set_index("produto")
    assert r.comprar.x == 9 and r.valor.x == 27 and r.comprar.y == 0 and r.situacao.y == "Em dia"


def test_planilha_vai_e_volta(t):
    for n in FORMATO:
        d = t[n].head(200).reset_index(drop=True)
        pd.testing.assert_frame_equal(le_planilha(csv(d), n), d)


@pytest.mark.parametrize("texto,erro", [
    ("data;clientes\n31/02/2026;5", "Linha 2"), ("data;clientes\n2026-01-01;cinco", "cinco"), ("data;pessoas\n2026-01-01;5", "clientes"),
    ("data;clientes\n2026-01-01;-3", "-3"), ("data;clientes", "vazio"), ("data;clientes\n2026-01-01;2,5", "2,5"),
])
def test_planilha_ruim_explica_o_erro(texto, erro):
    with pytest.raises(PlanilhaInvalida, match=erro):
        le_planilha(texto.encode(), "clientes")


def test_formula_nao_escapa_para_o_excel():
    d = pd.DataFrame({"nome": ["=1+1", "Ana"]})
    assert b"'=1+1" in csv(d)
