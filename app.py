from flask import Flask, render_template, request, redirect, url_for, session, flash
from textblob import TextBlob
from collections import Counter, defaultdict
from datetime import datetime, timedelta
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import json
import random
import csv

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # For session management

# Sample menu data with enhanced features for AI
MENU = [
    # Main Course
    {"id": 1, "name": "Margherita Pizza", "price": 12.0, "category": "Main Course", "ingredients": ["cheese", "tomato", "dough", "basil"], "tags": ["italian", "popular", "cheese", "vegetarian"], "calories": 300},
    {"id": 2, "name": "Pepperoni Pizza", "price": 14.0, "category": "Main Course", "ingredients": ["cheese", "tomato", "dough", "pepperoni"], "tags": ["italian", "popular", "meat"], "calories": 350},
    {"id": 3, "name": "BBQ Chicken Pizza", "price": 16.0, "category": "Main Course", "ingredients": ["cheese", "bbq sauce", "chicken", "onion"], "tags": ["american", "bbq", "chicken"], "calories": 380},
    {"id": 4, "name": "Classic Burger", "price": 10.0, "category": "Main Course", "ingredients": ["beef", "bun", "lettuce", "tomato", "onion"], "tags": ["american", "fast-food", "meat"], "calories": 450},
    {"id": 5, "name": "Cheese Burger", "price": 11.0, "category": "Main Course", "ingredients": ["beef", "cheese", "bun", "lettuce", "tomato"], "tags": ["american", "cheese", "meat"], "calories": 480},
    {"id": 6, "name": "Chicken Burger", "price": 9.5, "category": "Main Course", "ingredients": ["chicken", "bun", "lettuce", "mayo"], "tags": ["american", "chicken", "healthy"], "calories": 380},
    {"id": 7, "name": "Spaghetti Carbonara", "price": 13.0, "category": "Main Course", "ingredients": ["pasta", "eggs", "cheese", "bacon", "black pepper"], "tags": ["italian", "pasta", "creamy"], "calories": 420},
    {"id": 8, "name": "Spaghetti Bolognese", "price": 12.0, "category": "Main Course", "ingredients": ["pasta", "beef", "tomato sauce", "onion", "garlic"], "tags": ["italian", "pasta", "meat"], "calories": 400},
    {"id": 9, "name": "Fettuccine Alfredo", "price": 14.0, "category": "Main Course", "ingredients": ["pasta", "cream", "cheese", "butter", "parsley"], "tags": ["italian", "pasta", "creamy", "vegetarian"], "calories": 450},
    {"id": 10, "name": "Grilled Salmon", "price": 18.0, "category": "Main Course", "ingredients": ["salmon", "lemon", "herbs", "olive oil"], "tags": ["seafood", "healthy", "grilled"], "calories": 320},
    {"id": 11, "name": "Chicken Tikka Masala", "price": 15.0, "category": "Main Course", "ingredients": ["chicken", "yogurt", "spices", "tomato", "cream"], "tags": ["indian", "spicy", "chicken"], "calories": 380},
    {"id": 12, "name": "Beef Stir Fry", "price": 16.0, "category": "Main Course", "ingredients": ["beef", "vegetables", "soy sauce", "ginger", "garlic"], "tags": ["asian", "stir-fry", "beef"], "calories": 350},
    
    # Appetizers
    {"id": 13, "name": "Chicken Wings", "price": 8.0, "category": "Appetizers", "ingredients": ["chicken", "hot sauce", "butter", "celery"], "tags": ["spicy", "finger-food", "popular"], "calories": 280},
    {"id": 14, "name": "Mozzarella Sticks", "price": 7.0, "category": "Appetizers", "ingredients": ["mozzarella", "breadcrumbs", "marinara"], "tags": ["cheese", "fried", "vegetarian"], "calories": 220},
    {"id": 15, "name": "Bruschetta", "price": 6.0, "category": "Appetizers", "ingredients": ["bread", "tomato", "basil", "olive oil"], "tags": ["italian", "fresh", "vegetarian"], "calories": 150},
    {"id": 16, "name": "Spring Rolls", "price": 8.0, "category": "Appetizers", "ingredients": ["vegetables", "rice paper", "dipping sauce"], "tags": ["asian", "vegetarian", "fresh"], "calories": 180},
    {"id": 17, "name": "Nachos", "price": 9.0, "category": "Appetizers", "ingredients": ["tortilla chips", "cheese", "jalapenos", "sour cream"], "tags": ["mexican", "cheese", "spicy"], "calories": 320},
    {"id": 18, "name": "Garlic Bread", "price": 4.0, "category": "Appetizers", "ingredients": ["bread", "garlic", "butter", "parsley"], "tags": ["italian", "garlic", "vegetarian"], "calories": 180},
    
    # Salads
    {"id": 19, "name": "Caesar Salad", "price": 8.0, "category": "Salads", "ingredients": ["lettuce", "croutons", "parmesan", "caesar dressing"], "tags": ["healthy", "fresh", "classic"], "calories": 200},
    {"id": 20, "name": "Greek Salad", "price": 9.0, "category": "Salads", "ingredients": ["cucumber", "tomato", "olives", "feta", "olive oil"], "tags": ["mediterranean", "fresh", "vegetarian"], "calories": 180},
    {"id": 21, "name": "Garden Salad", "price": 7.0, "category": "Salads", "ingredients": ["mixed greens", "tomato", "cucumber", "carrots"], "tags": ["healthy", "vegetarian", "fresh"], "calories": 120},
    {"id": 22, "name": "Cobb Salad", "price": 12.0, "category": "Salads", "ingredients": ["lettuce", "chicken", "bacon", "eggs", "avocado"], "tags": ["protein", "healthy", "filling"], "calories": 350},
    {"id": 23, "name": "Asian Salad", "price": 10.0, "category": "Salads", "ingredients": ["cabbage", "carrots", "peanuts", "sesame dressing"], "tags": ["asian", "crunchy", "vegetarian"], "calories": 220},
    {"id": 24, "name": "Quinoa Bowl", "price": 11.0, "category": "Salads", "ingredients": ["quinoa", "vegetables", "chickpeas", "lemon"], "tags": ["healthy", "protein", "vegetarian"], "calories": 280},
    
    # Drinks
    {"id": 25, "name": "Coca Cola", "price": 2.5, "category": "Drinks", "ingredients": ["soda", "sugar", "caffeine"], "tags": ["beverage", "sweet", "carbonated"], "calories": 150},
    {"id": 26, "name": "Pepsi", "price": 2.5, "category": "Drinks", "ingredients": ["soda", "sugar", "caffeine"], "tags": ["beverage", "sweet", "carbonated"], "calories": 150},
    {"id": 27, "name": "Sprite", "price": 2.5, "category": "Drinks", "ingredients": ["soda", "sugar", "lemon-lime"], "tags": ["beverage", "sweet", "carbonated"], "calories": 140},
    {"id": 28, "name": "Orange Juice", "price": 3.0, "category": "Drinks", "ingredients": ["orange", "vitamin c"], "tags": ["juice", "healthy", "fresh"], "calories": 110},
    {"id": 29, "name": "Apple Juice", "price": 3.0, "category": "Drinks", "ingredients": ["apple", "natural"], "tags": ["juice", "healthy", "fresh"], "calories": 120},
    {"id": 30, "name": "Iced Tea", "price": 2.0, "category": "Drinks", "ingredients": ["tea", "lemon", "sugar"], "tags": ["beverage", "refreshing", "natural"], "calories": 80},
    {"id": 31, "name": "Coffee", "price": 3.5, "category": "Drinks", "ingredients": ["coffee beans", "water"], "tags": ["hot", "caffeine", "morning"], "calories": 5},
    {"id": 32, "name": "Hot Chocolate", "price": 4.0, "category": "Drinks", "ingredients": ["chocolate", "milk", "marshmallows"], "tags": ["hot", "sweet", "comfort"], "calories": 200},
    
    # Desserts
    {"id": 33, "name": "Chocolate Cake", "price": 6.0, "category": "Desserts", "ingredients": ["chocolate", "flour", "eggs", "sugar"], "tags": ["sweet", "chocolate", "popular"], "calories": 350},
    {"id": 34, "name": "Cheesecake", "price": 7.0, "category": "Desserts", "ingredients": ["cream cheese", "graham crackers", "sugar"], "tags": ["sweet", "creamy", "classic"], "calories": 400},
    {"id": 35, "name": "Ice Cream", "price": 4.0, "category": "Desserts", "ingredients": ["cream", "sugar", "vanilla"], "tags": ["sweet", "dessert", "cold"], "calories": 200},
    {"id": 36, "name": "Tiramisu", "price": 8.0, "category": "Desserts", "ingredients": ["coffee", "mascarpone", "ladyfingers", "cocoa"], "tags": ["italian", "coffee", "elegant"], "calories": 320},
    {"id": 37, "name": "Apple Pie", "price": 5.0, "category": "Desserts", "ingredients": ["apples", "pastry", "cinnamon", "sugar"], "tags": ["american", "fruit", "traditional"], "calories": 280},
    {"id": 38, "name": "Brownie", "price": 4.5, "category": "Desserts", "ingredients": ["chocolate", "flour", "eggs", "nuts"], "tags": ["chocolate", "rich", "popular"], "calories": 250},
]

