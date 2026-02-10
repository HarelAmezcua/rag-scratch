from pydantic import BaseModel, ConfigDict
from pypdf import PdfReader
from config import configs
import numpy as np
from numpy.typing import NDArray
import openai
import os
import sqlite3
from pathlib import Path

ROOT_PATH = Path(__file__).resolve().parent.parent

class PDFPage(BaseModel):
    book_id : int
    book_name : str
    num_page : int
    text : str

class BaseChunk(BaseModel):
    """
        Base Chunk after extracting from PDF and for loading to DB.
    """
    page_content : str
    metadata : dict
    embedding : NDArray[np.float32]

    model_config = ConfigDict(arbitrary_types_allowed=True)

class ContextChunk(BaseModel):
    """
        This type of Chunk will be retrieve when querying the DB.
    """
    text : str
    book_id : int
    book_name : str
    num_page : int
    l2_score : float

def extract_pdf_pages(path: os.PathLike | None) -> list[PDFPage] | None:
    """
    Extracts text from each page of a PDF file and returns a list of dictionaries containing page metadata and text.
    Args:
        path (os.PathLike | None): The path to the PDF file.
    Returns:
        list: A list of dictionaries, each representing a page in the PDF. Each dictionary contains:
            - 'book_id': The first character of the file name.
            - 'book_name': The name of the PDF file.
            - 'num_page': The page number (starting from 0).
            - 'text': The extracted text content of the page.
    """

    if path is None:
        raise Exception("No path provided for extracting pages.")        
        
    pages = []
    
    file_name = os.path.basename(path)
    book_id = file_name[0]   

    try:
        reader = PdfReader(stream = path)
        i = 0   
        for page in reader.pages:
            pdf_page = PDFPage( book_id = book_id,
                                book_name = file_name,
                                num_page = i,
                                text = page.extract_text() or "")
            i+=1

            pages.append(pdf_page)

        return pages
    
    except Exception as e:
        print(e)

def pdf_pages_to_chunks(pdf_pages: list[PDFPage] | None = None, char_overlap : int = 20) -> list[BaseChunk]:

    if not pdf_pages:
        raise ValueError("page_list must not be empty.")

    chunks = []
    n = len(pdf_pages)

    def get_text(page : PDFPage, default = ""):
        return page.text or default

    # build chunks for all pages except the last
    for i in range(n - 1):
        current = pdf_pages[i]
        next_page = pdf_pages[i + 1]

        combined_text = get_text(current) + get_text(next_page)[:char_overlap]

        embedding = text_to_embedding(combined_text)

        chunks.append(
            BaseChunk(
                page_content = combined_text,
                metadata={
                    "book_id": current.book_id,
                    "book_name": current.book_name,
                    "num_page": current.num_page,
                },
                embedding = embedding
            )
        )

    # final page uses tail of previous + full last page
    if n > 1:
        prev = pdf_pages[-2]
        last = pdf_pages[-1]

        final_text = get_text(prev)[-char_overlap:] + get_text(last)

        embedding = text_to_embedding(final_text)

        chunks.append(
            BaseChunk(
                page_content = final_text,
                metadata={
                    "book_id": last.book_id,
                    "book_name": last.book_name,
                    "num_page": last.num_page,
                },
                embedding = embedding
            )
        )
    else:
        # single page edge case
        text = get_text(pdf_pages[0])
        embedding = text_to_embedding(text=text)

        chunks.append(
            BaseChunk(
                page_content = text,
                metadata={
                    "book_id": pdf_pages[0].book_id,
                    "book_name": pdf_pages[0].book_name,
                    "num_page": pdf_pages[0].num_page,
                },
                embedding = embedding
            )
        )

    return chunks

def get_chunks(path: os.PathLike | None) -> list[BaseChunk]:
    if not path:
        raise ValueError("No path was provided.")
    
    pdf_pages = extract_pdf_pages(path)
    print("PDFPages extracted")
    chunks = pdf_pages_to_chunks(pdf_pages)
    print("Chunks created.")

    return chunks

# -------------- Embeddings ----------------

def text_to_embedding(text : str) -> NDArray[np.float32]:
    
    # Ensure the OpenAI API key is set
    if not openai.api_key:
        openai.api_key = os.getenv("OPENAI_KEY")

    try:
        emb_response = openai.embeddings.create(model = configs['embedding_model'], input = text)
    except Exception as e:
        raise RuntimeError(f"Embedding generation failed: {e}")
    
    data = getattr(emb_response, 'data', None)
    if not data:
        raise ValueError("Embedding response contains no 'data' field.")

    embedding = data[0].embedding
    embedding = np.array(embedding, dtype= np.float32)

    return embedding

def return_top_k_elements(query : str = None, k : int = 5) -> list[ContextChunk]:

    def get_top_5_tuple(db : os.PathLike = None) -> list[tuple]:
        l2_distances = []
        query_emb = text_to_embedding(query)

        # Get (text_emb_id, embedding)
        with sqlite3.connect(db) as cnx:
            cursor = cnx.cursor()
            sql_statement = \
                        """
                        SELECT text_emb_id, embedding
                        FROM text_embeddings
                        """
            
            cursor.execute(sql_statement)
            for row in cursor:
                embedding = np.frombuffer(row[1], dtype = np.float32)
                l2_dist = np.linalg.norm(query_emb - embedding) # L2 distance
                l2_distances.append((row[0], l2_dist))
            cursor.close()
        
        # Get Top k
        l2_distances.sort(key=lambda x: x[1])
        l2_distances = l2_distances[:k]
        return l2_distances   

    def get_context_chunks(l2_distances : list[tuple] = None, db : os.PathLike = None ) -> list[ContextChunk]:

        # Create the ContextChunks and return
        context_chunks = []
        with sqlite3.connect(db) as cnx:
            cursor = cnx.cursor()
            indexes = [x[0] for x in l2_distances]
            placeholders = ",".join("?" for _ in indexes)

            sql_statement = \
                f"""
                SELECT text_emb_id, book_id, book_name, num_page, original_text
                FROM text_embeddings
                WHERE text_emb_id IN ({placeholders});
                """
            
            cursor.execute(sql_statement, indexes)

            for row in cursor:
                book_id = row[1]
                book_name = row[2]
                num_page = row[3]
                original_text = row[4]
                l2_dist = next((dist for idx, dist in l2_distances if idx == row[0]), None).item()

                chunk = ContextChunk(text = original_text,
                                            book_id=book_id,
                                            book_name=book_name,
                                            num_page=num_page,
                                            l2_score=l2_dist)
                context_chunks.append(chunk)
            
            cursor.close()
            
            context_chunks.sort(key= lambda x : x.l2_score, reverse= False)
        
        return context_chunks
    
    db = ROOT_PATH / configs['DB_PATH']
    
    l2_distances = get_top_5_tuple(db) 
    
    context_chunks = get_context_chunks(l2_distances, db)
    return context_chunks