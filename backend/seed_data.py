"""
Seed script to populate database with sample data
This simulates the real Fancall data structure
"""
from database import init_db, get_session, User, Category, UserCategory, CreatorCategory, CreatorCall, FanFavorite, FanRecentSearch
from datetime import datetime, timedelta
import random

def seed_database():
    """Populate database with sample data"""
    engine = init_db('fancall.db')
    session = get_session(engine)
    
    print("🌱 Seeding database...")
    
    # Clear existing data
    session.query(FanRecentSearch).delete()
    session.query(FanFavorite).delete()
    session.query(CreatorCall).delete()
    session.query(CreatorCategory).delete()
    session.query(UserCategory).delete()
    session.query(Category).delete()
    session.query(User).delete()
    session.commit()
    
    # Create Categories
    categories_data = [
        "Fitness & Health",
        "Music",
        "Finance & Investing",
        "Technology",
        "Gaming",
        "Fashion & Lifestyle",
        "Education",
        "Comedy",
        "Travel",
        "Food & Cooking"
    ]
    
    categories = {}
    for cat_name in categories_data:
        category = Category(category_name=cat_name)
        session.add(category)
        session.flush()
        categories[cat_name] = category.id
    
    # Create Fans
    fans = []
    fan_names = ["Alice", "Bob", "Charlie", "Diana", "Eve", "Frank", "Grace", "Henry"]
    for i, name in enumerate(fan_names):
        fan = User(
            name=name,
            dob=datetime(1990 + i*2, 1, 1),
            role_id=2,  # Fan
            city=f"City{i+1}",
            state=f"State{(i%3)+1}",
            wallet_balance_inr=random.uniform(100, 1000)
        )
        session.add(fan)
        session.flush()
        fans.append(fan)
        
        # Assign 5-7 categories to each fan
        selected_categories = random.sample(list(categories.keys()), random.randint(5, 7))
        for cat_name in selected_categories:
            user_cat = UserCategory(user_id=fan.id, category_id=categories[cat_name])
            session.add(user_cat)
    
    # Create Creators
    creators = []
    creator_names = ["FitnessGuru", "MusicMaster", "FinancePro", "TechWizard", "GameStreamer",
                     "FashionIcon", "EduExpert", "ComedyKing", "TravelGuide", "ChefSpecial",
                     "YogaInstructor", "CryptoExpert", "CodeNinja", "Fashionista", "Foodie"]
    
    for i, name in enumerate(creator_names):
        creator = User(
            name=name,
            role_id=3,  # Creator
            city=f"City{random.randint(1, 5)}",
            state=f"State{random.randint(1, 3)}",
            audio_call_price_inr_per_min=random.uniform(10, 50),
            video_call_price_inr_per_min=random.uniform(20, 100)
        )
        session.add(creator)
        session.flush()
        creators.append(creator)
        
        # Assign 1-3 categories to each creator
        selected_categories = random.sample(list(categories.keys()), random.randint(1, 3))
        for cat_name in selected_categories:
            creator_cat = CreatorCategory(member_id=creator.id, channel_category_id=categories[cat_name])
            session.add(creator_cat)
    
    # Create some interactions
    # Favorites
    for fan in fans[:5]:  # First 5 fans have favorites
        favorite_creators = random.sample(creators, random.randint(1, 3))
        for creator in favorite_creators:
            fav = FanFavorite(user_id=fan.id, creator_id=creator.id)
            session.add(fav)
    
    # Calls
    for fan in fans:
        # Each fan has 0-5 calls
        num_calls = random.randint(0, 5)
        called_creators = random.sample(creators, min(num_calls, len(creators)))
        for creator in called_creators:
            call_date = datetime.now() - timedelta(days=random.randint(1, 60))
            call = CreatorCall(
                user_id=fan.id,
                celebrity_id=creator.id,
                call_type=random.choice(['Audio', 'Video']),
                call_datetime=call_date,
                duration_seconds=random.randint(60, 600)
            )
            session.add(call)
    
    # Search history
    for fan in fans:
        searched_creators = random.sample(creators, random.randint(2, 8))
        for creator in searched_creators:
            search = FanRecentSearch(
                user_id=fan.id,
                celebrity_id=creator.id,
                search_count=random.randint(1, 5),
                profile_visits_count=random.randint(0, 3),
                last_profile_visit_date=datetime.now() - timedelta(days=random.randint(0, 30))
            )
            session.add(search)
    
    session.commit()
    session.close()
    
    print(f"✅ Seeded database with:")
    print(f"   - {len(categories_data)} categories")
    print(f"   - {len(fans)} fans")
    print(f"   - {len(creators)} creators")
    print("   - Interactions (favorites, calls, searches)")

if __name__ == '__main__':
    seed_database()

