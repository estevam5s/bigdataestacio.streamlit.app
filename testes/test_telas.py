from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

TELAS = sorted(p.name for p in Path("telas").glob("*.py"))


def abre(tela: str) -> AppTest:
    a = AppTest.from_file(str(Path("app.py").resolve()), default_timeout=60).run()
    return a.switch_page(f"telas/{tela}").run()


@pytest.mark.parametrize("tela", TELAS)
def test_tela_abre_sem_erro(tela):
    a = abre(tela)
    assert not a.exception and not a.error and a.title


@pytest.mark.parametrize("p", ["Últimos 30 dias", "Últimos 12 meses", "Tudo", "Escolher datas"])
@pytest.mark.parametrize("tela", ["geral.py", "lucro.py"])
def test_todos_os_periodos(tela, p):
    a = abre(tela)
    a.sidebar.selectbox[0].set_value(p).run()
    assert not a.exception


def test_periodo_continua_ao_trocar_de_tela():
    a = abre("geral.py")
    a.sidebar.selectbox[0].set_value("Tudo").run()
    a.switch_page("telas/estoque.py").run()
    a.switch_page("telas/lucro.py").run()
    assert a.sidebar.selectbox[0].value == "Tudo"


def test_reserva_nova_entra_e_lotacao_barra():
    a = abre("reservas.py")
    n = len(a.session_state.tabelas["reservas"])
    a.text_input[0].set_value("Mesa grande")
    a.number_input[1].set_value(200)
    next(b for b in a.button if b.label == "Reservar").click().run()
    assert "Não cabe" in a.error[0].value and len(a.session_state.tabelas["reservas"]) == n
    a.text_input[0].set_value("Ana")
    a.number_input[1].set_value(1)
    next(b for b in a.button if b.label == "Reservar").click().run()
    assert not a.exception and len(a.session_state.tabelas["reservas"]) == n + 1


def test_confirmar_reserva():
    a = abre("reservas.py")
    antes = (a.session_state.tabelas["reservas"].situacao == "Aguardando").sum()
    next(b for b in a.button if b.label == "Confirmar").click().run()
    assert (a.session_state.tabelas["reservas"].situacao == "Aguardando").sum() == antes - 1


def test_preco_abaixo_do_custo_avisa():
    a = abre("cardapio.py")
    a.number_input[0].set_value(0.0).run()
    assert "menos do que custa" in a.error[0].value


def test_dados_proprios_pequenos_nao_quebram():
    a = abre("sobre.py")
    v = a.session_state.tabelas["vendas"].head(3).copy()
    v["data"] = pd.Timestamp("2026-03-02")
    a.session_state.tabelas["vendas"] = v
    a.session_state.tabelas["clientes"] = a.session_state.tabelas["clientes"].head(1)
    a.session_state.tabelas["despesas"] = a.session_state.tabelas["despesas"].head(0)
    for t in TELAS:
        a.switch_page(f"telas/{t}").run()
        assert not a.exception, t


def test_lucro_igual_nas_duas_telas():
    a = abre("lucro.py")
    a.sidebar.slider[0].set_value(60).run()
    lucro = next(m.value for m in a.metric if m.label == "Lucro líquido")
    a.switch_page("telas/geral.py").run()
    assert next(m.value for m in a.metric if m.label == "Lucro líquido") == lucro
