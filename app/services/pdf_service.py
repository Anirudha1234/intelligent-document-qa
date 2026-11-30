from langchain_community.document_loaders import PyPDFLoader


def extract_pdf(file_path: str, document_id: str, filename: str):
    loader = PyPDFLoader(file_path)
    pages = loader.load()

    for index, page in enumerate(pages):
        page.metadata["document_id"] = document_id
        page.metadata["filename"] = filename
        page.metadata["page_number"] = index + 1

    return pages
