# MilkOps 🥛

## Sobre o projeto

O **MilkOps** é uma aplicação voltada à análise e apoio à tomada de decisão na produção leiteira.

O projeto reúne dados de produção, análises exploratórias e ferramentas de visualização e simulação para transformar dados da atividade leiteira em informações úteis para acompanhamento operacional e avaliação de cenários.

## Funcionalidades

O projeto possui módulos voltados para diferentes aspectos da operação:

* **Visão Executiva** — apresentação dos principais indicadores do projeto.
* **Clima e Produção** — análise da relação entre condições climáticas e produção de leite.
* **Eventos e Saúde** — acompanhamento e análise de eventos relacionados à produção e à saúde do rebanho.
* **Simulador de Viabilidade** — simulação de cenários para avaliação de viabilidade.
* **Análise exploratória** — tratamento e análise dos dados utilizados pelo projeto.

## Estrutura do projeto

```text
Projeto_MilkOps/
│
├── app/
│   ├── 1_Visao_Executiva_ponto4.py
│   ├── 2_Clima_Producao.py
│   ├── 3_Eventos_Saude.py
│   ├── 4_Simulador_Viabilidade.py
│   ├── analise.py
│   ├── app.py
│   └── dados.py
│
├── assets/
│
├── data/
│   └── dados_producao_leite_sintetico.csv
│
├── docs/
│
├── images/
│   ├── 2026-08-17_10-20.png
│   ├── 2026-08-17_10-22.png
│   ├── 2026-08-17_10-24.png
│   ├── 2026-08-17_10-25.png
│   ├── 2026-08-17_10-31.png
│   ├── 2026-08-17_10-40.png
│   ├── 2026-08-17_10-57.png
│   ├── 2026-08-17_10-58.png
│   ├── 2026-08-17_10-58_1.png
│   ├── 2026-08-17_10-58_2.png
│   └── eda_milkops.png
│
├── notebooks/
├── requirements.txt
└── README.md
```

## Tecnologias

O projeto utiliza principalmente:

* Python
* Pandas
* ferramentas de análise exploratória de dados
* visualização de dados
* aplicação interativa em Python

As dependências necessárias estão listadas no arquivo `requirements.txt`.

## Como executar

### 1. Clone o repositório

```bash
git clone <URL_DO_REPOSITORIO>
cd Projeto_MilkOps
```

### 2. Crie um ambiente virtual

```bash
python3 -m venv .venv
```

### 3. Ative o ambiente virtual

No Linux/macOS:

```bash
source .venv/bin/activate
```

### 4. Instale as dependências

```bash
pip install -r requirements.txt
```

### 5. Execute a aplicação

```bash
streamlit run app/app.py
```

> Caso o ponto de entrada da aplicação seja diferente, utilize o arquivo correspondente dentro da pasta `app/`.

## Dados

Os dados utilizados para as análises estão disponíveis em:

```text
data/dados_producao_leite_sintetico.csv
```

O projeto utiliza uma base de dados sintética para demonstração das análises e funcionalidades.

O banco de dados local `milkops.db` não é versionado no Git, pois está configurado no `.gitignore`.

## Análises e visualizações

O projeto contém análises exploratórias e visualizações relacionadas aos dados de produção leiteira.

Exemplos de resultados e visualizações podem ser encontrados na pasta:

```text
images/
```

## Objetivo

O objetivo do MilkOps é demonstrar como **dados, análise exploratória e ferramentas de simulação podem apoiar decisões na gestão da produção leiteira**, permitindo visualizar indicadores, identificar padrões e avaliar diferentes cenários operacionais.

## Status do projeto

🚧 Projeto em desenvolvimento.

## Licença

Este projeto ainda não possui uma licença definida.
