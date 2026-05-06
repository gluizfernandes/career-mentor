import os
from pathlib import Path
from functools import lru_cache
from langchain_core.tools import tool
from langchain_qdrant import QdrantVectorStore
from langchain_community.embeddings import HuggingFaceEmbeddings
from qdrant_client import QdrantClient

EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
QDRANT_LOCAL_PATH = Path(__file__).parent.parent.parent / "qdrant_local"


@lru_cache(maxsize=1)
def _get_embeddings() -> HuggingFaceEmbeddings:
    return HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)


@lru_cache(maxsize=1)
def _get_client() -> QdrantClient:
    url = os.getenv("QDRANT_URL", "")
    if url:
        return QdrantClient(url=url)
    return QdrantClient(path=str(QDRANT_LOCAL_PATH))


def _get_vector_store() -> QdrantVectorStore:
    return QdrantVectorStore(
        client=_get_client(),
        collection_name=os.getenv("QDRANT_COLLECTION", "career_mentor"),
        embedding=_get_embeddings(),
    )


@tool
def search_profile(query: str) -> str:
    """Busca informações no perfil profissional do usuário: CV, LinkedIn, experiências,
    habilidades técnicas, formação acadêmica e projetos. Use SEMPRE antes de dar
    qualquer conselho personalizado."""
    try:
        vs = _get_vector_store()
        docs = vs.similarity_search(query, k=5)
        if not docs:
            return "Nenhuma informação encontrada no perfil para esta consulta."
        results = []
        for doc in docs:
            source = doc.metadata.get("source", "desconhecido")
            results.append(f"[{source}]\n{doc.page_content}")
        return "\n\n---\n\n".join(results)
    except Exception as e:
        return (
            f"Erro ao buscar no perfil: {e}. "
            "Verifique se o Qdrant está rodando e os documentos foram indexados "
            "(rode: python -m src.rag.ingest)."
        )


@tool
def search_market_trends(query: str) -> str:
    """Busca tendências atuais do mercado de trabalho no Brasil: vagas de dados,
    salários, tecnologias mais demandadas, dicas de ATS e Gupy. Use para embasar
    recomendações com dados reais do mercado."""
    try:
        from tavily import TavilyClient
        api_key = os.getenv("TAVILY_API_KEY", "")
        if not api_key:
            return "TAVILY_API_KEY não configurada. Adicione no .env para habilitar busca na web."
        client = TavilyClient(api_key=api_key)
        results = client.search(
            query=f"{query} Brasil 2026",
            search_depth="basic",
            max_results=5,
        )
        texts = [r.get("content", "") for r in results.get("results", []) if r.get("content")]
        return "\n\n".join(texts[:3]) if texts else "Nenhum resultado encontrado."
    except ImportError:
        return "Pacote tavily-python não instalado. Execute: pip install tavily-python"
    except Exception as e:
        return f"Erro na busca: {e}"


def get_tools() -> list:
    return [search_profile, search_market_trends]
