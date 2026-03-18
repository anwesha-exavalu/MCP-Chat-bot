from mcp.server.fastmcp import FastMCP
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

mcp = FastMCP("vector-db")

# -----------------------------
# Load Vector DB ONLY
# -----------------------------
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/paraphrase-MiniLM-L3-v2"
)

db = Chroma(
    persist_directory="./vector_db",
    embedding_function=embeddings
)

# -----------------------------
# MCP Tool
# -----------------------------
@mcp.tool()
def search_docs(query: str) -> dict:
    """
    ACORD 125 key-value lookup (fast, deterministic).
    """

    q = query.lower()

    STOP_WORDS = {
        "what", "is", "the", "value", "in", "of", "for",
        "acord", "125", "please", "tell", "me"
    }

    cleaned = " ".join(
        w for w in q.replace("?", "").split()
        if w not in STOP_WORDS
    )

    # 🔑 Vector search against KEYS
    docs = db.similarity_search(cleaned, k=1)

    if not docs:
        return {"found": False}

    return {
        "found": True,
        "field": docs[0].metadata["key"],
        "value": docs[0].metadata["value"],
    }

# -----------------------------
# Run MCP server
# -----------------------------
if __name__ == "__main__":
    mcp.run()