ORDERS = []  # In-memory storage for orders
FEEDBACKS = []  # Store feedback and sentiment
USER_PROFILES = {}  # Store user preferences and behavior

# AI Models and Data Structures
item_similarity_matrix = None
user_item_matrix = None

def initialize_ai_models():
    """Initialize AI models for recommendations"""
    global item_similarity_matrix, user_item_matrix
    
    try:
        # Create item similarity matrix using content-based filtering
        item_features = []
        for item in MENU:
            # Combine ingredients, tags, and category for feature vector
            features = ' '.join(item['ingredients'] + item['tags'] + [item['category']])
            item_features.append(features)
        
        # Create TF-IDF vectors for items
        tfidf = TfidfVectorizer(stop_words='english')
        tfidf_matrix = tfidf.fit_transform(item_features)
        
        # Calculate cosine similarity between items
        item_similarity_matrix = cosine_similarity(tfidf_matrix, tfidf_matrix)
        
        # Initialize user-item matrix
        user_item_matrix = defaultdict(lambda: defaultdict(int))
        
        print("AI models initialized successfully!")
    except Exception as e:
        print(f"Error initializing AI models: {e}")
        # Set fallback values
        item_similarity_matrix = None
        user_item_matrix = defaultdict(lambda: defaultdict(int))

