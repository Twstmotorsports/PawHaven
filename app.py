from flask import Flask, render_template, request, jsonify
import re

app = Flask(__name__)

# ══════════════════════════════════════════════
#  DATASET
# ══════════════════════════════════════════════

PETS = [
    {"id": 1, "name": "Buddy",      "type": "dog",   "breed": "Golden Retriever",  "age": "8 weeks",  "sex": "Male",   "status": "available", "price": 15000, "emoji": "🐕"},
    {"id": 2, "name": "Luna",       "type": "dog",   "breed": "Shih Tzu",          "age": "10 weeks", "sex": "Female", "status": "available", "price": 12000, "emoji": "🐶"},
    {"id": 3, "name": "Max",        "type": "dog",   "breed": "Labrador",          "age": "12 weeks", "sex": "Male",   "status": "reserved",  "price": 13000, "emoji": "🐕‍🦺"},
    {"id": 4, "name": "Bella",      "type": "cat",   "breed": "Persian",           "age": "8 weeks",  "sex": "Female", "status": "available", "price": 8000,  "emoji": "🐈"},
    {"id": 5, "name": "Mochi",      "type": "cat",   "breed": "Scottish Fold",     "age": "10 weeks", "sex": "Male",   "status": "available", "price": 10000, "emoji": "🐱"},
    {"id": 6, "name": "Cleo",       "type": "cat",   "breed": "Siamese",           "age": "12 weeks", "sex": "Female", "status": "adopted",   "price": 7000,  "emoji": "😺"},
    {"id": 7, "name": "Cottontail", "type": "other", "breed": "Holland Lop Rabbit","age": "6 weeks",  "sex": "Male",   "status": "available", "price": 3500,  "emoji": "🐇"},
    {"id": 8, "name": "Tweety",     "type": "other", "breed": "Cockatiel",         "age": "3 months", "sex": "Female", "status": "available", "price": 2500,  "emoji": "🐦"},
]

PRODUCTS = [
    {"name": "Premium Dog Food (5kg)",  "icon": "🥣", "desc": "Grain-free, high-protein formula",    "price": "₱850"},
    {"name": "Cat Litter Box Set",       "icon": "📦", "desc": "Self-cleaning with carbon filter",    "price": "₱1,200"},
    {"name": "Pet Vitamins Bundle",      "icon": "💊", "desc": "Multi-vitamin + Omega-3 pack",        "price": "₱650"},
    {"name": "Grooming Kit",             "icon": "✂️", "desc": "Brush, nail clipper, shampoo set",    "price": "₱480"},
    {"name": "Bird Cage (Medium)",       "icon": "🏠", "desc": "Stainless steel, easy-clean tray",    "price": "₱1,800"},
    {"name": "Pet Carrier Bag",          "icon": "👜", "desc": "Airline-approved, foldable",          "price": "₱950"},
    {"name": "Chew Toys Pack",           "icon": "🦴", "desc": "Set of 5 durable rubber toys",        "price": "₱320"},
    {"name": "Aquarium Starter Kit",     "icon": "🐠", "desc": "20L tank with filter and pump",       "price": "₱2,200"},
]

HOURS = {
    "Monday":    "8:00 AM – 7:00 PM",
    "Tuesday":   "8:00 AM – 7:00 PM",
    "Wednesday": "8:00 AM – 7:00 PM",
    "Thursday":  "8:00 AM – 7:00 PM",
    "Friday":    "8:00 AM – 7:00 PM",
    "Saturday":  "9:00 AM – 6:00 PM",
    "Sunday":    "10:00 AM – 4:00 PM",
    "Holiday":   "10:00 AM – 3:00 PM",
}

CONTACT = {
    "address":  "123 Pawsome Street, Davao City, Philippines",
    "phone":    "+63 82 123 4567",
    "email":    "hello@pawhaven.ph",
    "facebook": "fb.com/PawHavenPH",
}

# ══════════════════════════════════════════════
#  CHATBOT ENGINE
# ══════════════════════════════════════════════

