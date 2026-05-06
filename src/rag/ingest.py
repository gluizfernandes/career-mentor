"""
Indexa todos os documentos da pasta docs/ no Qdrant.

Uso:
    python -m src.rag.ingest

Coloque na pasta docs/ os arquivos com seu contexto profissional:
    - CV em PDF
    - Perfil do LinkedIn exportado como PDF
    - Qualquer .txt ou .md com projetos, experiências ou conquistas adicionais

O arquivo profile.md na raiz do projeto também é indexado automaticamente.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

DOCS_DIR = Path(__file__).parent.parent.parent / "docs"
PROFILE_PATH = Path(__file__).parent.parent.parent / "profile.md"
QDRANT_URL = os.getenv("QDRANT_URL", "")
QDRANT_LOCAL_PATH = Path(__file__).parent.parent.parent / "qdrant_local"
COLLECTION = os.getenv("QDRANT_COLLECTION", "career_mentor")
EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
VECTOR_SIZE = 384


def _load_pdfs(docs_dir: Path) -> list:
    docs = []
    for pdf in sorted(docs_dir.glob("**/*.pdf")):
        loader = PyPDFLoader(str(pdf))
        pages = loader.load()
        for page in pages:
            page.metadata["source"] = pdf.name
            page.metadata["type"] = "pdf"
        docs.extend(pages)
        print(f"  PDF: {pdf.name} — {len(pages)} páginas")
    return docs


def _load_text_files(docs_dir: Path) -> list:
    docs = []
    for ext in ("*.txt", "*.md"):
        for path in sorted(docs_dir.glob(f"**/{ext}")):
            if path.name == ".gitkeep":
                continue
            loader = TextLoader(str(path), encoding="utf-8")
            loaded = loader.load()
            for doc in loaded:
                doc.metadata["source"] = path.name
                doc.metadata["type"] = "text"
            docs.extend(loaded)
            print(f"  Texto: {path.name}")
    return docs


def _load_profile() -> list:
    if not PROFILE_PATH.exists():
        return []
    loader = TextLoader(str(PROFILE_PATH), encoding="utf-8")
    loaded = loader.load()
    for doc in loaded:
        doc.metadata["source"] = "profile.md"
        doc.metadata["type"] = "profile"
    print(f"  Perfil: profile.md")
    return loaded


def _ensure_collection(client: QdrantClient) -> None:
    existing = {c.name for c in client.get_collections().collections}
    if COLLECTION not in existing:
        client.create_collection(
            collection_name=COLLECTION,
            vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
        )
        print(f"  Collection '{COLLECTION}' criada.")
    else:
        print(f"  Collection '{COLLECTION}' já existe — adicionando documentos.")


def ingest() -> None:
    print("=" * 50)
    print("Career Mentor — Ingestão de Documentos")
    print("=" * 50)

    print("\n[1/4] Carregando documentos...")
    docs = _load_profile() + _load_pdfs(DOCS_DIR) + _load_text_files(DOCS_DIR)

    if not docs:
        print("\nNenhum documento encontrado.")
        print("Preencha o arquivo profile.md e/ou adicione PDFs na pasta docs/")
        return

    print(f"\n  Total: {len(docs)} páginas/documentos carregados")

    print("\n[2/4] Dividindo em chunks...")
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=100,
        separators=["\n\n", "\n", ". ", " "],
    )
    chunks = splitter.split_documents(docs)
    print(f"  Total: {len(chunks)} chunks")

    print("\n[3/4] Carregando modelo de embeddings (primeira vez pode demorar)...")
    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)

    print("\n[4/4] Indexando no Qdrant...")
    if QDRANT_URL:
        client = QdrantClient(url=QDRANT_URL)
    else:
        QDRANT_LOCAL_PATH.mkdir(exist_ok=True)
        client = QdrantClient(path=str(QDRANT_LOCAL_PATH))

    _ensure_collection(client)

    vs = QdrantVectorStore(client=client, collection_name=COLLECTION, embedding=embeddings)
    vs.add_documents(chunks)

    print(f"\nPronto! {len(chunks)} chunks indexados na collection '{COLLECTION}'.")
    print("Agora rode: chainlit run app.py")


if __name__ == "__main__":
    ingest()