def get_content_based_recommendations(item_id, n_recommendations=3):
    """
    AI: Content-based filtering using item similarity
    """
    if item_similarity_matrix is None:
        try:
            initialize_ai_models()
        except:
            return []
    
    if item_similarity_matrix is None:
        return []
    
    # Get similarity scores for the item
    item_idx = item_id - 1  # Convert to 0-based index
    if item_idx >= len(item_similarity_matrix):
        return []
    
    try:
        similarity_scores = list(enumerate(item_similarity_matrix[item_idx]))
        similarity_scores = sorted(similarity_scores, key=lambda x: x[1], reverse=True)
        
        # Get top similar items (excluding the item itself)
        similar_items = []
        for idx, score in similarity_scores[1:n_recommendations+1]:
            if score > 0:  # Only include items with some similarity
                similar_items.append({
                    'id': MENU[idx]['id'],
                    'name': MENU[idx]['name'],
                    'price': MENU[idx]['price'],
                    'category': MENU[idx]['category'],
                    'similarity_score': round(score, 3)
                })
        
        return similar_items
    except Exception as e:
        print(f"Error in content-based recommendations: {e}")
        return []

def get_collaborative_filtering_recommendations(user_id, n_recommendations=3):
    """
    AI: Collaborative filtering - "Users who ordered X also ordered Y"
    """
    if not ORDERS:
        return []
    
    # Build user-item matrix
    user_item_counts = defaultdict(lambda: defaultdict(int))
    for order in ORDERS:
        if 'user_id' in order:
            for item in order['items']:
                user_item_counts[order['user_id']][item['id']] += item['qty']
    
    # Find similar users
    if user_id not in user_item_counts:
        return []
    
    user_similarities = {}
    current_user_items = set(user_item_counts[user_id].keys())
    
    for other_user, other_items in user_item_counts.items():
        if other_user != user_id:
            other_user_items = set(other_items.keys())
            # Calculate Jaccard similarity
            intersection = len(current_user_items & other_user_items)
            union = len(current_user_items | other_user_items)
            if union > 0:
                similarity = intersection / union
                user_similarities[other_user] = similarity
    
    # Get recommendations from similar users
    recommendations = defaultdict(float)
    for similar_user, similarity in sorted(user_similarities.items(), key=lambda x: x[1], reverse=True)[:5]:
        for item_id, count in user_item_counts[similar_user].items():
            if item_id not in current_user_items:  # Don't recommend items user already ordered
                recommendations[item_id] += similarity * count
    
    # Get top recommendations
    top_recommendations = []
    for item_id, score in sorted(recommendations.items(), key=lambda x: x[1], reverse=True)[:n_recommendations]:
        menu_item = next((item for item in MENU if item['id'] == item_id), None)
        if menu_item:
            top_recommendations.append({
                'id': menu_item['id'],
                'name': menu_item['name'],
                'price': menu_item['price'],
                'category': menu_item['category'],
                'collaborative_score': round(score, 3)
            })
    
    return top_recommendations

def get_personalized_recommendations(user_id, n_recommendations=5):
    """
    AI: Hybrid recommendation system combining multiple AI approaches
    """
    recommendations = []
    
    # Get user's recent orders for context
    user_recent_orders = []
    for order in ORDERS:
        if 'user_id' in order and order['user_id'] == user_id:
            user_recent_orders.extend(order['items'])
    
    if user_recent_orders:
        # Get content-based recommendations based on recent orders
        recent_item_ids = [item['id'] for item in user_recent_orders[-3:]]  # Last 3 items
        for item_id in recent_item_ids:
            content_recs = get_content_based_recommendations(item_id, 2)
            recommendations.extend(content_recs)
    
    # Get collaborative filtering recommendations
    collab_recs = get_collaborative_filtering_recommendations(user_id, 3)
    recommendations.extend(collab_recs)
    
    # Remove duplicates and sort by combined score
    unique_recs = {}
    for rec in recommendations:
        if rec['id'] not in unique_recs:
            unique_recs[rec['id']] = rec
        else:
            # Combine scores if item appears multiple times
            existing = unique_recs[rec['id']]
            if 'similarity_score' in rec and 'similarity_score' in existing:
                existing['similarity_score'] = max(existing['similarity_score'], rec['similarity_score'])
            if 'collaborative_score' in rec and 'collaborative_score' in existing:
                existing['collaborative_score'] = max(existing['collaborative_score'], rec['collaborative_score'])
    
    # Sort by combined score and return top recommendations
    sorted_recs = sorted(unique_recs.values(), 
                        key=lambda x: (x.get('similarity_score', 0) + x.get('collaborative_score', 0)), 
                        reverse=True)
    
    return sorted_recs[:n_recommendations]

