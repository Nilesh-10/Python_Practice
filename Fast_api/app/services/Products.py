import json
from pathlib import Path
from typing import List,Dict
from uuid import UUID

products_file = Path("__file__").parent.parent / "data" / "products.json"

def get_products() -> List[Dict]:
    
    if not products_file.exists():
        return []
    with open(products_file,"r",encoding="utf-8") as fs:
        products = json.load(fs)
        return products

def load_products() -> List[Dict]:
    return get_products()

def save_products(products: List[Dict]) -> None:
    with open(products_file,"w",encoding="utf-8") as f:
        json.dump(products,f,indent=2,ensure_ascii=False )

def add_product(product: Dict) -> None:
    products = get_products()
    if any(p["sku"] == product["sku"] for p in products):
        raise ValueError(f"Product with SKU {product['sku']} already exists.")
    products.append(product)
    save_products(products)
    return product

def delet_product(id:str ) -> dict:
    products = load_products()

    for idx,p in enumerate(products):
        if str(p["id"]) == id:
            deleted = products.pop(idx)
            save_products(products)
            return {"Message":"Product has been deleted" ,"data":deleted}
    else:
        return {"Message":"Item not found."}
    

def change_product(product_id:str,update_data:dict):
    products = get_products()

    for index,product in enumerate(products):
        if product_id == product["id"]:

            for key,value in update_data.items():
                if value is None:
                    continue

                if isinstance(value,dict) and isinstance(product.get(key),dict):
                    product[key].update(value)
                
                else:
                    product[key] = value


            products[index] = product
            save_products(products)
            return product
        
    raise ValueError("Product Not Found")
