def chunk_pages(pages: list[dict], chunk_size: int = 900, overlap: int = 120) -> list[dict]:
    chunks = []
    for page in pages:
        text = page["text"]
        start = 0
        while start < len(text):
            end = min(start + chunk_size, len(text))
            chunk_text = text[start:end].strip()
            if chunk_text:
                chunks.append({"text": chunk_text, "page": page.get("page"), "source": page.get("source")})
            if end == len(text):
                break
            start = max(0, end - overlap)
    return chunks
