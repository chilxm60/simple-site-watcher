"""
Product Monitor Configuration
Edit this file to add your products and settings.
"""


# ==========================================
# PRODUCTS TO MONITOR
# ==========================================

PRODUCTS = [
    # Example 1: English webshop
    {
        "name": "Example GPU",
        "url": "https://www.example-shop.com/products/example-gpu",
        "stock_texts": {
            "out_of_stock": [
                "out of stock",
                "currently unavailable",
                "sold out",
            ],
            "available": [
                "add to cart",
                "buy now",
                "add to basket",
            ],
        },
    },

    # Example 2: German game key shop
    {
        "name": "Beispiel-Spiel (DE)",
        "url": "https://www.beispiel-shop.de/produkt/beispiel-spiel-key",
        "stock_texts": {
            "out_of_stock": [
                "ausverkauft",
                "nicht verfügbar",
                "derzeit nicht lieferbar",
            ],
            "available": [
                "in den warenkorb",
                "jetzt kaufen",
                "kaufen",
            ],
        },
    },

    # Example 3: French electronics store
    {
        "name": "Exemple Console (FR)",
        "url": "https://www.boutique-exemple.fr/produit/console-x",
        "stock_texts": {
            "out_of_stock": [
                "rupture de stock",
                "indisponible",
                "épuisé",
            ],
            "available": [
                "ajouter au panier",
                "acheter",
                "commander",
            ],
        },
    },
]

# ==========================================
# SETTINGS
# ==========================================

# Check interval in seconds (with random variation)
CHECK_INTERVAL = 300  # 5 minutes
JITTER = 60  # Random ±1 minute

# Discord webhook URL (leave empty to disable)
DISCORD_WEBHOOK_URL = ""

# Browser settings
HEADLESS = True  # Set to False to see browser window (for debugging)