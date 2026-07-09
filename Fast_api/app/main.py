from fastapi import FastAPI,HTTPException,Query,Path
from services.Products import load_products,add_product,delet_product,change_product 
from schema.product import Product,UpdateProduct
from uuid import UUID,uuid4
from datetime import datetime


app = FastAPI()


@app.get("/")
def root():
    return {"message": "Hello, This is a FastAPI application!"}


@app.get("/products")
def get_name_products(
    name: str = Query(
        default = None,min_length=2,max_length=50,description="Name to search for"),
    
    sort_by_price: bool = Query(
        default = False,description="Sort by price."),
        order: str = Query(
        default = "asc",description="Order of sorting, can be 'asc' or 'desc' default is 'asc'"),
    
    limit: int = Query(
        default = 10,ge=1,le=100,description="Limit the number of products returned"),
    
    offset: int = Query(
        default = 0,ge=0,description="Offset for pagination")

        
        
        
    ):
    products = load_products()
    if name:
        need = name.strip().lower()
        filtered_prod = [p for p in products if need in p.get("name","").lower()]
        
        if not filtered_prod:
            raise HTTPException(status_code=404,detail=f"Product not found with name:{name}") 
        
        if sort_by_price:
            reverse = order == "desc"
            filtered_prod = sorted(filtered_prod,key=lambda x:x.get("price",0),reverse=reverse)
        
        return {
            "total" : len(filtered_prod),
            "products" : filtered_prod[offset:offset+limit]
        }
    if not name:
        return "Enter name to search."
    
@app.get("/products/{product_id}")
def get_product_by_id(product_id: str = Path(...,min_length= 36,max_length = 36,description= "ID of the Product.")
    ):
    products = load_products()
    product = next((p for p in products if p.get("id") == product_id), None)
    if not product:
        raise HTTPException(status_code=404, detail=f"Product not found with ID: {product_id}")
    return product



@app.post("/products",status_code=201,description="Create a new product.")
def create_product(product: Product):
    product_dict = product.model_dump(mode="json")
    product_dict["id"] = str(uuid4())
    product_dict["created_at"] =  datetime.utcnow().isoformat() + 'Z '
    try:
        add_product(product_dict)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return product_dict


@app.delete("/product/{product_id}")
def remove_product(product_id:UUID =Path(...,description="Product ID")):
    try:
        res = delet_product(str(product_id))
        return res
    except Exception as e: 
        raise HTTPException(status_code=400,detail=str(e))
    

@app.put("/product/{product_id}")
def Update_product(product_id:UUID =Path(...,description="Product UUID"),payload:UpdateProduct=...):
    try:
        updated_product = change_product(str(product_id),payload.model_dump(mode="json",exclude_unset=True))
        return {"Message":"Product has been updated","detail":updated_product}

    except ValueError as e:
        return HTTPException(status_code=404,detail=str(e))
