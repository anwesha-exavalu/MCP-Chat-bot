import json
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma


VECTOR_DB_DIR = "./vector_db"
JSON_PATH = "data/docs/acord_125.json"
BATCH_SIZE = 100


def flatten_acord_json(data, parent_key=""):
    """
    Recursively flatten ACORD JSON into key–value Documents.
    Only 'value' fields are stored.
    """
    documents = []

    if isinstance(data, dict):
        for key, val in data.items():
            full_key = f"{parent_key}_{key}" if parent_key else key

            # Case 1: leaf node with actual value
            if isinstance(val, dict) and "value" in val:
                value = val.get("value")

                if value is not None and str(value).strip() != "":
                    documents.append(
                        Document(
                            page_content=full_key.lower(),  # 🔑 KEY ONLY
                            metadata={
                                "key": full_key.lower(),
                                "value": str(value)
                            }
                        )
                    )

            # Case 2: nested object → recurse
            elif isinstance(val, dict):
                documents.extend(
                    flatten_acord_json(val, full_key)
                )

    return documents


def main():
    print("🔹 Loading ACORD 125 JSON...")
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        json_data = json.load(f)

    print("🔹 Flattening key–value pairs...")
    docs = flatten_acord_json(json_data)
    print(f"🔹 Total ACORD fields extracted: {len(docs)}")

    print("🔹 Initializing embeddings...")
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/paraphrase-MiniLM-L3-v2"
    )

    print("🔹 Creating / loading Chroma vector DB...")
    db = Chroma(
        persist_directory=VECTOR_DB_DIR,
        embedding_function=embeddings
    )

    print("🔹 Adding documents to vector DB...")
    for i in range(0, len(docs), BATCH_SIZE):
        batch = docs[i:i + BATCH_SIZE]
        db.add_documents(batch)
        print(f"   Embedded fields {i} → {i + len(batch)}")

    db.persist()
    print("✅ Vector DB created with ACORD 125 key–value entries")


if __name__ == "__main__":
    main()
