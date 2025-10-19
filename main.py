
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from models import Products
import database_models
from database import session, engine  
from sqlalchemy.orm import Session

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
)


database_models.Base.metadata.create_all(bind=engine)

products = [
    Products(id=1, name="Laptop", description="A high-end laptop", price=1500.00, quantity=10),
    Products(id=2, name="Smartphone", description="A latest model smartphone", price=800.00, quantity=25),
    Products(id=3, name="Headphones", description="Noise-cancelling headphones", price=200.00, quantity=50)  
]

def get_db():
    db = session()
    try:
        yield db
    finally:
        db.close()

def init_db():
    db = session()
    count = db.query(database_models.Products).count()
    if count > 0:
        db.close()
        return
    try:
        for product in products:
            db_product = database_models.Products(**product.model_dump())
            db.add(db_product)
        db.commit()
    finally:
        db.close()

init_db()

@app.get("/products")
def get_all_products(db:Session = Depends(get_db)):
    products = db.query(database_models.Products).all()
    return products

@app.get("/products/{id}")
def get_product_by_id(id: int, db:Session = Depends(get_db)):
    product = db.query(database_models.Products).filter(database_models.Products.id == id).first()
    if product:
        return product
        
    return {"error": "Product not found"}

@app.post("/products")
def add_product(product: Products, db:Session = Depends(get_db)):
    db.add(database_models.Products(**product.model_dump()))
    db.commit()
    return product

@app.put("/products/{id}")
def update_product(id: int, updated_product: Products, db:Session = Depends(get_db)):
    product = db.query(database_models.Products).filter(database_models.Products.id == id).first()
    if product:
        product.name = updated_product.name
        product.description = updated_product.description
        product.price = updated_product.price
        product.quantity = updated_product.quantity
        db.commit()
        return updated_product
    return {"error": "Product not found"}

@app.delete("/products/{id}")
def delete_product(id: int, db:Session = Depends(get_db)):
    product = db.query(database_models.Products).filter(database_models.Products.id == id).first()
    if product:
        db.delete(product)
        db.commit()
        return "Product Delete successfully"
    return {"error": "Product not found"}
        
