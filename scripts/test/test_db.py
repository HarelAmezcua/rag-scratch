import sqlite3
from config import configs
from src.utils import extract_pdf_pages, page_list_to_chunks
from src.db import create_db, insert_chunk

# Create db
create_db()

# Create chunks

page_list = extract_pdf_pages("/home/harel/ws/tata/rag_exp/books/1_electric_drill.pdf")
chunks = page_list_to_chunks(page_list)

for chunk in chunks:
    insert_chunk(chunk)
