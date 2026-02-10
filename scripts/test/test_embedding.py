import sqlite3
from config import configs
from src.utils import get_chunks, text_to_embedding, return_top_k_elements
from src.db import create_db, insert_chunks
from dotenv import load_dotenv
import numpy as np
import openai
import os

load_dotenv()


# Create db
create_db()

chunks = get_chunks("/home/harel/ws/tata/rag_exp/books/1_electric_drill.pdf")
insert_chunks(chunks)

query = "Does the drill has a “Lock-ON” button?"


top_5 = return_top_k_elements(query =  query, db = configs['DB_PATH'])

for item in top_5:
    print(item)
    print("------------------------------")
    print("")