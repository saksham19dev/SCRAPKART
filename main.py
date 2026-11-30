
import os
import json
import csv
import hashlib
import secrets
from datetime import datetime
from getpass import getpass


# ==========================================================
# SCRAPKART 5.0
# PYTHON-BASED SCRAP BUYING AND SELLING MARKETPLACE
# JSON + CSV DATABASE SYSTEM
# ==========================================================


# 1. FILE PATHS

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

USERS_FILE = os.path.join(DATA_DIR, "users.json")
LISTINGS_FILE = os.path.join(DATA_DIR, "listings.json")
REQUESTS_FILE = os.path.join(DATA_DIR, "requests.json")
TRANSACTIONS_FILE = os.path.join(DATA_DIR, "transactions.json")
CSV_FILE = os.path.join(DATA_DIR, "scrap_listings.csv")


# 2. CSV COLUMNS

CSV_FIELDS = [
    "listing_id",
    "seller_id",
    "seller_name",
    "item_name",
    "category",
    "quantity_kg",
    "available_quantity",
    "suggested_price",
    "price_per_kg",
    "total_value",
    "status",
    "created_at"
]


# 3. SCRAP CATALOGUE
# Illustrative demo prices in INR per kg.

SCRAP_CATALOGUE = [
    {"id": 1, "name": "Newspaper", "category": "Paper", "price": 15},
    {"id": 2, "name": "Cardboard", "category": "Paper", "price": 10},
    {"id": 3, "name": "Iron", "category": "Metal", "price": 30},
    {"id": 4, "name": "Aluminium", "category": "Metal", "price": 100},
    {"id": 5, "name": "Copper", "category": "Metal", "price": 500},
    {"id": 6, "name": "Plastic Bottles", "category": "Plastic", "price": 12},
    {"id": 7, "name": "Mixed Plastic", "category": "Plastic", "price": 8},
    {"id": 8, "name": "Old Batteries", "category": "E-waste", "price": 40},
    {"id": 9, "name": "Computer Parts", "category": "E-waste", "price": 60},
    {"id": 10, "name": "Glass Bottles", "category": "Glass", "price": 3}
]


# ==========================================================
# 4. DATABASE INITIALIZATION
# ==========================================================

def initialize_database():

    os.makedirs(DATA_DIR, exist_ok=True)

    json_files = [
        USERS_FILE,
        LISTINGS_FILE,
        REQUESTS_FILE,
        TRANSACTIONS_FILE
    ]

    for filename in json_files:

        if not os.path.exists(filename):

            with open(filename, "w", encoding="utf-8") as file:
                json.dump([], file, indent=4)

    # Create CSV file if it does not exist

    if not os.path.exists(CSV_FILE):

        with open(
            CSV_FILE, "w", newline="", encoding="utf-8"
        ) as file:

            writer = csv.DictWriter(
                file, fieldnames=CSV_FIELDS
            )

            writer.writeheader()

    # Synchronize existing JSON listings with CSV

    sync_csv_with_json()

    print("\nScrapKart database initialized successfully!")


# ==========================================================
# 5. LOAD JSON DATA
# ==========================================================

def load_data(filename):

    try:

        with open(filename, "r", encoding="utf-8") as file:

            data = json.load(file)

            if isinstance(data, list):
                return data

            print("Warning: Invalid database format.")
            return []

    except (FileNotFoundError, json.JSONDecodeError):

        print("Warning: Could not read", filename)
        return []


# ==========================================================
# 6. SAVE JSON DATA
# ==========================================================

def save_data(filename, data):

    with open(filename, "w", encoding="utf-8") as file:

        json.dump(data, file, indent=4)


# ==========================================================
# 7. CSV STORAGE
# ==========================================================

def save_listing_to_csv(listing):

    with open(
        CSV_FILE, "a", newline="", encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file, fieldnames=CSV_FIELDS
        )

        writer.writerow({
            field: listing.get(field, "")
            for field in CSV_FIELDS
        })


