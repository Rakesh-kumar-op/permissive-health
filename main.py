from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import httpx

# Import our new database files
from database import SessionLocal, engine, Base
import models
from ai_agent import analyze_with_negotiator

# This tells SQLAlchemy to create the tables in PostgreSQL if they don't exist yet!
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Permissive Precision Health API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency to get the database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Our Mock Profiles (We will migrate these to the DB later!)
PROFILES = {
    "tania": {
        "user_id": 1, # Adding an ID to link to the database
        "name": "Tania",
        "restrictions": ["Lactose Intolerant", "High Sugar Sensitive"],
        "goal": "HbA1c management",
        "lifestyle": "Hostel/Student"
    },
    "rahul": {
        "user_id": 2,
        "name": "Rahul",
        "restrictions": ["High Blood Pressure", "Gluten Sensitive"],
        "goal": "Weight loss and Heart Health",
        "lifestyle": "Corporate desk job, eats out often"
    }
}

@app.get("/scan/{barcode}")
async def scan_product(barcode: str, user: str = "tania", db: Session = Depends(get_db)):
    url = f"https://world.openfoodfacts.org/api/v2/product/{barcode}.json"
    headers = {"User-Agent": "PermissiveHealthApp/1.0 (rakesh@example.com) - Mac/VSCode"}
    
    async with httpx.AsyncClient() as client:
        response = await client.get(url, headers=headers)
        
        if response.status_code != 200:
            raise HTTPException(status_code=404, detail="Error reaching database.")
            
        data = response.json()
        if data.get("status") == 0:
            raise HTTPException(status_code=404, detail="Product not found.")
            
        product = data.get("product", {})
        product_name = product.get("product_name", "Unknown")
        ingredients = product.get("ingredients_text", "No ingredients listed")
        
        active_profile = PROFILES.get(user, PROFILES["tania"])
        ai_advice = analyze_with_negotiator(product_name, ingredients, active_profile)
        
        # --- NEW: SAVE TO DATABASE ---
        new_scan = models.ScanLog(
            user_id=active_profile["user_id"],
            barcode=barcode,
            product_name=product_name,
            ingredients_text=ingredients,
            ai_analysis=ai_advice
        )
        db.add(new_scan)
        db.commit()
        db.refresh(new_scan)
        # -----------------------------
        
        return {
            "product_name": product_name,
            "brand": product.get("brands", "Unknown"),
            "ai_negotiator_advice": ai_advice,
            "active_user": active_profile["name"],
            "saved_scan_id": new_scan.scan_id # Proof it saved!
        }