def analyze_sentiment_ai(feedback_text):
    """
    AI: Advanced sentiment analysis with emotion detection
    """
    try:
        blob = TextBlob(feedback_text)
        
        # Get sentiment values safely
        sentiment_obj = blob.sentiment
        polarity = getattr(sentiment_obj, 'polarity', 0)
        subjectivity = getattr(sentiment_obj, 'subjectivity', 0)
        
        # Enhanced sentiment classification
        if polarity > 0.3:
            sentiment = 'Very Positive'
            emotion = 'Happy'
        elif polarity > 0.1:
            sentiment = 'Positive'
            emotion = 'Satisfied'
        elif polarity < -0.3:
            sentiment = 'Very Negative'
            emotion = 'Angry'
        elif polarity < -0.1:
            sentiment = 'Negative'
            emotion = 'Disappointed'
        else:
            sentiment = 'Neutral'
            emotion = 'Indifferent'
        
        # Extract keywords for insights (simplified approach)
        words = str(blob).lower().split()
        positive_words = []
        negative_words = []
        
        # Simple keyword detection
        positive_keywords = ['good', 'great', 'excellent', 'amazing', 'love', 'perfect', 'delicious', 'wonderful']
        negative_keywords = ['bad', 'terrible', 'awful', 'hate', 'disgusting', 'horrible', 'worst']
        
        for word in words:
            if word in positive_keywords:
                positive_words.append(word)
            elif word in negative_keywords:
                negative_words.append(word)
        
        return {
            'sentiment': sentiment,
            'emotion': emotion,
            'polarity': round(polarity, 3),
            'subjectivity': round(subjectivity, 3),
            'positive_keywords': positive_words[:3],
            'negative_keywords': negative_words[:3],
            'confidence': round(abs(polarity) + subjectivity, 3)
        }
    except Exception as e:
        return {
            'sentiment': 'Neutral',
            'emotion': 'Unknown',
            'polarity': 0,
            'subjectivity': 0,
            'positive_keywords': [],
            'negative_keywords': [],
            'confidence': 0
        }

def predict_next_order(user_id):
    """
    AI: Predict what the user might order next based on patterns
    """
    if not ORDERS:
        return None
    
    # Get user's order history
    user_orders = [order for order in ORDERS if 'user_id' in order and order['user_id'] == user_id]
    
    if len(user_orders) < 2:
        return None
    
    # Analyze ordering patterns
    order_sequences = []
    for i in range(len(user_orders) - 1):
        current_items = [item['id'] for item in user_orders[i]['items']]
        next_items = [item['id'] for item in user_orders[i+1]['items']]
        order_sequences.append((current_items, next_items))
    
    # Find most common next items
    next_item_counts = Counter()
    for current, next_items in order_sequences:
        for item_id in next_items:
            next_item_counts[item_id] += 1
    
    if next_item_counts:
        most_likely_item_id = next_item_counts.most_common(1)[0][0]
        menu_item = next((item for item in MENU if item['id'] == most_likely_item_id), None)
        
        if menu_item:
            confidence = next_item_counts[most_likely_item_id] / len(order_sequences)
            return {
                'item': menu_item,
                'confidence': round(confidence, 3),
                'reason': f"Based on {len(order_sequences)} previous ordering patterns"
            }
    
    return None