def sync_csv_with_json():

    listings = load_data(LISTINGS_FILE)

    with open(
        CSV_FILE, "w", newline="", encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file, fieldnames=CSV_FIELDS
        )

        writer.writeheader()

        for listing in listings:

            writer.writerow({
                field: listing.get(field, "")
                for field in CSV_FIELDS
            })


# ==========================================================
# 8. PASSWORD HASHING
# ==========================================================

def hash_password(password, salt):

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        200000
    )

    return hashed.hex()


# ==========================================================
# 9. GENERATE UNIQUE USER ID
# ==========================================================

def generate_user_id(users):

    while True:

        user_id = "SK" + str(
            secrets.randbelow(90000) + 10000
        )

        if not any(
            user["user_id"] == user_id
            for user in users
        ):

            return user_id


# ==========================================================
# 10. GENERATE UNIQUE LISTING ID
# ==========================================================

def generate_listing_id(listings):

    while True:

        listing_id = "SC" + str(
            secrets.randbelow(90000) + 10000
        )

        if not any(
            item["listing_id"] == listing_id
            for item in listings
        ):

            return listing_id


# ==========================================================
# 11. USER REGISTRATION
# ==========================================================

def register_user():

    print("\n========== USER REGISTRATION ==========")

    users = load_data(USERS_FILE)

    name = input("Enter your full name: ").strip()

    if not name:

        print("Name cannot be empty!")
        return

    email = input("Enter your email: ").strip().lower()

    if (
        "@" not in email
        or "." not in email.split("@")[-1]
    ):

        print("Invalid email address!")
        return

    for user in users:

        if user["email"] == email:

            print("Email already registered!")
            return

    print("\nSelect account type:")
    print("1. Seller")
    print("2. Buyer")
    print("3. Both Buyer and Seller")

    choice = input("Enter choice: ").strip()

    roles = {
        "1": "seller",
        "2": "buyer",
        "3": "both"
    }

    if choice not in roles:

        print("Invalid account type!")
        return

    password = getpass("Create password: ")

    if len(password) < 6:

        print("Password must have at least 6 characters!")
        return

    confirm_password = getpass("Confirm password: ")

    if password != confirm_password:

        print("Passwords do not match!")
        return

    salt = secrets.token_bytes(16)

    new_user = {

        "user_id": generate_user_id(users),
        "name": name,
        "email": email,
        "role": roles[choice],
        "salt": salt.hex(),
        "password_hash": hash_password(password, salt),
        "created_at": datetime.now().isoformat(
            timespec="seconds"
        )
    }

    users.append(new_user)

    save_data(USERS_FILE, users)

    print("\nRegistration successful!")
    print("Your User ID:", new_user["user_id"])
    print("Account Type:", new_user["role"])


# ==========================================================
# 12. USER LOGIN
# ==========================================================

def login_user():

    print("\n========== USER LOGIN ==========")

    users = load_data(USERS_FILE)

    email = input("Enter email: ").strip().lower()

    password = getpass("Enter password: ")

    for user in users:

        if user["email"] == email:

            salt = bytes.fromhex(user["salt"])

            entered_hash = hash_password(password, salt)

            if secrets.compare_digest(
                entered_hash,
                user["password_hash"]
            ):

                print("\nLogin successful!")
                print("Welcome,", user["name"])

                return user

            print("Incorrect password!")
            return None

    print("Account not found!")
    return None


# ==========================================================
# 13. DISPLAY SCRAP CATALOGUE
# ==========================================================

def display_catalogue():

    print("\n========== SCRAPKART SCRAP CATALOGUE ==========")

    print("-" * 65)

    print(
        f"{'ID':<5}"
        f"{'SCRAP ITEM':<22}"
        f"{'CATEGORY':<15}"
        f"{'PRICE/KG':<15}"
    )

    print("-" * 65)

    for item in SCRAP_CATALOGUE:

        print(
            f"{item['id']:<5}"
            f"{item['name']:<22}"
            f"{item['category']:<15}"
            f"Rs. {item['price']:<10}"
        )

    print("-" * 65)

    print("Note: Prices are illustrative demo rates.")


