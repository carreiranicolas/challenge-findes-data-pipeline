# Projeto de Pipeline de WebScraping

A ideia desse projeto é desenvolver uma solução automatizada para coleta, tratamento, validação e organização de dados provenientes de diferentes páginas web, aplicando boas práticas de programação e análise de dados.

---

## Estrutura do repositório

```bash
project-web-scraping-pipeline/
├── 01_codigo/          # Scripts do pipeline (coleta, verificação, tratamento e análise)
├── 02_dados/            # Base bruta extraída e base final tratada
├── 03_resultados/        # Arquivo com as respostas das análises
├── 04_nota_executiva/     # Relatório técnico em Word
├── requirements.txt        # Dependências do projeto
└── README.md
```

---

## Como executar

1. Clone o repositório:
```bash
   git clone https://github.com/<seu-usuario>/project-web-scraping-pipeline.git
   cd project-web-scraping-pipeline
```

2. Crie e ative um ambiente virtual:
```bash
   python -m venv venv
   source venv/bin/activate   # Linux/Mac
   venv\Scripts\activate      # Windows
```

3. Instale as dependências:
```bash
   pip install -r requirements.txt
```

4. Execute o pipeline:
```bash
   python 01_codigo/main.py
```

5. Os resultados serão gerados em:
   - `02_dados/` — base bruta (`base_bruta.csv`), base tratada (`base_tratada.csv`) e base de exclusões (`base_exclusoes.csv`)
   - `03_resultados/` — arquivo com as respostas das análises (`Analise.txt`)

---

## Tecnologias utilizadas

- Python 3.12.3
- BeautifulSoup 4.15.0
- Pandas 3.0.3

---

## Documentação complementar

Critérios de tratamento de dados, inconsistências encontradas e recomendações estão detalhados em `04_nota_executiva/`.