def get_ai_insights():
    """
    AI: Generate intelligent insights from data
    """
    if not ORDERS:
        return []
    
    insights = []
    
    # Analyze ordering patterns
    item_combinations = defaultdict(int)
    for order in ORDERS:
        item_ids = [item['id'] for item in order['items']]
        for i in range(len(item_ids)):
            for j in range(i+1, len(item_ids)):
                pair = tuple(sorted([item_ids[i], item_ids[j]]))
                item_combinations[pair] += 1
    
    # Find popular combinations
    popular_combinations = sorted(item_combinations.items(), key=lambda x: x[1], reverse=True)[:3]
    for (item1_id, item2_id), count in popular_combinations:
        item1 = next((item for item in MENU if item['id'] == item1_id), None)
        item2 = next((item for item in MENU if item['id'] == item2_id), None)
        if item1 and item2:
            insights.append({
                'type': 'combination',
                'message': f"Customers often order {item1['name']} with {item2['name']} ({count} times)",
                'confidence': count / len(ORDERS)
            })
    
    # Analyze time patterns
    if any('timestamp' in order for order in ORDERS):
        hour_counts = Counter()
        for order in ORDERS:
            if 'timestamp' in order:
                hour_counts[order['timestamp'].hour] += 1
        
        if hour_counts:
            peak_hour = hour_counts.most_common(1)[0]
            insights.append({
                'type': 'timing',
                'message': f"Peak ordering time is {peak_hour[0]}:00 ({peak_hour[1]} orders)",
                'confidence': peak_hour[1] / len(ORDERS)
            })
    
    # Analyze category preferences
    category_counts = Counter()
    for order in ORDERS:
        for item in order['items']:
            menu_item = next((m for m in MENU if m['id'] == item['id']), None)
            if menu_item:
                category_counts[menu_item['category']] += item['qty']
    
    if category_counts:
        favorite_category = category_counts.most_common(1)[0]
        insights.append({
            'type': 'category',
            'message': f"Most popular category: {favorite_category[0]} ({favorite_category[1]} orders)",
            'confidence': favorite_category[1] / sum(category_counts.values())
        })
    
    return insights

def read_ingredient_inventory():
    ingredients = []
    try:
        with open('ingredients.csv', newline='') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                row['stock'] = int(row['stock'])
                row['restock_threshold'] = int(row['restock_threshold'])
                ingredients.append(row)
    except Exception as e:
        pass
    return ingredients

def decrease_ingredient_stock(order):
    print("[DEBUG] Decreasing stock for order:", order)
    # Default usage: 100g per ingredient per item
    usage_per_ingredient = 100
    # Read current inventory
    ingredients = {}
    try:
        with open('ingredients.csv', newline='') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                ingredients[row['ingredient']] = row
        print("[DEBUG] Ingredients before deduction:", ingredients)
    except Exception as e:
        print("[ERROR] Reading ingredients.csv:", e)
        return
    # Decrease stock for each item in the order
    for item in order['items']:
        for ingredient in item.get('ingredients', []):
            if ingredient in ingredients:
                try:
                    before = int(ingredients[ingredient]['stock'])
                    deduction = usage_per_ingredient * item.get('qty', 1)
                    after = max(0, before - deduction)
                    print(f"[DEBUG] Deducting {deduction}g of {ingredient} (before: {before}, after: {after}) for item {item['name']}")
                    ingredients[ingredient]['stock'] = str(after)
                except Exception as e:
                    print(f"[ERROR] Deducting ingredient {ingredient} for item {item['name']}: {e}")
    # Write back to CSV
    try:
        with open('ingredients.csv', 'w', newline='') as csvfile:
            fieldnames = ['ingredient', 'stock', 'restock_threshold', 'unit']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            for row in ingredients.values():
                writer.writerow(row)
        print("[DEBUG] Ingredients after deduction:", ingredients)
    except Exception as e:
        print("[ERROR] Writing ingredients.csv:", e)

# Add some sample orders to demonstrate the popularity feature
def add_sample_orders():
    """Add sample orders to demonstrate the popularity feature"""
    sample_orders = [
        {
            "table": "1",
            "items": [{"id": 1, "name": "Pizza", "price": 10.0, "qty": 2}],
            "timestamp": datetime.now() - timedelta(hours=2),
            "order_id": 1
        },
        {
            "table": "2", 
            "items": [{"id": 2, "name": "Burger", "price": 7.5, "qty": 1}, {"id": 4, "name": "Coke", "price": 2.0, "qty": 2}],
            "timestamp": datetime.now() - timedelta(hours=1),
            "order_id": 2
        },
        {
            "table": "3",
            "items": [{"id": 1, "name": "Pizza", "price": 10.0, "qty": 1}, {"id": 5, "name": "Salad", "price": 5.0, "qty": 1}],
            "timestamp": datetime.now() - timedelta(minutes=30),
            "order_id": 3
        },
        {
            "table": "4",
            "items": [{"id": 3, "name": "Pasta", "price": 8.0, "qty": 2}, {"id": 4, "name": "Coke", "price": 2.0, "qty": 1}],
            "timestamp": datetime.now() - timedelta(minutes=15),
            "order_id": 4
        },
        {
            "table": "5",
            "items": [{"id": 2, "name": "Burger", "price": 7.5, "qty": 3}],
            "timestamp": datetime.now() - timedelta(minutes=5),
            "order_id": 5
        }
    ]
    ORDERS.extend(sample_orders)