# ==========================================================
# 14. SELLER - ADD SCRAP LISTING
# ==========================================================

def add_scrap_listing(user):

    print("\n========== ADD SCRAP FOR SELLING ==========")

    display_catalogue()

    try:

        item_id = int(
            input("\nSelect scrap item ID: ")
        )

    except ValueError:

        print("Please enter a valid number!")
        return

    selected_item = None

    for item in SCRAP_CATALOGUE:

        if item["id"] == item_id:

            selected_item = item
            break

    if selected_item is None:

        print("Invalid scrap item ID!")
        return

    print("\nSelected Item:", selected_item["name"])
    print("Category:", selected_item["category"])

    suggested_price = selected_item["price"]

    print(
        "Suggested Price: Rs.",
        suggested_price,
        "per kg"
    )

    try:

        quantity = float(
            input("\nEnter quantity in kg: ")
        )

        if quantity <= 0:

            print("Quantity must be greater than zero!")
            return

        price_input = input(
            "Enter selling price per kg "
            "(press Enter for suggested price): "
        ).strip()

        if price_input:

            selling_price = float(price_input)

        else:

            selling_price = suggested_price

        if selling_price <= 0:

            print("Price must be greater than zero!")
            return

    except ValueError:

        print("Invalid quantity or price!")
        return

    total_value = round(
        quantity * selling_price, 2
    )

    print("\n========== LISTING SUMMARY ==========")

    print("Scrap Item:", selected_item["name"])
    print("Quantity:", quantity, "kg")
    print("Price per kg: Rs.", selling_price)
    print("Total Estimated Value: Rs.", total_value)

    confirm = input(
        "\nConfirm listing? (y/n): "
    ).strip().lower()

    if confirm != "y":

        print("Listing cancelled.")
        return

    listings = load_data(LISTINGS_FILE)

    new_listing = {

        "listing_id": generate_listing_id(listings),

        "seller_id": user["user_id"],

        "seller_name": user["name"],

        "item_name": selected_item["name"],

        "category": selected_item["category"],

        "quantity_kg": quantity,

        "available_quantity": quantity,

        "suggested_price": suggested_price,

        "price_per_kg": selling_price,

        "total_value": total_value,

        "status": "available",

        "created_at": datetime.now().isoformat(
            timespec="seconds"
        )
    }

    # Save to JSON

    listings.append(new_listing)

    save_data(LISTINGS_FILE, listings)

    # Save the same listing to CSV

    save_listing_to_csv(new_listing)

    print("\nScrap listing added successfully!")
    print("Your Listing ID:", new_listing["listing_id"])
    print("JSON database updated successfully!")
    print("CSV database updated successfully!")


# ==========================================================
# 15. BUYER - BROWSE MARKETPLACE
# ==========================================================

def browse_scrap(user):

    listings = load_data(LISTINGS_FILE)

    print("\n========== SCRAPKART MARKETPLACE ==========")

    available_items = [

        item for item in listings

        if item.get("available_quantity", 0) > 0
       and item.get("status", "").lower() == "available"
        and item.get("seller_id") != user["user_id"]
    ]

    if not available_items:

        print("No scrap listings currently available.")
        return

    print("-" * 90)

    print(
        f"{'ID':<12}"
        f"{'ITEM':<20}"
        f"{'CATEGORY':<13}"
        f"{'QUANTITY':<13}"
        f"{'PRICE/KG':<13}"
        f"{'SELLER':<15}"
    )

    print("-" * 90)

    for item in available_items:

        print(
            f"{item['listing_id']:<12}"
            f"{item['item_name']:<20}"
            f"{item['category']:<13}"
            f"{item['available_quantity']:<13}"
            f"Rs.{item['price_per_kg']:<10}"
            f"{item['seller_name']:<15}"
        )

    print("-" * 90)


# ==========================================================
# 16. SEARCH SCRAP
# ==========================================================

