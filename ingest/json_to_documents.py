import json
from langchain_core.documents import Document

def json_to_documents(json_path: str):
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    documents = []

    def walk(obj, parent_key=""):
        if isinstance(obj, dict):
            if "value" in obj and isinstance(obj["value"], (str, int, float)):
                field = parent_key.lower()
                value = str(obj["value"])

                documents.append(
                    Document(
                        page_content=f"{field.replace('_', ' ')}: {value}",
                        metadata={
                            "field": field,        # 🔑 exact key
                            "value": value,        # 🔑 exact value
                            "form": "ACORD_125"
                        }
                    )
                )
                return

            for k, v in obj.items():
                next_key = f"{parent_key}.{k}" if parent_key else k
                walk(v, next_key)

        elif isinstance(obj, list):
            for i, item in enumerate(obj):
                walk(item, f"{parent_key}[{i}]")

    walk(data)
    return documents
