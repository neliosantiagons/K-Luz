#seed_data.py
from database import SessionLocal, engine, Base
from models import Ilha, Distrito

# Cria as tabelas
Base.metadata.create_all(bind=engine)

db = SessionLocal()

# Adicionar ilhas
ilha_st = Ilha(nome="São Tomé")
ilha_pr = Ilha(nome="Príncipe")
db.add_all([ilha_st, ilha_pr])
db.commit()

# Distritos de São Tomé
distritos_st = [
    "Água Grande",
    "Mé-Zóchi",
    "Lobata",
    "Cantagalo",
    "Caué",
    "Lembá"
]

# Distrito de Príncipe
distritos_pr = ["Região Autónoma do Príncipe"]

# Adicionar distritos
for nome in distritos_st:
    db.add(Distrito(nome=nome, ilha_id=ilha_st.id))

for nome in distritos_pr:
    db.add(Distrito(nome=nome, ilha_id=ilha_pr.id))

db.commit()
db.close()

print("✅ Ilhas e distritos adicionados com sucesso!")
