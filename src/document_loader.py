from pathlib import Path

import pandas as pd
from docx import Document
from pypdf import PdfReader


SUPPORTED_EXTENSIONS = [".txt", ".pdf", ".docx", ".csv", ".xlsx", ".xls"]


def load_txt(file_path):
    return Path(file_path).read_text(encoding="utf-8")


def load_pdf(file_path):
    reader = PdfReader(file_path)
    pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        pages.append(f"[Page {page_number}]\n{text}")

    return "\n\n".join(pages)


def load_docx(file_path):
    doc = Document(file_path)
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    return "\n".join(paragraphs)


def load_csv(file_path):
    df = pd.read_csv(file_path)
    return df.to_string(index=False)


def load_excel(file_path):
    excel = pd.ExcelFile(file_path)
    parts = []

    for sheet in excel.sheet_names:
        df = pd.read_excel(file_path, sheet_name=sheet)
        parts.append(f"[Sheet: {sheet}]\n{df.to_string(index=False)}")

    return "\n\n".join(parts)


def load_document(file_path):
    file_path = Path(file_path)
    suffix = file_path.suffix.lower()

    if suffix not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported file type: {suffix}")

    if suffix == ".txt":
        text = load_txt(file_path)
    elif suffix == ".pdf":
        text = load_pdf(file_path)
    elif suffix == ".docx":
        text = load_docx(file_path)
    elif suffix == ".csv":
        text = load_csv(file_path)
    elif suffix in [".xlsx", ".xls"]:
        text = load_excel(file_path)
    else:
        text = ""

    return {
        "file_name": file_path.name,
        "file_path": str(file_path),
        "file_type": suffix.replace(".", ""),
        "text": text
    }


def load_documents_from_folder(folder_path):
    folder_path = Path(folder_path)
    documents = []

    if not folder_path.exists():
        return documents

    for file_path in folder_path.iterdir():
        if file_path.suffix.lower() in SUPPORTED_EXTENSIONS:
            documents.append(load_document(file_path))

    return documents


if __name__ == "__main__":
    policy_docs = load_documents_from_folder("data/policies")
    regulation_docs = load_documents_from_folder("data/regulations")

    print(f"Loaded policy documents: {len(policy_docs)}")
    print(f"Loaded regulation documents: {len(regulation_docs)}")

    for doc in policy_docs + regulation_docs:
        print("---")
        print(doc["file_name"])
        print(doc["text"][:300])