from openai import OpenAI
from dotenv import load_dotenv
from config import configs
import os

load_dotenv()

openai_api_key = os.getenv('OPENAI_KEY')

query = "Hello, how are you?"

client = OpenAI(api_key=openai_api_key)

response = client.responses.create(
    model = configs['MODEL'],
    input = query
)