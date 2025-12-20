"""
Flask API for Fancall Recommendation System
"""
from flask import Flask, jsonify, request
from flask_cors import CORS
from database import init_db, get_session
from recommendation_engine import RecommendationEngine
from csv_loader import CSVDataLoader
from datetime import datetime
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend

# Initialize database
db_path = os.getenv('DB_PATH', 'fancall.db')
engine = init_db(db_path)

# Auto-load data from CSV if database is empty
def check_and_load_data():
    """Check if database needs to be populated from CSV"""
    session = get_session(engine)
    from database import User
    user_count = session.query(User).count()
    session.close()
    
    if user_count == 0:
        print("📊 Database is empty. Loading data from CSV...")
        loader = CSVDataLoader(db_path)
        try:
            csv_path = os.path.join(os.path.dirname(__file__), 'User Data.csv')
            if os.path.exists(csv_path):
                loader.load_all_data(csv_path, generate_interactions=True)
            else:
                print(f"⚠️  CSV file not found at {csv_path}")
        finally:
            loader.close()

# Load data on startup
check_and_load_data()

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'message': 'Fancall Recommendation API is running'})

@app.route('/api/recommendations/<int:fan_id>', methods=['GET'])
def get_recommendations(fan_id):
    """
    Get personalized recommendations for a fan
    
    Query params:
    - limit: Number of recommendations (default: 20)
    - cold_start: Use cold-start logic for new users (default: false)
    """
    try:
        session = get_session(engine)
        engine_instance = RecommendationEngine(session)
        
        limit = request.args.get('limit', 20, type=int)
        cold_start = request.args.get('cold_start', 'false').lower() == 'true'
        
        if cold_start:
            recommendations = engine_instance.get_cold_start_recommendations(fan_id, limit)
        else:
            recommendations = engine_instance.get_recommendations(fan_id, limit)
        
        session.close()
        
        return jsonify({
            'success': True,
            'fan_id': fan_id,
            'count': len(recommendations),
            'recommendations': recommendations
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/fan/<int:fan_id>', methods=['GET'])
def get_fan_info(fan_id):
    """Get fan information"""
    try:
        from database import User, UserCategory, Category
        
        session = get_session(engine)
        fan = session.query(User).filter(User.id == fan_id, User.role_id == 2).first()
        
        if not fan:
            return jsonify({'success': False, 'error': 'Fan not found'}), 404
        
        categories = [{'id': uc.category_id, 'name': uc.category.category_name} 
                     for uc in fan.categories]
        
        session.close()
        
        return jsonify({
            'success': True,
            'fan': {
                'id': fan.id,
                'name': fan.name,
                'city': fan.city,
                'state': fan.state,
                'wallet_balance': fan.wallet_balance_inr,
                'categories': categories
            }
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/creators', methods=['GET'])
def get_creators():
    """Get all creators"""
    try:
        from database import User
        
        session = get_session(engine)
        creators = session.query(User).filter(User.role_id == 3).all()
        
        result = [{
            'id': c.id,
            'name': c.name,
            'city': c.city,
            'state': c.state,
            'audio_price': c.audio_call_price_inr_per_min,
            'video_price': c.video_call_price_inr_per_min,
            'instagram_handle': c.instagram_handle
        } for c in creators]
        
        session.close()
        
        return jsonify({
            'success': True,
            'count': len(result),
            'creators': result
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/categories', methods=['GET'])
def get_categories():
    """Get all categories"""
    try:
        from database import Category
        
        session = get_session(engine)
        categories = session.query(Category).all()
        
        result = [{
            'id': cat.id,
            'name': cat.category_name
        } for cat in categories]
        
        session.close()
        
        return jsonify({
            'success': True,
            'count': len(result),
            'categories': result
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/categories/<int:category_id>/creators', methods=['GET'])
def get_creators_by_category(category_id):
    """Get creators in a specific category"""
    try:
        from database import User, CreatorCategory
        
        session = get_session(engine)
        creators = session.query(User).join(CreatorCategory).filter(
            User.role_id == 3,
            CreatorCategory.channel_category_id == category_id
        ).all()
        
        result = [{
            'id': c.id,
            'name': c.name,
            'city': c.city,
            'state': c.state,
            'audio_price': c.audio_call_price_inr_per_min,
            'video_price': c.video_call_price_inr_per_min,
            'instagram_handle': c.instagram_handle
        } for c in creators]
        
        session.close()
        
        return jsonify({
            'success': True,
            'category_id': category_id,
            'count': len(result),
            'creators': result
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/creators/add', methods=['POST'])
def add_creator():
    """Add a new Instagram creator"""
    try:
        from database import User, CreatorCategory
        from datetime import datetime
        
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['name', 'audio_price', 'video_price', 'categories']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        session = get_session(engine)
        
        # Create new creator
        new_creator = User(
            name=data['name'],
            audio_call_price_inr_per_min=float(data['audio_price']),
            video_call_price_inr_per_min=float(data['video_price']),
            role_id=3,  # Creator
            city=data.get('city', ''),
            state=data.get('state', ''),
            instagram_handle=data.get('instagram_handle', '').lstrip('@'),
            wallet_balance_inr=0
        )
        
        session.add(new_creator)
        session.flush()  # Get the ID
        
        # Add categories
        category_ids = data['categories']
        if not isinstance(category_ids, list):
            category_ids = [category_ids]
        
        for cat_id in category_ids:
            creator_category = CreatorCategory(
                member_id=new_creator.id,
                channel_category_id=int(cat_id)
            )
            session.add(creator_category)
        
        session.commit()
        creator_id = new_creator.id
        session.close()
        
        return jsonify({
            'success': True,
            'message': 'Creator added successfully',
            'creator_id': creator_id
        }), 201
    
    except Exception as e:
        session.rollback()
        session.close()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    print("🚀 Starting Fancall Recommendation API...")
    print(f"📊 Database: {db_path}")
    print("🌐 API running on http://localhost:5000")
    app.run(debug=True, port=5000)

