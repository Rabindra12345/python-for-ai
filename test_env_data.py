import os
from dotenv import load_dotenv

load_dotenv()

database=os.environ.get('DATABASE_URL')

print(f"DB URI IS : {database}")