INTENTS = [
    {
        "keys": ["hi", "hello", "hey", "good morning", "good afternoon", "good evening", "sup", "howdy"],
        "response": lambda: (
            "Hey there! 🐾 Welcome to **PawHaven**! I'm Pawi, your virtual pet assistant.\n\n"
            "I can help you with:\n"
            "• 🐾 Pet availability\n• 🕐 Store hours\n• 💰 Prices\n• 💛 Adoption steps\n• 📞 Contact info"
        )
    },
    {
        "keys": ["available pet", "what pet", "which pet", "pet available", "do you have", "animal available", "show me", "what animals"],
        "response": lambda: (
            "🐾 We currently have **{count}** pets available:\n\n".format(
                count=len([p for p in PETS if p["status"] == "available"])
            ) +
            "\n".join([
                f"• {p['emoji']} **{p['name']}** — {p['breed']}, {p['age']} ({p['sex']}) · ₱{p['price']:,}"
                for p in PETS if p["status"] == "available"
            ]) +
            "\n\nAsk me about any pet by name for more details! 😊"
        )
    },
    {
        "keys": ["dog", "dogs", "puppy", "puppies", "canine"],
        "response": lambda: (
            "🐶 Our **dogs & puppies**:\n\n" +
            "\n".join([
                f"• {p['emoji']} **{p['name']}** ({p['breed']}) — "
                f"{'✅ Available' if p['status']=='available' else '🟡 Reserved' if p['status']=='reserved' else '❌ Adopted'}"
                f" · ₱{p['price']:,}"
                for p in PETS if p["type"] == "dog"
            ])
        )
    },
    {
        "keys": ["cat", "cats", "kitten", "kittens", "feline"],
        "response": lambda: (
            "🐱 Our **cats & kittens**:\n\n" +
            "\n".join([
                f"• {p['emoji']} **{p['name']}** ({p['breed']}) — "
                f"{'✅ Available' if p['status']=='available' else '🟡 Reserved' if p['status']=='reserved' else '❌ Adopted'}"
                f" · ₱{p['price']:,}"
                for p in PETS if p["type"] == "cat"
            ])
        )
    },
    {
        "keys": ["rabbit", "bird", "cockatiel", "other pet", "small animal"],
        "response": lambda: (
            "🐾 Other pets we have:\n\n" +
            "\n".join([
                f"• {p['emoji']} **{p['name']}** ({p['breed']}) — "
                f"{'✅ Available' if p['status']=='available' else '❌ Not available'}"
                f" · ₱{p['price']:,}"
                for p in PETS if p["type"] == "other"
            ])
        )
    },
    {
        "keys": ["hour", "open", "close", "schedule", "when", "time", "today"],
        "response": lambda: (
            "🕐 **Store Hours:**\n\n" +
            "\n".join([f"• **{day}:** {hrs}" for day, hrs in HOURS.items()])
        )
    },
    {
        "keys": ["price", "cost", "how much", "fee", "charge", "rate", "peso", "₱", "expensive"],
        "response": lambda: (
            "💰 **Pet Prices:**\n\n" +
            "\n".join([f"• {p['emoji']} {p['name']} ({p['breed']}): ₱{p['price']:,}" for p in PETS]) +
            "\n\n🛒 **Sample Products:**\n" +
            "\n".join([f"• {p['icon']} {p['name']}: {p['price']}" for p in PRODUCTS[:4]]) +
            "\n\n💡 Adoption fee of ₱500–₱2,000 covers vaccinations + starter kit!"
        )
    },
    {
        "keys": ["product", "food", "supply", "toy", "cage", "carrier", "litter", "vitamin", "shampoo", "grooming"],
        "response": lambda: (
            "🛒 **Our Products:**\n\n" +
            "\n".join([f"• {p['icon']} **{p['name']}** — {p['price']}\n  ({p['desc']})" for p in PRODUCTS])
        )
    },
    {
        "keys": ["adopt", "adoption", "how to adopt", "process", "step", "procedure", "application"],
        "response": lambda: (
            "💛 **Adoption Steps at PawHaven:**\n\n"
            "1️⃣ **Browse & Choose** — Pick your pet online or in-store\n"
            "2️⃣ **Submit Application** — Fill out our adoption form\n"
            "3️⃣ **Meet & Greet** — Supervised visit with your chosen pet\n"
            "4️⃣ **Approval & Fee** — Pay adoption fee (₱500–₱2,000)\n"
            "5️⃣ **Take Them Home!** — Includes starter kit + 30-day support 🎉\n\n"
            "Call us at **+63 82 123 4567** to get started!"
        )
    },
    {
        "keys": ["contact", "phone", "email", "address", "location", "where", "reach", "facebook"],
        "response": lambda: (
            f"📞 **Contact PawHaven:**\n\n"
            f"📍 **Address:** {CONTACT['address']}\n"
            f"📞 **Phone:** {CONTACT['phone']}\n"
            f"✉️ **Email:** {CONTACT['email']}\n"
            f"📘 **Facebook:** {CONTACT['facebook']}"
        )
    },
    {
        "keys": ["vaccin", "health", "vet", "checkup", "deworm"],
        "response": lambda: (
            "💉 All pets at PawHaven are:\n\n"
            "✅ Vaccinated (age-appropriate)\n✅ Dewormed\n"
            "✅ Health-checked by our in-house vet\n✅ Microchipped (dogs & cats)\n\n"
            "The adoption fee covers initial vaccinations!"
        )
    },
    {
        "keys": ["return", "refund", "exchange", "policy", "guarantee"],
        "response": lambda: (
            "🔄 **Our Policy:**\n\n"
            "• **30-day support guarantee** for all adopted pets\n"
            "• We facilitate re-homing if absolutely necessary\n"
            "• Product returns accepted within **7 days** with receipt\n\n"
            "Your pet's wellbeing is our priority! 💛"
        )
    },
    {
        "keys": ["thank", "thanks", "ty", "appreciate", "great", "awesome", "helpful"],
        "response": lambda: "You're so welcome! 🐾 Is there anything else I can help you with? 😊"
    },
    {
        "keys": ["bye", "goodbye", "see you", "later"],
        "response": lambda: "Bye bye! 🐾 Thanks for visiting PawHaven! Come see us soon! 💛"
    },
]


