"""
Database models and setup for Fancall Recommendation System
"""
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime

Base = declarative_base()

class User(Base):
    """User table - represents both fans and creators"""
    __tablename__ = 'user_data'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    dob = Column(DateTime)
    video_call_price_inr_per_min = Column(Float, default=0)
    audio_call_price_inr_per_min = Column(Float, default=0)
    role_id = Column(Integer, nullable=False)  # 2 = Fan, 3 = Creator
    state = Column(String(100))
    city = Column(String(100))
    wallet_balance_inr = Column(Float, default=0)
    instagram_handle = Column(String(255))  # Instagram username/handle
    youtube_handle = Column(String(255))  # YouTube channel/username
    twitter_handle = Column(String(255))  # Twitter/X username
    tiktok_handle = Column(String(255))  # TikTok username
    facebook_handle = Column(String(255))  # Facebook username/page
    linkedin_handle = Column(String(255))  # LinkedIn profile
    
    # Relationships
    categories = relationship("UserCategory", back_populates="user")
    creator_categories = relationship("CreatorCategory", back_populates="creator")
    favorites = relationship("FanFavorite", foreign_keys="FanFavorite.user_id", back_populates="fan")
    favorite_of = relationship("FanFavorite", foreign_keys="FanFavorite.creator_id", back_populates="creator")
    calls_made = relationship("CreatorCall", foreign_keys="CreatorCall.user_id", back_populates="fan")
    calls_received = relationship("CreatorCall", foreign_keys="CreatorCall.celebrity_id", back_populates="creator")
    searches = relationship("FanRecentSearch", foreign_keys="FanRecentSearch.user_id", back_populates="fan")
    searched_by = relationship("FanRecentSearch", foreign_keys="FanRecentSearch.celebrity_id", back_populates="creator")

class Category(Base):
    """Category table"""
    __tablename__ = 'category_data'
    
    id = Column(Integer, primary_key=True)
    category_name = Column(String(255), nullable=False)
    
    # Relationships
    user_categories = relationship("UserCategory", back_populates="category")
    creator_categories = relationship("CreatorCategory", back_populates="category")

class UserCategory(Base):
    """User category preferences - fans select categories"""
    __tablename__ = 'user_category'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('user_data.id'), nullable=False)
    category_id = Column(Integer, ForeignKey('category_data.id'), nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="categories")
    category = relationship("Category", back_populates="user_categories")

class CreatorCategory(Base):
    """Creator category mapping - creators belong to categories"""
    __tablename__ = 'creator_category'
    
    id = Column(Integer, primary_key=True)
    member_id = Column(Integer, ForeignKey('user_data.id'), nullable=False)
    channel_category_id = Column(Integer, ForeignKey('category_data.id'), nullable=False)
    
    # Relationships
    creator = relationship("User", back_populates="creator_categories")
    category = relationship("Category", back_populates="creator_categories")

class CreatorCall(Base):
    """Call history between fans and creators"""
    __tablename__ = 'creator_call_data'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('user_data.id'), nullable=False)  # Fan
    celebrity_id = Column(Integer, ForeignKey('user_data.id'), nullable=False)  # Creator
    call_type = Column(String(20))  # 'Audio' or 'Video'
    call_datetime = Column(DateTime, nullable=False)
    duration_seconds = Column(Integer, default=0)
    
    # Relationships
    fan = relationship("User", foreign_keys=[user_id], back_populates="calls_made")
    creator = relationship("User", foreign_keys=[celebrity_id], back_populates="calls_received")

class FanFavorite(Base):
    """Fan favorites - creators fans have favorited"""
    __tablename__ = 'fan_favourites'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('user_data.id'), nullable=False)  # Fan
    creator_id = Column(Integer, ForeignKey('user_data.id'), nullable=False)  # Creator
    
    # Relationships
    fan = relationship("User", foreign_keys=[user_id], back_populates="favorites")
    creator = relationship("User", foreign_keys=[creator_id], back_populates="favorite_of")

class FanRecentSearch(Base):
    """Fan search and profile interaction data"""
    __tablename__ = 'fan_recent_search'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('user_data.id'), nullable=False)  # Fan
    celebrity_id = Column(Integer, ForeignKey('user_data.id'), nullable=False)  # Creator
    search_count = Column(Integer, default=0)
    profile_visits_count = Column(Integer, default=0)
    last_profile_visit_date = Column(DateTime)
    
    # Relationships
    fan = relationship("User", foreign_keys=[user_id], back_populates="searches")
    creator = relationship("User", foreign_keys=[celebrity_id], back_populates="searched_by")

def migrate_database(engine):
    """Migrate database schema - add missing columns"""
    from sqlalchemy import inspect, text
    
    inspector = inspect(engine)
    
    # Check if user_data table exists
    if 'user_data' in inspector.get_table_names():
        # Get existing columns
        existing_columns = [col['name'] for col in inspector.get_columns('user_data')]
        
        # Add social media columns if they don't exist
        social_media_columns = {
            'instagram_handle': 'Instagram Handle',
            'youtube_handle': 'YouTube Handle',
            'twitter_handle': 'Twitter/X Handle',
            'tiktok_handle': 'TikTok Handle',
            'facebook_handle': 'Facebook Handle',
            'linkedin_handle': 'LinkedIn Handle'
        }
        
        for column_name, display_name in social_media_columns.items():
            if column_name not in existing_columns:
                print(f"🔄 Migrating database: Adding {display_name} column...")
                with engine.connect() as conn:
                    conn.execute(text(f"ALTER TABLE user_data ADD COLUMN {column_name} VARCHAR(255)"))
                    conn.commit()
                print(f"✅ Migration complete: {display_name} column added")

def init_db(db_path='fancall.db'):
    """Initialize database and create tables"""
    engine = create_engine(f'sqlite:///{db_path}', echo=False)
    Base.metadata.create_all(engine)
    # Run migrations
    migrate_database(engine)
    return engine

def get_session(engine):
    """Get database session"""
    Session = sessionmaker(bind=engine)
    return Session()

