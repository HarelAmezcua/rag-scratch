import sqlite3
from config import configs
from pathlib import Path
from src.utils import BaseChunk

ROOT_PATH = Path(__file__).resolve().parent.parent

def start_db() -> None:
    db_path = ROOT_PATH / configs['DB_PATH']
    db_path.parent.mkdir(parents=True, exist_ok=True)  # Ensure directory exists

    sql_statement = \
            """
            CREATE TABLE IF NOT EXISTS text_embeddings(
                text_emb_id INTEGER PRIMARY KEY AUTOINCREMENT,
                book_id INTEGER NOT NULL,
                book_name TEXT NOT NULL,
                num_page INT NOT NULL,
                original_text TEXT NOT NULL,
                embedding BLOB
            );
            """

    try:
        with sqlite3.connect(db_path) as cnx:
            cursor = cnx.cursor()
            cursor.execute(sql_statement)
            cnx.commit()
    except Exception as e:
        raise RuntimeError(f"An error ocurred while creating the DB : {e}")

def insert_chunk(chunk : BaseChunk = None) -> None:

    if not chunk:
        raise ValueError("Must pass a valid chunk")
    
    db_path = ROOT_PATH / configs['DB_PATH']

    sql_statement = \
            """
            INSERT INTO text_embeddings (book_name, book_id, num_page, original_text, embedding) 
            VALUES (?,?,?,?,?);
            """
    try:
        with sqlite3.connect(db_path) as cnx:
            cursor = cnx.cursor()                
            argument = tuple([chunk.metadata['book_name'],
                            chunk.metadata['book_id'],
                            chunk.metadata['num_page'],
                            chunk.page_content,
                            chunk.embedding.tobytes()])
            
            cursor.execute(sql_statement, argument)
            cnx.commit()
    except Exception as e:
        raise RuntimeError(f"An error ocurred while inserting record {e}")
    

def insert_chunks(chunks : list[BaseChunk] = None) -> None:
    db_path = ROOT_PATH / configs['DB_PATH']
    sql_statement = \
            """
            INSERT INTO text_embeddings (book_name, book_id, num_page, original_text, embedding) 
            VALUES (?,?,?,?,?);
            """
    try:
        with sqlite3.connect(db_path) as cnx:
            cursor = cnx.cursor()
            for chunk in chunks:          
                argument = tuple([chunk.metadata['book_name'],
                            chunk.metadata['book_id'],
                            chunk.metadata['num_page'],
                            chunk.page_content,
                            chunk.embedding.tobytes()])
            
                cursor.execute(sql_statement, argument)
            cnx.commit()
    except Exception as e:
        raise RuntimeError(f"An error ocurred while inserting record {e}")