# import_localidades.py
import pandas as pd
from database import SessionLocal, engine
import models

# Lê o arquivo Excel (coloca o nome do arquivo certo)
df = pd.read_excel("localidades.xlsx")

db = SessionLocal()

for _, row in df.iterrows():
    nome_ilha = row["Ilha"].strip()
    nome_distrito = row["Distrito"].strip()
    nome_localidade = row["Localidades"].strip()

    # 1️⃣ Verifica ou cria a ilha
    ilha = db.query(models.Ilha).filter_by(nome=nome_ilha).first()
    if not ilha:
        ilha = models.Ilha(nome=nome_ilha)
        db.add(ilha)
        db.commit()
        db.refresh(ilha)

    # 2️⃣ Verifica ou cria o distrito
    distrito = db.query(models.Distrito).filter_by(nome=nome_distrito, ilha_id=ilha.id).first()
    if not distrito:
        distrito = models.Distrito(nome=nome_distrito, ilha_id=ilha.id)
        db.add(distrito)
        db.commit()
        db.refresh(distrito)

    # 3️⃣ Verifica ou cria a localidade
    localidade = db.query(models.Localidade).filter_by(nome=nome_localidade, distrito_id=distrito.id).first()
    if not localidade:
        localidade = models.Localidade(nome=nome_localidade, distrito_id=distrito.id)
        db.add(localidade)
        db.commit()

db.close()

print("✅ Importação concluída com sucesso!")
