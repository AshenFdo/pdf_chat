from io import BytesIO

from app.logger import logger
from app.schema.chat import ChatOutput
from langchain_core.documents import Document
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter #to split the text into chunks #while keeping the context as much as possible

MAX_BYTES = 10 * 1024 * 1024
MAX_PAGES = 50


def load_pages(data:bytes) -> list[Document]:
    """Function to load pages in pdf"""
    if len(data) > MAX_BYTES:
        raise ValueError("The file is larger than 10 MB")
    try:
        reader : PdfReader = PdfReader(BytesIO(data))
        if len(reader.pages) > MAX_PAGES:
            raise ValueError(f"PDF has more than {MAX_PAGES}")

        return [
            Document(page_content=page.extract_text() or "", metadata={"page":number})
                     for number, page in enumerate(reader.pages, start =1)
        ]

    except ValueError:
        raise

    except Exception as e:
        raise ValueError("Could not read this PDF")


def splite_page(pages: list[Document]) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(chunk_size = 1000, chunk_overlap=150)
    chunks = splitter.split_documents(pages)

    if not chunks:
        raise ValueError("No text found. Scanned PDFs are not supported yet.")
    return chunks