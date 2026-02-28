from sqlalchemy import Column, Integer, String, JSON, ForeignKey, DateTime
from sqlalchemy.sql import func
from database import Base

class UserProfile(Base):
    __tablename__ = "user_profiles"
    
    user_id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    health_markers = Column(JSON) # Stores {"lactose": True, etc.}
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class ScanLog(Base):
    __tablename__ = "scan_logs"
    
    scan_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user_profiles.user_id")) # Links to the user
    barcode = Column(String, index=True)
    product_name = Column(String)
    ingredients_text = Column(String)
    ai_analysis = Column(String)
    scanned_at = Column(DateTime(timezone=True), server_default=func.now())