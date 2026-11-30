from app.services.pdf_service import extract_pdf
from app.services.chunking_service import create_chunks

pdf_path = r"uploads\75c93438-cb27-426a-98db-a62b192a8793.pdf"

pages = extract_pdf(pdf_path, "debug")
chunks = create_chunks(pages)

for chunk in chunks:
    page = chunk.metadata.get("page_number")

    if page in [19, 20, 21, 22, 23]:
        print("\n" + "=" * 80)
        print("PAGE:", page)
        print("CHUNK:", chunk.metadata["chunk_id"])
        print("CHARACTERS:", len(chunk.page_content))
        print(chunk.page_content)