def get_popular_items(days=7, limit=5):
    """
    Calculate popular items based on past orders
    Args:
        days: Number of days to look back (default: 7 days)
        limit: Number of top items to return (default: 5)
    Returns:
        List of popular items with their order counts
    """
    if not ORDERS:
        return []
    
    # Calculate the cutoff date
    cutoff_date = datetime.now() - timedelta(days=days)
    
    # Filter orders by date
    recent_orders = []
    for order in ORDERS:
        # Check if order has timestamp (for backward compatibility)
        if 'timestamp' in order:
            if order['timestamp'] >= cutoff_date:
                recent_orders.append(order)
        else:
            # If no timestamp, include all orders (for demo purposes)
            recent_orders.append(order)
    
    if not recent_orders:
        return []
    
    item_counts = Counter()
    
    for order in recent_orders:
        for item in order['items']:
            item_counts[item['id']] += item['qty']
    
    # Get top items
    popular_items = []
    for item_id, count in item_counts.most_common(limit):
        # Find the menu item details
        menu_item = next((item for item in MENU if item['id'] == item_id), None)
        if menu_item:
            popular_items.append({
                'id': menu_item['id'],
                'name': menu_item['name'],
                'price': menu_item['price'],
                'category': menu_item['category'],
                'order_count': count
            })
    
    return popular_items

def get_trending_items(limit=3):
    """
    Get trending items (items that are gaining popularity recently)
    """
    if len(ORDERS) < 2:
        return []
    
    # Split orders into recent and older for comparison
    recent_orders = []
    older_orders = []
    
    for order in ORDERS:
        if 'timestamp' in order:
            # Orders from last 24 hours
            if order['timestamp'] >= datetime.now() - timedelta(days=1):
                recent_orders.append(order)
            # Orders from 2-7 days ago
            elif order['timestamp'] >= datetime.now() - timedelta(days=7):
                older_orders.append(order)
    
    if not recent_orders or not older_orders:
        return []
    
    # Calculate popularity in recent vs older periods
    recent_counts = Counter()
    older_counts = Counter()
    
    for order in recent_orders:
        for item in order['items']:
            recent_counts[item['id']] += item['qty']
    
    for order in older_orders:
        for item in order['items']:
            older_counts[item['id']] += item['qty']
    
    # Find items with increasing popularity
    trending_items = []
    for item_id in recent_counts:
        recent_count = recent_counts[item_id]
        older_count = older_counts.get(item_id, 0)
        
        if recent_count > older_count:
            menu_item = next((item for item in MENU if item['id'] == item_id), None)
            if menu_item:
                growth_rate = (recent_count - older_count) / max(older_count, 1)
                trending_items.append({
                    'id': menu_item['id'],
                    'name': menu_item['name'],
                    'price': menu_item['price'],
                    'category': menu_item['category'],
                    'growth_rate': growth_rate,
                    'recent_count': recent_count
                })
    
    # Sort by growth rate and return top items
    trending_items.sort(key=lambda x: x['growth_rate'], reverse=True)
    return trending_items[:limit]

@app.route('/')
def home():
    """Welcome page with restaurant introduction"""
    return render_template('welcome.html')

@app.route('/menu')
def menu():
    # Get unique categories
    categories = sorted(set(item['category'] for item in MENU))
    # Get popular items
    popular_items = get_popular_items()
    # Get trending items
    trending_items = get_trending_items()
    
    # Get AI-powered personalized recommendations
    user_id = session.get('user_id', 'anonymous')
    ai_recommendations = get_personalized_recommendations(user_id, 5)
    
    # Get AI insights
    ai_insights = get_ai_insights()
    
    return render_template('menu.html', 
                         menu=MENU, 
                         categories=categories, 
                         popular_items=popular_items, 
                         trending_items=trending_items,
                         ai_recommendations=ai_recommendations,
                         ai_insights=ai_insights)

@app.route('/menu/<category>')
def menu_category(category):
    # Filter menu by category
    filtered_menu = [item for item in MENU if item['category'].lower() == category.lower()]
    categories = sorted(set(item['category'] for item in MENU))
    # Get popular items
    popular_items = get_popular_items()
    # Get trending items
    trending_items = get_trending_items()
    
    # Get AI-powered personalized recommendations
    user_id = session.get('user_id', 'anonymous')
    ai_recommendations = get_personalized_recommendations(user_id, 5)
    
    return render_template('menu_category.html', 
                         menu=filtered_menu, 
                         category=category, 
                         categories=categories, 
                         popular_items=popular_items, 
                         trending_items=trending_items,
                         ai_recommendations=ai_recommendations)

