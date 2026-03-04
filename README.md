git branch -M main
git push -u origin main# 🐾 PawHaven Pet Shop — Flask App

A full petshop web application with a built-in dataset-powered chatbot, built with Python + Flask.

---

## 📁 Project Structure

```
pawhaven/
├── app.py               ← Flask app + chatbot engine + dataset
├── requirements.txt     ← Python dependencies
├── templates/
│   └── index.html       ← Jinja2 HTML template
└── README.md
```

---

## 🚀 Setup & Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the app
```bash
python app.py
```

### 3. Open in browser
```
http://localhost:5000
```

---

## 🤖 Chatbot API

The chatbot is powered by a Python backend with no external AI API.

**Endpoint:** `POST /api/chat`
```json
{ "message": "What dogs are available?" }
```
**Response:**
```json
{ "reply": "🐶 Our dogs & puppies:..." }
```

---

## 🌐 Other API Endpoints

| Method | Route           | Description           |
|--------|-----------------|-----------------------|
| GET    | `/`             | Main website          |
| POST   | `/api/chat`     | Chatbot endpoint      |
| GET    | `/api/pets`     | All pets (JSON)       |
| GET    | `/api/pets?type=dog` | Filter by type   |
| GET    | `/api/products` | All products (JSON)   |

---

## 💬 Chatbot Can Answer

- 🐾 Pet availability (by type or name)
- 🕐 Store hours
- 💰 Pet & product prices
- 💛 Adoption steps
- 📞 Contact info
- 💉 Health & vaccination info
- 🔄 Return/refund policy
