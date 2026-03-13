# ─────────────────────────────────────────────
# Business Logic: Category & Sustainability Data
# Kept separate from AI logic intentionally.
# ─────────────────────────────────────────────

CATEGORIES = {
    "Home & Living": [
        "Kitchen & Dining", "Cleaning & Laundry", "Bathroom & Personal Care",
        "Bedding & Textiles", "Storage & Organisation", "Decor & Lighting"
    ],
    "Food & Beverage": [
        "Organic Staples", "Plant-Based Products", "Snacks & Health Foods",
        "Beverages", "Condiments & Spreads", "Bulk & Zero-Waste"
    ],
    "Personal Care & Beauty": [
        "Skincare", "Hair Care", "Oral Care", "Menstrual Health",
        "Natural Deodorants", "Sunscreen & Protection"
    ],
    "Fashion & Apparel": [
        "Clothing", "Footwear", "Accessories", "Bags & Carry",
        "Activewear", "Children's Wear"
    ],
    "Office & Stationery": [
        "Writing Instruments", "Notebooks & Paper", "Desk Accessories",
        "Packaging & Shipping", "Tech Accessories"
    ],
    "Baby & Kids": [
        "Toys & Play", "Baby Care", "Feeding & Nursing",
        "Clothing & Accessories", "Learning Materials"
    ],
    "Outdoor & Travel": [
        "Reusable Drinkware", "Travel Essentials", "Camping & Adventure",
        "Garden & Composting", "Sports & Fitness"
    ],
    "Pet Care": [
        "Pet Food", "Grooming", "Accessories & Toys", "Health & Wellness"
    ]
}

SUSTAINABILITY_FILTERS = [
    "plastic-free",
    "compostable",
    "biodegradable",
    "vegan",
    "cruelty-free",
    "recycled-materials",
    "upcycled",
    "organic-certified",
    "fair-trade",
    "zero-waste",
    "carbon-neutral",
    "locally-sourced",
    "natural-ingredients",
    "refillable",
    "minimal-packaging",
    "handmade",
    "women-owned",
    "social-enterprise"
]

CATEGORY_LIST_STR = "\n".join(
    f"- {cat}: {', '.join(subs)}" for cat, subs in CATEGORIES.items()
)

FILTER_LIST_STR = ", ".join(SUSTAINABILITY_FILTERS)
