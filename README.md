# 🍽️ AI-Based ERP System for a Restaurant

A Flask-based Enterprise Resource Planning (ERP) system for restaurants, enhanced with multiple AI/ML features including recommendation engines, sentiment analysis, demand prediction, and inventory management.

-----

## 🚀 Features

### Core ERP Features

- **Menu Management** — Browse full menu with categories (Main Course, Appetizers, Salads, Drinks, Desserts)
- **Order Management** — Select items, confirm orders by table, and auto-generate bills
- **Inventory Tracking** — Ingredient stock auto-decreases per order using a CSV-based store
- **Admin Dashboard** — View all orders, feedback, menu, and ingredient inventory
- **Feedback System** — Customers can submit feedback after their meal

### 🤖 AI-Powered Features

|Feature                   |Technique                                           |
|--------------------------|----------------------------------------------------|
|Item Recommendations      |Content-Based Filtering (TF-IDF + Cosine Similarity)|
|“Also Ordered” Suggestions|Collaborative Filtering (Jaccard Similarity)        |
|Personalized Feed         |Hybrid Recommendation (Content + Collaborative)     |
|Sentiment Analysis        |TextBlob NLP (polarity + emotion detection)         |
|Next Order Prediction     |Sequence pattern analysis                           |
|Popular & Trending Items  |Time-windowed order frequency analysis              |
|AI Insights               |Combo analysis, peak hour detection, category trends|

-----

## 🛠️ Tech Stack

|Layer       |Technology                                   |
|------------|---------------------------------------------|
|Backend     |Python, Flask                                |
|AI/ML       |scikit-learn, TextBlob, NumPy                |
|Data Storage|In-memory (lists/dicts) + CSV for ingredients|
|Frontend    |Jinja2 Templates (HTML)                      |
|Session Mgmt|Flask Sessions                               |

-----

## 📁 Project Structure

```
restaurant-erp/
│
├── app.py                  # Main Flask app — all routes and AI logic
├── ingredients.csv         # Ingredient inventory (stock, threshold, unit)
│
└── templates/
    ├── welcome.html         # Landing page
    ├── menu.html            # Full menu with AI recommendations
    ├── menu_category.html   # Category-filtered menu view
    ├── select_items.html    # Item selection with qty inputs
    ├── your_order.html      # Order review before confirmation
    ├── bill.html            # Bill with AI suggestions
    ├── feedback.html        # Feedback form + sentiment result
    ├── ai_analytics.html    # Analytics dashboard
    ├── ai_recommendations.html  # Detailed recommendation views
    ├── admin.html           # Admin panel
    └── finish_meal.html     # Post-meal screen
```

-----

## ⚙️ Installation & Setup

### Prerequisites

- Python 3.8+
- pip

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/nizam232005/AI-based-ERP-system-for-a-restaurant.git
cd AI-based-ERP-system-for-a-restaurant

# 2. Install dependencies
pip install flask textblob scikit-learn numpy

# 3. Download TextBlob corpora (needed for sentiment analysis)
python -m textblob.download_corpora

# 4. Run the app
python app.py
```

The app will be available at `http://127.0.0.1:5000`

-----

## 🗺️ Routes / Pages

|Route                      |Description                                           |
|---------------------------|------------------------------------------------------|
|`/`                        |Welcome/landing page                                  |
|`/menu`                    |Full menu with AI recommendations and insights        |
|`/menu/<category>`         |Filter menu by category                               |
|`/select-items`            |Select items and quantities                           |
|`/your-order`              |Review selected items                                 |
|`/confirm-order` (POST)    |Confirm and place the order                           |
|`/bill/<order_id>`         |View bill with AI suggestions                         |
|`/feedback`                |Submit feedback; see sentiment analysis result        |
|`/ai-analytics`            |Analytics dashboard (popular items, revenue, insights)|
|`/ai-recommendations`      |Detailed recommendation breakdown                     |
|`/admin`                   |Admin panel — orders, feedbacks, inventory            |
|`/admin/restock-all` (POST)|Reset all ingredient stocks to 1000g                  |
|`/finish-meal/<order_id>`  |Post-meal completion screen                           |

-----

## 🤖 AI Modules Explained

### 1. Content-Based Filtering

Uses **TF-IDF vectorization** on item ingredients, tags, and category, then computes **cosine similarity** between items. When a customer views/orders an item, similar items are suggested.

### 2. Collaborative Filtering

Tracks what different users have ordered. Uses **Jaccard similarity** to find similar users, then recommends items those similar users ordered that the current user hasn’t tried.

### 3. Hybrid Recommendations

Combines both approaches — takes the last 3 items from a user’s order history for content-based recs, merges with collaborative recs, deduplicates, and ranks by combined score.

### 4. Sentiment Analysis

Uses **TextBlob** to compute polarity (–1 to +1) and subjectivity (0 to 1) on customer feedback text. Maps polarity ranges to emotions: `Very Positive / Positive / Neutral / Negative / Very Negative`.

### 5. Next Order Prediction

Analyzes the sequence of a user’s past orders. For each consecutive order pair, records what was ordered next. The most frequently recurring “next item” is predicted with a confidence score.

### 6. Popular & Trending Items

- **Popular**: Counts order frequency within a configurable time window (default: 7 days)
- **Trending**: Compares recent 24h counts vs. the prior 7-day window; items with the highest growth rate are flagged as trending

-----

## 📦 Ingredient Inventory (`ingredients.csv`)

The CSV file stores ingredient stock levels. On every confirmed order, `decrease_ingredient_stock()` deducts **100g per ingredient per item qty** from the stock. The admin can restock all ingredients back to 1000g via the admin panel.

**CSV Format:**

```
ingredient,stock,restock_threshold,unit
cheese,900,200,g
tomato,800,150,g
...
```

-----

## 🔮 Future Improvements

- Replace in-memory `ORDERS` list with a real database (SQLite/PostgreSQL)
- Add user authentication (login/signup)
- Integrate real-time low-stock alerts using restock thresholds
- Add a kitchen display view for staff
- Deploy on a cloud platform (Render, Railway, etc.)

-----

## 👤 Author

**Nizam** — B.Tech AI & Data Science, RCET Thrissur (KTU), Batch 2023–2027

> Project Guide: Ms. Jeeshma John
