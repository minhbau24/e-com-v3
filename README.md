# E-Commerce Platform — Microservices + LSTM & Neo4j Chatbot

A full-featured e-commerce platform built with Django microservices and a React frontend. It features an advanced **LSTM-based recommendation engine** for personalized product suggestions and a **Neo4j Knowledge Graph-based Chatbot** to assist users in searching for products naturally.

---

## 🏗️ Architecture

```text
Frontend (React + Vite) ↔ Nginx Gateway ↔ 4 Django Microservices
                               ↓
                   [ MySQL & Neo4j Databases ]
```

### Microservices
- **user-service** (Port 8001): Authentication, user interactions
- **product-service** (Port 8002): Product catalog, categories, search
- **order-service** (Port 8003): Shopping cart, checkout
- **recommender-service** (Port 8004): 
  - LSTM Sequence-to-Sequence Recommendations
  - Neo4j Cypher-based Chat Engine

---

## 🚀 Build & Run Instructions

### 1. Prerequisites
- **Docker** and **Docker Compose** installed on your machine.
- Python 3.10+ (optional, if you want to run scripts locally without entering containers).

### 2. Using Docker Compose (Recommended)
To build and start the entire stack (MySQL, Neo4j, 4 Microservices, Nginx Gateway, Frontend):

```bash
# Build and start all services in the background
docker-compose up -d --build

# Check the status of the containers
docker-compose ps

# View logs (e.g. for the recommender service)
docker-compose logs -f recommender-service
```

### 3. Data Seeding & Import
All data pipeline and import scripts are organized inside the `scripts/` folder.
*Note: Make sure your `tiki_db` (MySQL) and `neo4j-db` containers are fully up and running before importing data.*

you need to add the data and weights to the project.
- data: https://drive.google.com/drive/folders/1LHfzefXhkXXiJl5neGugSjej5yGvMewm?usp=sharing
- weights: https://drive.google.com/drive/folders/1ewdRBJ10OHgVvPpEawPa-XPG516QL-6H?usp=sharing

You can run the import script locally by installing the requirements or running it inside a container:

```bash
# 1. Install dependencies for the scripts (if running locally)
pip install mysql-connector-python neo4j

# 2. Navigate to the scripts directory
cd scripts/

# 3. Import MySQL schema and data (if applicable via data_to_db.py)
python data_to_db.py

# 4. Build the Neo4j Knowledge Graph
# This script will extract categories, products, and user data from MySQL 
# and build relationships inside Neo4j.
python neo4j_importer.py
```

---

## 🤖 LSTM Recommendation Engine

The system uses a sequence-to-sequence neural network (LSTM) to predict the next product a user might be interested in based on their interaction history.

**How it is implemented:**
- **Model Architecture**: A PyTorch-based sequence classifier (`SequenceClassifier`) using Embeddings + LSTM layers.
- **Workflow**: 
  1. The `recommender-service` loads the pre-trained `.pt` weights into memory upon startup.
  2. When an API call is made (`GET /api/recommend/?user_id=123`), the service fetches the user's recent interactions (e.g., clicks, cart adds, purchases) from the MySQL database.
  3. The history sequence is passed through the LSTM model to compute similarity scores against all products in the catalog.
  4. The top $K$ products with the highest prediction probabilities are returned to the frontend.
- **Cold-Start Strategy**: If a user has no interaction history, the system automatically falls back to returning the *Top Selling* products across the platform.

---

## 💬 Neo4j Chat Engine

A "Shopping Assistant" chat widget is integrated into the frontend, powered by the `recommender-service` and a **Neo4j Knowledge Graph**.

**How it is implemented:**
- **Knowledge Graph (`scripts/neo4j_importer.py`)**: Data from MySQL (Products, Categories, Reviews, Customers) is mapped into Graph nodes (`(p:Product)`, `(c:Category)`) and connected via relationships (`[:BELONGS_TO]`, `[:SIMILAR_TO]`).
- **Chat Processing (`chat_engine.py`)**:
  - The `ChatView` endpoint (`POST /api/recommend/chat/`) accepts a user's natural language message.
  - The `Neo4jChatEngine` parses the intent of the message:
    - *Intent: "Bán chạy" (Best sellers)* → Translates to a Cypher query fetching nodes with the highest `quantity_sold`.
    - *Intent: "Đánh giá cao" (Top rated)* → Fetches nodes ordered by `rating_average`.
    - *Intent: "Tìm + <từ khóa>" (Search keyword)* → Performs full-text / CONTAINS matches on `Product.name` and `Category.name`.
  - The engine returns a structured JSON containing a text response and a list of product nodes, which the frontend's `ChatWidget.jsx` beautifully renders.

---

## 📁 Project Structure

```text
project/
├── frontend/                # React + Vite application
│   └── src/components/ChatWidget.jsx # Floating Chat Assistant UI
├── services/
│   ├── user-service/        # Django App: Authentication
│   ├── product-service/     # Django App: Catalog
│   ├── order-service/       # Django App: Cart & Checkout
│   └── recommender-service/ # Django App: LSTM Inference & Neo4j Chat
│       └── app/chat_engine.py
├── scripts/                 # Data Pipeline & Import tools
│   ├── data_to_db.py
│   ├── db_config.py
│   ├── neo4j_config.py
│   └── neo4j_importer.py
├── nginx/                   # Nginx Reverse Proxy Config
├── weights/                 # PyTorch model weights (.pt files)
└── docker-compose.yml       # Docker orchestration
```

---

## 📋 API Endpoints Summary

- **Frontend Application**: `http://localhost:5173`
- **Nginx API Gateway**: `http://localhost/api/`
- **Neo4j Browser UI**: `http://localhost:7474` (Login: `neo4j` / `tiki_neo4j_pwd`)

*(Refer to the individual service source code for detailed endpoint parameters)*

## 🔒 Security Notes
⚠️ **NOT FOR PRODUCTION**: This is a demo/learning project. Ensure to replace `SECRET_KEY`s, use proper JWT token validation, secure database credentials, and implement rate-limiting before considering production deployment.
