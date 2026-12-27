from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from models import Product
from database import SessionLocal, engine
import database_models
from sqlalchemy.orm import Session

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

database_models.Base.metadata.create_all(bind=engine)

@app.get("/")
def greet():
    print("Hello, welcome to the FastAPI application!")
    return "Hello, welcome to the FastAPI application returns!"

products = [
    Product(id=1, name="Product laptop", description="This is Product 1", price=10.99, quantity=100),
    Product(id=2, name="Product pen", description="This is Product 2", price=19.99, quantity=555),
    Product(id=3, name="Product mobile", description="This is Product 3", price=5.99, quantity=200),
    Product(id=4, name="Product book", description="This is Product 4", price=15.99, quantity=300),
    ]

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db(db: Session = Depends(get_db)):
    db =  SessionLocal()
    count = db.query(database_models.Product).count()
    if count == 0:
        for product in products:
            db.add(database_models.Product(**product.model_dump()))
        db.commit()

init_db()

@app.get("/products")
def get_all_products(db: Session = Depends(get_db)):
    products = db.query(database_models.Product).all()
    print("Fetching products...")
    return {"products": products}

@app.get("/products/{product_id}")
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(database_models.Product).filter(database_models.Product.id == product_id).first()
    if product:
        return {"product": product}
    else:
        return {"error": "Product not found, get verb"}

def get_product_by_id(product_id: int, db: Session = Depends(get_db)):
    print(f"Fetching product with ID: {product_id}")
    for product in products:
        if product.id == product_id:
            return product
    return {"error": "Product not found, get_product_by_id verb"}

@app.post("/products")
def create_product(product: Product, db: Session = Depends(get_db)):
    print(f"Creating product: {product}")
    db.add(database_models.Product(**product.model_dump()))
    db.commit()
    return {"message": "Product created successfully", "product": product}

@app.put("/products/{product_id}")
def update_product(product_id: int, updated_product: Product, db: Session = Depends(get_db)):
    print(f"Updating product with ID: {product_id}")
    product = db.query(database_models.Product).filter(database_models.Product.id == product_id).first()
    if product:
        for key, value in updated_product.model_dump().items():
            setattr(product, key, value)
        db.commit()
        return {"message": "Product updated successfully", "product": product}
    return {"error": "Product not found, update verb"}   

@app.delete("/products/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db)):
    print(f"Deleting product with ID: {product_id}")
    product = db.query(database_models.Product).filter(database_models.Product.id == product_id).first()
    if product:
        db.delete(product)
        db.commit()
        return {"message": "Product deleted successfully", "product": product}
    return {"error": "Product not found, delete verb"}