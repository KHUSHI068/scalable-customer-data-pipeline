from fastapi import FastAPI, HTTPException
import requests
from database import SessionLocal, engine, Base
from models.customer import Customer

app = FastAPI()
Base.metadata.create_all(bind=engine)

@app.post("/api/ingest")
def ingest():
    page = 1
    limit = 10
    total = 0

    db = SessionLocal()

    while True:
        res = requests.get(f"http://mock-server:5000/api/customers?page={page}&limit={limit}")
        data = res.json()["data"]

        if not data:
            break

        for c in data:
            existing = db.query(Customer).filter_by(customer_id=c["customer_id"]).first()

            if existing:
                for key in c:
                    setattr(existing, key, c[key])
            else:
                db.add(Customer(**c))

        db.commit()
        total += len(data)
        page += 1

    return {"status": "success", "records_processed": total}


@app.get("/api/customers")
def get_customers(page: int = 1, limit: int = 10):
    db = SessionLocal()
    result = db.query(Customer).offset((page-1)*limit).limit(limit).all()
    return result


@app.get("/api/customers/{id}")
def get_customer(id: str):
    db = SessionLocal()
    customer = db.query(Customer).filter_by(customer_id=id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Not found")
    return customer