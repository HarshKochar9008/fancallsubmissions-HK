"""
Recommendation Engine for Fancall
Hybrid approach combining multiple signals with clear explainability
"""
from sqlalchemy import func, and_, or_
from datetime import datetime, timedelta
from typing import List, Dict, Tuple
import math

class RecommendationEngine:
    """
    Enhanced Hybrid recommendation system that combines:
    1. Category matching (user interests → creator categories)
    2. Interaction signals (calls, favorites, searches)
    3. Location-based matching
    4. Recency and frequency scoring
    5. Age-based personalization
    6. Creator popularity & engagement metrics
    7. Price affordability & preferences
    8. Diversity & fairness
    9. Explainability
    """
    
    def __init__(self, db_session):
        self.session = db_session
        
    def get_recommendations(self, fan_id: int, limit: int = 20) -> List[Dict]:
        """
        Get personalized recommendations for a fan
        
        Returns list of creators with scores and explanations
        """
        # Get fan data
        from database import User
        
        fan = self.session.query(User).filter(User.id == fan_id, User.role_id == 2).first()
        if not fan:
            return []
        
        # Get all active creators (with pricing set)
        creators = self.session.query(User).filter(
            User.role_id == 3,
            (User.audio_call_price_inr_per_min > 0) | (User.video_call_price_inr_per_min > 0)
        ).all()
        
        # Score each creator
        scored_creators = []
        for creator in creators:
            score, reasons = self._score_creator(fan, creator)
            if score > 0:  # Only include creators with positive score
                # Get creator engagement metrics
                engagement = self._get_creator_engagement(creator)
                
                scored_creators.append({
                    'creator_id': creator.id,
                    'name': creator.name,
                    'score': score,
                    'reasons': reasons,
                    'city': creator.city,
                    'state': creator.state,
                    'audio_price': creator.audio_call_price_inr_per_min,
                    'video_price': creator.video_call_price_inr_per_min,
                    'total_calls': engagement['total_calls'],
                    'total_favorites': engagement['total_favorites'],
                    'popularity_score': engagement['popularity_score'],
                    'age': self._calculate_age(creator.dob) if creator.dob else None
                })
        
        # Apply diversity filter to ensure variety
        scored_creators = self._apply_diversity_filter(scored_creators, limit * 2)
        
        # Sort by score descending
        scored_creators.sort(key=lambda x: x['score'], reverse=True)
        
        # Return top N
        return scored_creators[:limit]
    
    def _score_creator(self, fan, creator) -> Tuple[float, List[str]]:
        """
        Enhanced scoring with multiple signals
        Returns: (score, list of explanation reasons)
        """
        score = 0.0
        reasons = []
        
        # 1. CATEGORY MATCHING (Base signal - 35% weight)
        category_score, category_reasons = self._category_match_score(fan, creator)
        score += category_score * 0.35
        reasons.extend(category_reasons)
        
        # 2. INTERACTION SIGNALS (Strong signal - 30% weight)
        interaction_score, interaction_reasons = self._interaction_score(fan, creator)
        score += interaction_score * 0.30
        reasons.extend(interaction_reasons)
        
        # 3. CREATOR POPULARITY & ENGAGEMENT (Moderate signal - 15% weight)
        popularity_score, popularity_reasons = self._popularity_score(creator)
        score += popularity_score * 0.15
        reasons.extend(popularity_reasons)
        
        # 4. LOCATION MATCHING (Moderate signal - 8% weight)
        location_score, location_reasons = self._location_score(fan, creator)
        score += location_score * 0.08
        reasons.extend(location_reasons)
        
        # 5. RECENCY & FREQUENCY (Moderate signal - 7% weight)
        recency_score, recency_reasons = self._recency_frequency_score(fan, creator)
        score += recency_score * 0.07
        reasons.extend(recency_reasons)
        
        # 6. AGE-BASED MATCHING (Small signal - 3% weight)
        age_score, age_reasons = self._age_match_score(fan, creator)
        score += age_score * 0.03
        reasons.extend(age_reasons)
        
        # 7. PRICE AFFORDABILITY & PREFERENCES (Small signal - 2% weight)
        price_score, price_reasons = self._price_score(fan, creator)
        score += price_score * 0.02
        reasons.extend(price_reasons)
        
        return round(score, 2), reasons
    
    def _category_match_score(self, fan, creator) -> Tuple[float, List[str]]:
        """Score based on category overlap"""
        
        # Get fan's selected categories
        fan_categories = {uc.category_id for uc in fan.categories}
        
        # Get creator's categories
        creator_categories = {cc.channel_category_id for cc in creator.creator_categories}
        
        # Calculate overlap
        overlap = fan_categories & creator_categories
        total_fan_categories = len(fan_categories) if fan_categories else 1
        
        if overlap:
            match_ratio = len(overlap) / total_fan_categories
            score = min(match_ratio * 100, 100)  # Cap at 100
            return score, [f"Matches {len(overlap)} of your interest categories"]
        
        return 0, []
    
    def _interaction_score(self, fan, creator) -> Tuple[float, List[str]]:
        """Score based on past interactions"""
        from database import CreatorCall, FanFavorite, FanRecentSearch
        
        score = 0.0
        reasons = []
        
        # Favorites (strongest signal)
        favorites = self.session.query(FanFavorite).filter(
            FanFavorite.user_id == fan.id,
            FanFavorite.creator_id == creator.id
        ).count()
        if favorites > 0:
            score += 50
            reasons.append("You've favorited this creator")
        
        # Call history
        calls = self.session.query(CreatorCall).filter(
            CreatorCall.user_id == fan.id,
            CreatorCall.celebrity_id == creator.id
        ).all()
        if calls:
            call_count = len(calls)
            total_duration = sum(c.duration_seconds for c in calls) / 60  # minutes
            score += min(call_count * 15 + total_duration * 2, 40)
            reasons.append(f"You've had {call_count} call(s) with this creator")
        
        # Search and profile visits
        searches = self.session.query(FanRecentSearch).filter(
            FanRecentSearch.user_id == fan.id,
            FanRecentSearch.celebrity_id == creator.id
        ).first()
        if searches:
            search_score = min(searches.search_count * 3 + searches.profile_visits_count * 5, 20)
            score += search_score
            if searches.profile_visits_count > 0:
                reasons.append(f"You've visited this profile {searches.profile_visits_count} time(s)")
        
        return min(score, 100), reasons
    
    def _location_score(self, fan, creator) -> Tuple[float, List[str]]:
        """Score based on location matching"""
        score = 0.0
        reasons = []
        
        if fan.city and creator.city:
            if fan.city.lower() == creator.city.lower():
                score = 30
                reasons.append("Same city as you")
            elif fan.state and creator.state and fan.state.lower() == creator.state.lower():
                score = 15
                reasons.append("Same state as you")
        
        return score, reasons
    
    def _recency_frequency_score(self, fan, creator) -> Tuple[float, List[str]]:
        """Score based on recency and frequency of interactions"""
        from database import CreatorCall, FanRecentSearch
        
        score = 0.0
        reasons = []
        
        # Most recent call
        recent_call = self.session.query(CreatorCall).filter(
            CreatorCall.user_id == fan.id,
            CreatorCall.celebrity_id == creator.id
        ).order_by(CreatorCall.call_datetime.desc()).first()
        
        if recent_call:
            days_ago = (datetime.now() - recent_call.call_datetime).days
            if days_ago <= 7:
                score += 20
                reasons.append("Recently called this creator")
            elif days_ago <= 30:
                score += 10
                reasons.append("Called this creator recently")
        
        # Recent profile visit
        recent_search = self.session.query(FanRecentSearch).filter(
            FanRecentSearch.user_id == fan.id,
            FanRecentSearch.celebrity_id == creator.id
        ).first()
        
        if recent_search and recent_search.last_profile_visit_date:
            days_ago = (datetime.now() - recent_search.last_profile_visit_date).days
            if days_ago <= 3:
                score += 15
                reasons.append("Recently viewed this profile")
        
        return min(score, 100), reasons
    
    def _price_score(self, fan, creator) -> Tuple[float, List[str]]:
        """Enhanced price scoring based on affordability and preferences"""
        score = 0.0
        reasons = []
        
        if fan.wallet_balance_inr > 0:
            # Check if fan can afford at least 5 minutes of audio call
            min_price = creator.audio_call_price_inr_per_min or creator.video_call_price_inr_per_min or 0
            if min_price > 0:
                affordable_minutes = fan.wallet_balance_inr / min_price
                if affordable_minutes >= 10:
                    score = 30
                    reasons.append("Well within your budget")
                elif affordable_minutes >= 5:
                    score = 20
                    reasons.append("Within your budget")
                elif affordable_minutes >= 1:
                    score = 10
                    reasons.append("Affordable for short calls")
        
        # Bonus for reasonable pricing (not too expensive, not too cheap)
        audio_price = creator.audio_call_price_inr_per_min or 0
        if 10 <= audio_price <= 50:  # Reasonable price range
            score += 5
        
        return min(score, 100), reasons
    
    def _popularity_score(self, creator) -> Tuple[float, List[str]]:
        """Score based on creator popularity and engagement"""
        from database import CreatorCall, FanFavorite, FanRecentSearch
        
        # Total calls received
        total_calls = self.session.query(CreatorCall).filter(
            CreatorCall.celebrity_id == creator.id
        ).count()
        
        # Total favorites
        total_favorites = self.session.query(FanFavorite).filter(
            FanFavorite.creator_id == creator.id
        ).count()
        
        # Total profile visits
        total_visits = self.session.query(FanRecentSearch).filter(
            FanRecentSearch.celebrity_id == creator.id
        ).with_entities(
            func.sum(FanRecentSearch.profile_visits_count)
        ).scalar() or 0
        
        # Calculate popularity score (0-100)
        score = min((total_calls * 2 + total_favorites * 5 + total_visits * 0.5), 100)
        
        reasons = []
        if total_calls > 50:
            reasons.append("Highly popular creator")
        elif total_calls > 20:
            reasons.append("Popular creator")
        elif total_favorites > 10:
            reasons.append("Well-liked creator")
        
        return score, reasons
    
    def _age_match_score(self, fan, creator) -> Tuple[float, List[str]]:
        """Score based on age similarity (similar age groups may have similar interests)"""
        score = 0.0
        reasons = []
        
        fan_age = self._calculate_age(fan.dob) if fan.dob else None
        creator_age = self._calculate_age(creator.dob) if creator.dob else None
        
        if fan_age and creator_age:
            age_diff = abs(fan_age - creator_age)
            if age_diff <= 5:
                score = 20
                reasons.append("Similar age group")
            elif age_diff <= 10:
                score = 10
        
        return score, reasons
    
    def _calculate_age(self, dob) -> int:
        """Calculate age from date of birth"""
        if not dob:
            return None
        today = datetime.now()
        age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
        return age
    
    def _get_creator_engagement(self, creator) -> Dict:
        """Get creator engagement metrics"""
        from database import CreatorCall, FanFavorite
        
        total_calls = self.session.query(CreatorCall).filter(
            CreatorCall.celebrity_id == creator.id
        ).count()
        
        total_favorites = self.session.query(FanFavorite).filter(
            FanFavorite.creator_id == creator.id
        ).count()
        
        # Popularity score (0-100)
        popularity_score = min((total_calls * 2 + total_favorites * 5), 100)
        
        return {
            'total_calls': total_calls,
            'total_favorites': total_favorites,
            'popularity_score': popularity_score
        }
    
    def _apply_diversity_filter(self, creators: List[Dict], min_pool: int) -> List[Dict]:
        """
        Apply diversity filter to ensure recommendations span multiple categories
        Prevents all recommendations from being in the same category
        """
        if len(creators) < min_pool:
            return creators
        
        from database import User, CreatorCategory
        
        # Group creators by their primary category
        categorized = {}
        uncategorized = []
        
        for creator in creators:
            creator_obj = self.session.query(User).filter(User.id == creator['creator_id']).first()
            if creator_obj:
                categories = [cc.channel_category_id for cc in creator_obj.creator_categories]
                if categories:
                    primary_cat = categories[0]  # Use first category
                    if primary_cat not in categorized:
                        categorized[primary_cat] = []
                    categorized[primary_cat].append(creator)
                else:
                    uncategorized.append(creator)
        
        # Ensure diversity: take top creators from each category
        diverse_creators = []
        max_per_category = max(3, min_pool // max(len(categorized), 1))
        
        for cat_id, cat_creators in categorized.items():
            diverse_creators.extend(cat_creators[:max_per_category])
        
        # Add uncategorized creators
        diverse_creators.extend(uncategorized)
        
        # Remove duplicates while preserving order
        seen = set()
        result = []
        for creator in diverse_creators:
            if creator['creator_id'] not in seen:
                seen.add(creator['creator_id'])
                result.append(creator)
        
        return result
    
    def get_cold_start_recommendations(self, fan_id: int, limit: int = 20) -> List[Dict]:
        """
        Cold-start recommendations for new users with no interaction history
        Based on category preferences and popular creators
        """
        from database import User, CreatorCategory
        
        fan = self.session.query(User).filter(User.id == fan_id, User.role_id == 2).first()
        if not fan:
            return []
        
        # Get fan's categories
        fan_categories = {uc.category_id for uc in fan.categories}
        
        if not fan_categories:
            # No categories selected - return popular creators
            return self._get_popular_creators(limit)
        
        # Find creators in fan's categories
        creators = self.session.query(User).join(CreatorCategory).filter(
            User.role_id == 3,
            CreatorCategory.channel_category_id.in_(fan_categories)
        ).distinct().limit(limit * 2).all()
        
        # Score by popularity (call count)
        from database import CreatorCall
        scored = []
        for creator in creators:
            call_count = self.session.query(CreatorCall).filter(
                CreatorCall.celebrity_id == creator.id
            ).count()
            
            # Match categories
            creator_cats = {cc.channel_category_id for cc in creator.creator_categories}
            category_match = len(fan_categories & creator_cats)
            
            score = call_count * 2 + category_match * 10
            
            scored.append({
                'creator_id': creator.id,
                'name': creator.name,
                'score': score,
                'reasons': [f"Popular in your interest categories ({category_match} matches)"],
                'city': creator.city,
                'state': creator.state,
                'audio_price': creator.audio_call_price_inr_per_min,
                'video_price': creator.video_call_price_inr_per_min
            })
        
        scored.sort(key=lambda x: x['score'], reverse=True)
        return scored[:limit]
    
    def _get_popular_creators(self, limit: int) -> List[Dict]:
        """Get most popular creators by call count"""
        from database import User, CreatorCall
        
        creators = self.session.query(
            User,
            func.count(CreatorCall.id).label('call_count')
        ).join(
            CreatorCall, User.id == CreatorCall.celebrity_id
        ).filter(
            User.role_id == 3
        ).group_by(User.id).order_by(
            func.count(CreatorCall.id).desc()
        ).limit(limit).all()
        
        return [{
            'creator_id': creator.id,
            'name': creator.name,
            'score': call_count,
            'reasons': ["Popular creator"],
            'city': creator.city,
            'state': creator.state,
            'audio_price': creator.audio_call_price_inr_per_min,
            'video_price': creator.video_call_price_inr_per_min
        } for creator, call_count in creators]

