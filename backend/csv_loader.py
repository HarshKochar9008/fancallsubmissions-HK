"""
Dynamic CSV Data Loader for Fancall Recommendation System
Loads data from CSV files and populates the database
"""
import csv
import os
from datetime import datetime
from database import (
    init_db, get_session, User, Category, UserCategory, 
    CreatorCategory, CreatorCall, FanFavorite, FanRecentSearch
)
import random

class CSVDataLoader:
    """Load data from CSV files into the database"""
    
    def __init__(self, db_path='fancall.db'):
        self.engine = init_db(db_path)
        self.session = get_session(self.engine)
        
    def load_user_data(self, csv_path='User Data.csv'):
        """Load user data from CSV"""
        print(f"📊 Loading user data from {csv_path}...")
        
        if not os.path.exists(csv_path):
            print(f"⚠️  File {csv_path} not found. Skipping user data load.")
            return
        
        # Clear existing users
        self.session.query(User).delete()
        
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            users_loaded = 0
            
            for row in reader:
                try:
                    # Parse date of birth
                    dob = None
                    if row.get('dob'):
                        try:
                            dob = datetime.strptime(row['dob'], '%Y-%m-%d')
                        except:
                            pass
                    
                    # Parse prices (creators only)
                    video_price = None
                    audio_price = None
                    if row.get('video_call_price_inr_per_min'):
                        try:
                            video_price = float(row['video_call_price_inr_per_min'])
                        except:
                            pass
                    if row.get('audio_call_price_inr_per_min'):
                        try:
                            audio_price = float(row['audio_call_price_inr_per_min'])
                        except:
                            pass
                    
                    # Parse wallet balance
                    wallet = 0
                    if row.get('wallet_balance_inr'):
                        try:
                            wallet = float(row['wallet_balance_inr'])
                        except:
                            pass
                    
                    # Fetch name directly from CSV - no modifications or random generation
                    creator_name = row['name'].strip() if row.get('name') else ''
                    
                    user = User(
                        id=int(row['id']),
                        name=creator_name,  # Use name directly from CSV file
                        dob=dob,
                        video_call_price_inr_per_min=video_price or 0,
                        audio_call_price_inr_per_min=audio_price or 0,
                        role_id=int(row['role_id']),
                        state=row.get('state', ''),
                        city=row.get('city', ''),
                        wallet_balance_inr=wallet
                    )
                    self.session.add(user)
                    users_loaded += 1
                    
                except Exception as e:
                    print(f"⚠️  Error loading user {row.get('id', 'unknown')}: {e}")
                    continue
            
            self.session.commit()
            print(f"✅ Loaded {users_loaded} users")
    
    def generate_categories(self):
        """Generate default categories if not exist"""
        print("📂 Generating categories...")
        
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
            "Food & Cooking",
            "Business & Entrepreneurship",
            "Art & Design",
            "Sports",
            "Entertainment",
            "Science & Learning"
        ]
        
        # Check if categories exist
        existing = self.session.query(Category).count()
        if existing > 0:
            print(f"✅ Categories already exist ({existing} categories)")
            return
        
        for cat_name in categories_data:
            category = Category(category_name=cat_name)
            self.session.add(category)
        
        self.session.commit()
        print(f"✅ Generated {len(categories_data)} categories")
    
    def generate_user_categories(self, fans_per_category_min=3, fans_per_category_max=8):
        """Generate category preferences for fans"""
        print("🎯 Generating fan category preferences...")
        
        # Clear existing
        self.session.query(UserCategory).delete()
        
        fans = self.session.query(User).filter(User.role_id == 2).all()
        categories = self.session.query(Category).all()
        
        if not categories:
            print("⚠️  No categories found. Run generate_categories() first.")
            return
        
        preferences_created = 0
        for fan in fans:
            # Each fan selects 5-7 random categories
            num_categories = random.randint(5, 7)
            selected_categories = random.sample(categories, min(num_categories, len(categories)))
            
            for category in selected_categories:
                user_cat = UserCategory(user_id=fan.id, category_id=category.id)
                self.session.add(user_cat)
                preferences_created += 1
        
        self.session.commit()
        print(f"✅ Created {preferences_created} fan category preferences")
    
    def generate_creator_categories(self):
        """Generate category assignments for creators"""
        print("👑 Generating creator category assignments...")
        
        # Clear existing
        self.session.query(CreatorCategory).delete()
        
        creators = self.session.query(User).filter(User.role_id == 3).all()
        categories = self.session.query(Category).all()
        
        if not categories:
            print("⚠️  No categories found. Run generate_categories() first.")
            return
        
        assignments_created = 0
        for creator in creators:
            # Each creator belongs to 1-3 categories
            num_categories = random.randint(1, 3)
            selected_categories = random.sample(categories, min(num_categories, len(categories)))
            
            for category in selected_categories:
                creator_cat = CreatorCategory(member_id=creator.id, channel_category_id=category.id)
                self.session.add(creator_cat)
                assignments_created += 1
        
        self.session.commit()
        print(f"✅ Created {assignments_created} creator category assignments")
    
    def generate_interactions(self, interaction_rate=0.3):
        """Generate realistic interaction data (calls, favorites, searches)"""
        print("💬 Generating interaction data...")
        
        # Clear existing
        self.session.query(FanRecentSearch).delete()
        self.session.query(FanFavorite).delete()
        self.session.query(CreatorCall).delete()
        
        fans = self.session.query(User).filter(User.role_id == 2).all()
        creators = self.session.query(User).filter(User.role_id == 3).all()
        
        if not fans or not creators:
            print("⚠️  Need both fans and creators to generate interactions")
            return
        
        favorites_created = 0
        calls_created = 0
        searches_created = 0
        
        for fan in fans:
            # Each fan interacts with 20-40% of creators
            num_interactions = max(1, int(len(creators) * interaction_rate))
            interacted_creators = random.sample(creators, min(num_interactions, len(creators)))
            
            for creator in interacted_creators:
                # 30% chance of favorite
                if random.random() < 0.3:
                    fav = FanFavorite(user_id=fan.id, creator_id=creator.id)
                    self.session.add(fav)
                    favorites_created += 1
                
                # 20% chance of call
                if random.random() < 0.2:
                    call_date = datetime.now() - random.randint(1, 90).days
                    call = CreatorCall(
                        user_id=fan.id,
                        celebrity_id=creator.id,
                        call_type=random.choice(['Audio', 'Video']),
                        call_datetime=call_date,
                        duration_seconds=random.randint(60, 600)
                    )
                    self.session.add(call)
                    calls_created += 1
                
                # 60% chance of search/profile visit
                if random.random() < 0.6:
                    search = FanRecentSearch(
                        user_id=fan.id,
                        celebrity_id=creator.id,
                        search_count=random.randint(1, 5),
                        profile_visits_count=random.randint(0, 3),
                        last_profile_visit_date=datetime.now() - random.randint(0, 30).days
                    )
                    self.session.add(search)
                    searches_created += 1
        
        self.session.commit()
        print(f"✅ Generated interactions:")
        print(f"   - {favorites_created} favorites")
        print(f"   - {calls_created} calls")
        print(f"   - {searches_created} search records")
    
    def load_all_data(self, user_csv_path='User Data.csv', generate_interactions=True):
        """Load all data in correct order"""
        print("🚀 Starting complete data load...")
        
        # 1. Load users
        self.load_user_data(user_csv_path)
        
        # 2. Generate categories
        self.generate_categories()
        
        # 3. Generate fan preferences
        self.generate_user_categories()
        
        # 4. Generate creator categories
        self.generate_creator_categories()
        
        # 5. Generate interactions (optional)
        if generate_interactions:
            self.generate_interactions()
        
        print("✅ Data loading complete!")
        
        # Print summary
        self.print_summary()
    
    def print_summary(self):
        """Print database summary"""
        fans = self.session.query(User).filter(User.role_id == 2).count()
        creators = self.session.query(User).filter(User.role_id == 3).count()
        categories = self.session.query(Category).count()
        user_cats = self.session.query(UserCategory).count()
        creator_cats = self.session.query(CreatorCategory).count()
        calls = self.session.query(CreatorCall).count()
        favorites = self.session.query(FanFavorite).count()
        searches = self.session.query(FanRecentSearch).count()
        
        print("\n📊 Database Summary:")
        print(f"   👥 Fans: {fans}")
        print(f"   👑 Creators: {creators}")
        print(f"   📂 Categories: {categories}")
        print(f"   🎯 Fan Preferences: {user_cats}")
        print(f"   🏷️  Creator Categories: {creator_cats}")
        print(f"   📞 Calls: {calls}")
        print(f"   ⭐ Favorites: {favorites}")
        print(f"   🔍 Searches: {searches}")
    
    def close(self):
        """Close database session"""
        self.session.close()

if __name__ == '__main__':
    loader = CSVDataLoader()
    try:
        loader.load_all_data('User Data.csv', generate_interactions=True)
    finally:
        loader.close()