def search_scrap(user):

    listings = load_data(LISTINGS_FILE)

    keyword = input(
        "\nEnter scrap name or category to search: "
    ).strip().lower()

    if not keyword:

        print("Search cannot be empty!")
        return

    results = []

    for item in listings:

        if (
            item.get("available_quantity", 0) > 0
            and item.get("status") == "available"
            and item.get("seller_id") != user["user_id"]
        ):

            if (
                keyword in item["item_name"].lower()
                or keyword in item["category"].lower()
            ):

                results.append(item)

    if not results:

        print("No matching scrap found!")
        return

    print("\n========== SEARCH RESULTS ==========")

    for item in results:

        print("\nListing ID:", item["listing_id"])
        print("Item:", item["item_name"])
        print("Category:", item["category"])
        print("Available:", item["available_quantity"], "kg")
        print("Price/kg: Rs.", item["price_per_kg"])
        print("Seller:", item["seller_name"])


# ==========================================================
# 17. SELLER - VIEW MY LISTINGS
# ==========================================================

def view_my_listings(user):

    listings = load_data(LISTINGS_FILE)

    my_items = [

        item for item in listings

        if item["seller_id"] == user["user_id"]
    ]

    print("\n========== MY SCRAP LISTINGS ==========")

    if not my_items:

        print("You have not listed any scrap yet.")
        return

    for item in my_items:

        print("\nListing ID:", item["listing_id"])
        print("Item:", item["item_name"])
        print("Category:", item["category"])
        print("Original Quantity:", item["quantity_kg"], "kg")
        print("Available Quantity:", item["available_quantity"], "kg")
        print("Price/kg: Rs.", item["price_per_kg"])
        print("Status:", item["status"])


# ==========================================================
# 18. USER DASHBOARD
# ==========================================================

def user_dashboard(user):

    while True:

        print("\n======================================")
        print("          SCRAPKART DASHBOARD")
        print("======================================")

        print("Name:", user["name"])
        print("User ID:", user["user_id"])
        print("Account Type:", user["role"])

        print("\n1. Sell Scrap")
        print("2. Browse Marketplace")
        print("3. Search Scrap")
        print("4. My Listings")
        print("5. View Catalogue")
        print("6. Logout")

        choice = input(
            "\nEnter your choice: "
        ).strip()

        if choice == "1":

            if user["role"] in ("seller", "both"):

                add_scrap_listing(user)

            else:

                print("You need a seller account to list scrap.")

        elif choice == "2":

            if user["role"] in ("buyer", "both"):

                browse_scrap(user)

            else:

                print("You need a buyer account to browse scrap.")

        elif choice == "3":

            if user["role"] in ("buyer", "both"):

                search_scrap(user)

            else:

                print("Buyer access is required.")

        elif choice == "4":

            if user["role"] in ("seller", "both"):

                view_my_listings(user)

            else:

                print("Seller access is required.")

        elif choice == "5":

            display_catalogue()

        elif choice == "6":

            print("\nLogged out successfully!")
            break

        else:

            print("Invalid choice! Please try again.")


# ==========================================================
# 19. MAIN PROGRAM
# ==========================================================

def main():

    initialize_database()

    while True:

        print("\n")
        print("==========================================")
        print("             WELCOME TO SCRAPKART")
        print("             BUY • SELL • RECYCLE")
        print("==========================================")

        print("\n1. Register")
        print("2. Login")
        print("3. View Scrap Catalogue")
        print("4. Exit")

        choice = input(
            "\nEnter your choice: "
        ).strip()

        if choice == "1":

            register_user()

        elif choice == "2":

            user = login_user()

            if user is not None:

                user_dashboard(user)

        elif choice == "3":

            display_catalogue()

        elif choice == "4":

            print("\nThank you for using ScrapKart!")
            print("Let's make recycling easier!")

            break

        else:

            print("Invalid choice! Select 1, 2, 3 or 4.")


# ==========================================================
# 20. START APPLICATION
# ==========================================================

if __name__ == "__main__":

    main()