@app.route('/select-items', methods=['GET', 'POST'])
def select_items():
    """Page where users can select items from the menu"""
    if request.method == 'POST':
        # Get selected items from form
        selected_items = []
        for item in MENU:
            qty = int(request.form.get(f'qty_{item["id"]}', 0))
            if qty > 0:
                selected_items.append({
                    "id": item["id"],
                    "name": item["name"],
                    "price": item["price"],
                    "qty": qty,
                    "ingredients": item.get("ingredients", [])
                })
        # Store selected items in session
        session['selected_items'] = selected_items
        if selected_items:
            return redirect(url_for('your_order'))
        else:
            # If no items selected, stay on the page
            return redirect(url_for('select_items'))
    
    # Get unique categories
    categories = sorted(set(item['category'] for item in MENU))
    # Get popular items
    popular_items = get_popular_items()
    # Get trending items
    trending_items = get_trending_items()
    
    # Get AI-powered personalized recommendations
    user_id = session.get('user_id', 'anonymous')
    ai_recommendations = get_personalized_recommendations(user_id, 5)
    
    # Get AI insights
    ai_insights = get_ai_insights()
    
    return render_template('select_items.html', 
                         menu=MENU, 
                         categories=categories, 
                         popular_items=popular_items, 
                         trending_items=trending_items,
                         ai_recommendations=ai_recommendations,
                         ai_insights=ai_insights)

@app.route('/your-order')
def your_order():
    """Page showing the user's selected items"""
    selected_items = session.get('selected_items', [])
    
    if not selected_items:
        return redirect(url_for('select_items'))
    
    total = sum(item['price'] * item['qty'] for item in selected_items)
    
    # AI-powered suggestions
    suggestions = []
    
    # Check for missing drinks
    has_drink = any('drink' in item['name'].lower() or 'coke' in item['name'].lower() or 'juice' in item['name'].lower() for item in selected_items)
    if not has_drink:
        suggestions.append("Would you like to add a drink to your order?")
    
    # AI: Get content-based recommendations
    if selected_items:
        first_item = selected_items[0]
        similar_items = get_content_based_recommendations(first_item['id'], 2)
        if similar_items:
            suggestions.append(f"Customers who ordered {first_item['name']} also liked: {', '.join([item['name'] for item in similar_items])}")
    
    return render_template('your_order.html', 
                         selected_items=selected_items, 
                         total=total, 
                         suggestions=suggestions)

@app.route('/confirm-order', methods=['POST'])
def confirm_order():
    selected_items = session.get('selected_items', [])
    print("[DEBUG] Selected items for new order:", selected_items)
    if not selected_items:
        return redirect(url_for('select_items'))
    table = request.form.get('table')
    if not table:
        return redirect(url_for('your_order'))
    if 'user_id' not in session:
        session['user_id'] = f"user_{len(ORDERS) + 1}"
    order = {
        "table": table, 
        "items": selected_items, 
        "timestamp": datetime.now(),
        "order_id": len(ORDERS) + 1,
        "user_id": session['user_id']
    }
    ORDERS.append(order)
    session['last_order_id'] = len(ORDERS) - 1
    print("[DEBUG] New order appended:", order)
    decrease_ingredient_stock(order)
    session.pop('selected_items', None)
    return redirect(url_for('bill', order_id=len(ORDERS)-1))

@app.route('/order', methods=['GET', 'POST'])
def order():
    if request.method == 'POST':
        table = request.form.get('table')
        items = []
        for item in MENU:
            qty = int(request.form.get(f'qty_{item["id"]}', 0))
            if qty > 0:
                items.append({
                    "id": item["id"],
                    "name": item["name"],
                    "price": item["price"],
                    "qty": qty,
                    "ingredients": item.get("ingredients", [])
                })
        if items:
            # Generate or get user ID for AI tracking
            if 'user_id' not in session:
                session['user_id'] = f"user_{len(ORDERS) + 1}"
            order = {
                "table": table,
                "items": items,
                "timestamp": datetime.now(),
                "order_id": len(ORDERS) + 1,
                "user_id": session['user_id']
            }
            ORDERS.append(order)
            session['last_order_id'] = len(ORDERS) - 1
            return redirect(url_for('bill', order_id=len(ORDERS)-1))
    return render_template('order.html', menu=MENU)

@app.route('/bill/<int:order_id>')
def bill(order_id):
    if 0 <= order_id < len(ORDERS):
        order = ORDERS[order_id]
        total = sum(item['price'] * item['qty'] for item in order['items'])
        
        # AI-powered suggestions
        suggestions = []
        
        # Check for missing drinks
        has_drink = any('coke' in item['name'].lower() for item in order['items'])
        if not has_drink:
            suggestions.append("Would you like to add a drink?")
        
        # AI: Get content-based recommendations
        if order['items']:
            first_item = order['items'][0]
            similar_items = get_content_based_recommendations(first_item['id'], 2)
            if similar_items:
                suggestions.append(f"Customers who ordered {first_item['name']} also liked: {', '.join([item['name'] for item in similar_items])}")
        
        # AI: Predict next order
        user_id = session.get('user_id', 'anonymous')
        next_order_prediction = predict_next_order(user_id)
        if next_order_prediction:
            suggestions.append(f"Next time, you might enjoy: {next_order_prediction['item']['name']} (confidence: {next_order_prediction['confidence']})")
        
        return render_template('bill.html', order=order, total=total, suggestions=suggestions)
    return "Order not found", 404

