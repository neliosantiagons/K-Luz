#init_db.py
from database import criar_banco
from models import *

if __name__ == "__main__":
    criar_banco()
    print("✅ Banco de dados Kê Luz criado com sucesso!")