def process_chat(user_input: str) -> str:
    """Match user input against intents and return a response."""
    lower = user_input.lower().strip()

    # Check intents
    for intent in INTENTS:
        if any(key in lower for key in intent["keys"]):
            return intent["response"]()

    # Check individual pet names
    for pet in PETS:
        if pet["name"].lower() in lower:
            status_text = {
                "available": "✅ Available for adoption!",
                "reserved":  "🟡 Currently reserved.",
                "adopted":   "❌ Already adopted.",
            }.get(pet["status"], pet["status"])
            return (
                f"{pet['emoji']} **{pet['name']}** is a {pet['breed']} ({pet['age']}, {pet['sex']}).\n\n"
                f"📌 Status: **{pet['status'].capitalize()}**\n"
                f"💰 Price: **₱{pet['price']:,}**\n\n"
                f"{status_text} "
                f"{'Visit us or call +63 82 123 4567 to inquire.' if pet['status'] == 'available' else ''}"
            )

    # Fallback
    return (
        "Hmm, I'm not sure about that one! 🐾 I can help you with:\n\n"
        "• 🐾 Pet availability\n• 🕐 Store hours\n• 💰 Prices\n"
        "• 💛 Adoption steps\n• 📞 Contact info\n\n"
        "Try: \"What dogs are available?\" or \"What are your hours?\""
    )


# ══════════════════════════════════════════════
#  ROUTES
# ══════════════════════════════════════════════

@app.route("/")
def index():
    return render_template("index.html", pets=PETS, products=PRODUCTS, hours=HOURS, contact=CONTACT)

@app.route("/api/pets")
def api_pets():
    pet_type = request.args.get("type", "all")
    if pet_type == "all":
        return jsonify(PETS)
    return jsonify([p for p in PETS if p["type"] == pet_type])

@app.route("/api/chat", methods=["POST"])
def api_chat():
    data = request.get_json()
    user_msg = data.get("message", "").strip()
    if not user_msg:
        return jsonify({"reply": "Please type a message! 🐾"})
    reply = process_chat(user_msg)
    return jsonify({"reply": reply})

@app.route("/api/products")
def api_products():
    return jsonify(PRODUCTS)


if __name__ == "__main__":
    app.run(debug=True)
