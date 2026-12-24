# Painel do restaurante em Streamlit

[bigdataestacio.streamlit.app](https://bigdataestacio.streamlit.app)

Painel de vendas, lucro, cardápio, estoque, equipe, reservas e previsão de clientes. Nasceu em 2023 como trabalho de Big Data da Estácio, com o Bar e Restaurante Pedacinho do Céu como estudo de caso, e foi refeito em 2026.

![Visão geral](imagens/telas/geral.png)

> **Os números são inventados.** Um programa cria dois anos de movimento parecido com o de um restaurante de praia. Nada veio do caixa do restaurante. Para usar os seus, envie as planilhas em "Meus dados": elas ficam só na memória da sua visita.

## Telas

| Tela | O que responde |
|---|---|
| Visão geral | como foi o período e o que olhar hoje |
| Vendas | o que vende, em que dia e em que hora |
| Lucro | para onde vai o dinheiro e quanto vender para empatar |
| Previsão de clientes | quanta gente vem em 14 dias e quantos atendentes escalar |
| Cardápio | quais pratos são carro-chefe, quais repensar e o efeito de mudar o preço |
| Estoque e compras | quanto dura cada produto e a lista de compras |
| Equipe | folha, custo da hora e cadastro |
| Reservas | confirmar, cancelar e marcar sem passar da lotação |
| Meus dados | modelos, envio de CSV e cópia de tudo |

| | |
|---|---|
| ![Lucro](imagens/telas/lucro.png) | ![Cardápio](imagens/telas/cardapio.png) |

## Rodar

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt pytest
streamlit run app.py
pytest
```

## Organização

| Pasta | O que tem |
|---|---|
| `app.py` | menu e filtros guardados |
| `telas/` | uma página por arquivo |
| `painel/contas.py` | todas as contas, sem nada de tela |
| `painel/dados.py` | exemplo, formato das tabelas e leitura dos CSV |
| `painel/tela.py` | gráficos e filtro de período |
| `testes/` | contas, planilhas ruins e todas as telas abrindo |

## Como a previsão funciona

Para cada dia, é a média das últimas seis vezes que aquele dia da semana aconteceu, com mais peso nas recentes. A mesma conta é refeita para os últimos 56 dias, usando só o que já se sabia 14 dias antes, e o erro medido vira a faixa do gráfico. Feriado e chuva não entram.

## Equipe do projeto original

Estevam Souza, Gustavo Rafael, Gabriel Fucci, Letícia, Pedro DellaMea e Aldair Souto.

Licença no arquivo [LICENSE](LICENSE).

## Testes e cópia

O trabalho é feito em `estevam5s/bigdataestacio.streamlit.app`. A cada push, um serviço próprio copia o repositório para [sistemas-saas-restaurante](https://github.com/sistemas-saas-restaurante) em segundos, e lá o fluxo [`CI`](.github/workflows/ci.yml) roda testes, compilação e procura por segredos. A cópia é de mão única: não edite na organização. Push não publica o sistema.