@app.route('/my-bill')
def my_bill():
    order_id = session.get('last_order_id')
    if order_id is not None and 0 <= order_id < len(ORDERS):
        return redirect(url_for('bill', order_id=order_id))
    return 'No recent bill found. Please place an order first.', 404

@app.route('/feedback', methods=['GET', 'POST'])
def feedback():
    sentiment_analysis = None
    user_feedback = None
    order_id = request.args.get('order_id')
    if request.method == 'POST':
        user_feedback = request.form.get('feedback')
        order_id = request.form.get('order_id', order_id)
        if user_feedback:
            # AI: Advanced sentiment analysis
            sentiment_analysis = analyze_sentiment_ai(user_feedback)
            FEEDBACKS.append({
                'text': user_feedback,
                'sentiment': sentiment_analysis['sentiment'],
                'emotion': sentiment_analysis['emotion'],
                'polarity': sentiment_analysis['polarity'],
                'subjectivity': sentiment_analysis['subjectivity'],
                'positive_keywords': sentiment_analysis['positive_keywords'],
                'negative_keywords': sentiment_analysis['negative_keywords'],
                'confidence': sentiment_analysis['confidence'],
                'order_id': order_id
            })
    return render_template('feedback.html', sentiment_analysis=sentiment_analysis, user_feedback=user_feedback, order_id=order_id)

@app.route('/ai-analytics')
def ai_analytics():
    """AI-powered analytics dashboard"""
    # Get AI insights
    ai_insights = get_ai_insights()
    
    # Get popular items for different time periods
    today_popular = get_popular_items(days=1, limit=10)
    week_popular = get_popular_items(days=7, limit=10)
    
    # Calculate total orders and revenue
    total_orders = len(ORDERS)
    total_revenue = sum(sum(item['price'] * item['qty'] for item in order['items']) for order in ORDERS)
    
    # Get category popularity
    category_counts = Counter()
    for order in ORDERS:
        for item in order['items']:
            menu_item = next((m for m in MENU if m['id'] == item['id']), None)
            if menu_item:
                category_counts[menu_item['category']] += item['qty']
    
    # AI: Content-based recommendations for each category
    category_recommendations = {}
    for category in set(item['category'] for item in MENU):
        category_items = [item for item in MENU if item['category'] == category]
        if category_items:
            # Get recommendations based on the first item in category
            recs = get_content_based_recommendations(category_items[0]['id'], 3)
            category_recommendations[category] = recs
    
    return render_template('ai_analytics.html', 
                         today_popular=today_popular,
                         week_popular=week_popular,
                         total_orders=total_orders,
                         total_revenue=total_revenue,
                         category_counts=category_counts.most_common(),
                         ai_insights=ai_insights,
                         category_recommendations=category_recommendations)

@app.route('/ai-recommendations')
def ai_recommendations():
    """Show detailed AI recommendations"""
    user_id = session.get('user_id', 'anonymous')
    
    # Get different types of AI recommendations
    content_based = []
    collaborative = []
    personalized = get_personalized_recommendations(user_id, 5)
    
    # Get content-based recommendations for user's recent orders
    user_orders = [order for order in ORDERS if 'user_id' in order and order['user_id'] == user_id]
    if user_orders:
        recent_items = user_orders[-1]['items'][:2]  # Last 2 items from most recent order
        for item in recent_items:
            recs = get_content_based_recommendations(item['id'], 2)
            content_based.extend(recs)
    
    # Get collaborative filtering recommendations
    collaborative = get_collaborative_filtering_recommendations(user_id, 5)
    
    # Get next order prediction
    next_order = predict_next_order(user_id)
    
    return render_template('ai_recommendations.html',
                         content_based=content_based[:5],
                         collaborative=collaborative,
                         personalized=personalized,
                         next_order=next_order)

@app.route('/admin')
def admin_page():
    """Admin dashboard to view orders, feedback, menu, and ingredient inventory."""
    ingredients = read_ingredient_inventory()
    return render_template('admin.html', orders=ORDERS, feedbacks=FEEDBACKS, menu=MENU, ingredients=ingredients)

@app.route('/admin/restock-all', methods=['POST'])
def restock_all_ingredients():
    sample_value = 1000
    try:
        with open('ingredients.csv', newline='') as infile:
            reader = list(csv.DictReader(infile))
            fieldnames = reader[0].keys()
        for row in reader:
            row['stock'] = str(sample_value)
        with open('ingredients.csv', 'w', newline='') as outfile:
            writer = csv.DictWriter(outfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(reader)
        flash('All ingredients restocked to 1000 grams!', 'success')
    except Exception as e:
        flash(f'Error restocking ingredients: {e}', 'danger')
    return redirect(url_for('admin_page'))

@app.route('/finish-meal/<int:order_id>')
def finish_meal(order_id):
    return render_template('finish_meal.html', order_id=order_id)

if __name__ == '__main__':
    # Add sample orders for demonstration
    add_sample_orders()
    app.run(debug=True) 