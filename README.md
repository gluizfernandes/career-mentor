# Career Mentor

Agente de mentoria de carreira para profissionais de dados e AI no mercado brasileiro.

Analisa seu perfil via RAG, compara com vagas reais e gera recomendações táticas para LinkedIn, CV, Gupy e entrevistas — tudo em português.

---

## Funcionalidades

- **Diagnóstico de posicionamento** — identifica gaps entre seu perfil e o que o mercado busca
- **Otimização de CV e LinkedIn para ATS/Gupy** — reescreve trechos com métricas e palavras-chave
- **Análise de vagas** — cole a descrição da vaga e o agente compara com seu perfil em tempo real
- **Preparação para entrevistas** — técnicas e comportamentais
- **Tendências de mercado** — busca dados atuais via Tavily (opcional)
- **Memória de sessão** — mantém contexto ao longo da conversa

## Arquitetura

```
profile.md + docs/      →   RAG (Qdrant + HuggingFace Embeddings)
                                        ↓
                            LangGraph ReAct Agent (Claude)
                                        ↓
                              Chainlit (interface web)
```

**Tools disponíveis para o agente:**
- `search_profile` — busca semântica no seu perfil (CV, LinkedIn, projetos)
- `search_market_trends` — busca tendências do mercado em tempo real (Tavily)

## Stack

| Camada | Tecnologia |
|--------|-----------|
| LLM | Claude (Anthropic) |
| Agent | LangGraph ReAct |
| RAG | LangChain + Qdrant |
| Embeddings | `paraphrase-multilingual-MiniLM-L12-v2` (local, sem API extra) |
| Interface | Chainlit |
| Vector DB | Qdrant (Docker ou local) |

## Início Rápido

### 1. Clone e configure o ambiente

```bash
git clone https://github.com/seu-usuario/career-mentor.git
cd career-mentor

python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

### 2. Configure as variáveis de ambiente

```bash
cp .env.example .env
# Edite .env e adicione sua ANTHROPIC_API_KEY
```

### 3. Preencha seu perfil

Edite o arquivo `profile.md` com suas informações:

```
Nome, objetivo de carreira, experiências, stack técnica,
formação, projetos públicos e pontos de atenção.
```

Opcionalmente, adicione PDFs (CV, LinkedIn) na pasta `docs/`.

### 4. Suba o Qdrant e indexe seus documentos

```bash
# Opção A — Docker (recomendado)
docker compose up -d
python -m src.rag.ingest

# Opção B — Qdrant local (sem Docker)
# Deixe QDRANT_URL vazio no .env
python -m src.rag.ingest
```

### 5. Rode o agente

```bash
chainlit run app.py
```

Acesse `http://localhost:8000` no navegador.

---

## Personalização

Todo o comportamento do mentor é controlado por dois arquivos:

### `profile.md`
Seu perfil profissional completo. O agente lê este arquivo para dar conselhos personalizados. Veja o template incluído no repositório.

### `src/agent/prompts.py`
Prompt do sistema. Ajuste o tom, o foco ou adicione conhecimento de mercado específico da sua área.

### `docs/`
Coloque aqui qualquer documento adicional em `.pdf`, `.txt` ou `.md`:
- CV em PDF
- Perfil do LinkedIn exportado
- Descrições de projetos
- Qualquer contexto profissional relevante

---

## Variáveis de Ambiente

| Variável | Obrigatória | Descrição |
|----------|-------------|-----------|
| `ANTHROPIC_API_KEY` | Sim | Chave da API Anthropic |
| `QDRANT_URL` | Não | URL do Qdrant (padrão: storage local) |
| `QDRANT_COLLECTION` | Não | Nome da collection (padrão: `career_mentor`) |
| `TAVILY_API_KEY` | Não | Habilita busca de tendências em tempo real |

---

## Estrutura do Projeto

```
career-mentor/
├── app.py                  # Entry point Chainlit
├── profile.md              # Seu perfil (preencha este arquivo)
├── requirements.txt
├── docker-compose.yml      # Qdrant
├── .env.example
├── docs/                   # Seus documentos (PDF, TXT, MD)
│   └── referencia-salarial-dados-brasil-2026.txt
└── src/
    ├── agent/
    │   ├── graph.py        # LangGraph ReAct agent
    │   ├── prompts.py      # System prompt (injeta profile.md)
    │   └── tools.py        # search_profile + search_market_trends
    └── rag/
        └── ingest.py       # Indexa docs/ + profile.md no Qdrant
```

---

## Contribuindo

Pull requests são bem-vindos. Para mudanças grandes, abra uma issue primeiro para discutir o que você gostaria de alterar.

## Licença

MIT
