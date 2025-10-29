"""
Script to import sample order data into MongoDB
This creates sample orders for testing the vendor order reporting functionality
"""

from pymongo import MongoClient
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

# MongoDB Configuration
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')
DB_NAME = os.getenv('DB_NAME', 'wedding_db')
ORDERS_COLLECTION = 'orders'

def import_sample_orders():
    """Import sample orders for testing"""
    try:
        # Connect to MongoDB
        client = MongoClient(MONGO_URI)
        db = client[DB_NAME]
        orders_collection = db[ORDERS_COLLECTION]
        
        # Sample orders data
        sample_orders = [
            {
                "order_id": "ORD001",
                "customer_name": "John & Sarah Doe",
                "customer_email": "john.sarah@example.com",
                "customer_phone": "+91 9876543210",
                "vendor_name": "Royal Catering Services",  # Replace with actual vendor name
                "vendor_category": "Catering",
                "event_date": "2025-12-15",
                "event_location": "Bangalore Palace, Bangalore",
                "services": ["Main Course", "Appetizers", "Desserts", "Beverages"],
                "guest_count": 150,
                "total_amount": 250000,
                "advance_paid": 100000,
                "status": "pending",
                "order_date": "2025-10-15",
                "special_instructions": "Vegetarian options needed for 30 guests"
            },
            {
                "order_id": "ORD002",
                "customer_name": "Michael & Priya",
                "customer_email": "michael.priya@example.com",
                "customer_phone": "+91 9988776655",
                "vendor_name": "Royal Catering Services",
                "vendor_category": "Catering",
                "event_date": "2025-11-20",
                "event_location": "Lalbagh Botanical Garden, Bangalore",
                "services": ["Lunch Buffet", "Dinner Buffet", "Mocktails"],
                "guest_count": 200,
                "total_amount": 350000,
                "advance_paid": 150000,
                "status": "completed",
                "order_date": "2025-09-01",
                "special_instructions": "Add extra spice to all dishes"
            },
            {
                "order_id": "ORD003",
                "customer_name": "David & Ananya",
                "customer_email": "david.ananya@example.com",
                "customer_phone": "+91 9876543211",
                "vendor_name": "Elegant Wedding Decorations",
                "vendor_category": "Decoration",
                "event_date": "2025-12-01",
                "event_location": "Taj West End, Bangalore",
                "services": ["Stage Decoration", "Mandap Decoration", "Entrance Decoration"],
                "guest_count": 120,
                "total_amount": 150000,
                "advance_paid": 75000,
                "status": "pending",
                "order_date": "2025-10-20",
                "special_instructions": "Floral theme with red and gold colors"
            },
            {
                "order_id": "ORD004",
                "customer_name": "Robert & Meera",
                "customer_email": "robert.meera@example.com",
                "customer_phone": "+91 9988776656",
                "vendor_name": "Harmony Photography Studio",
                "vendor_category": "Photography",
                "event_date": "2025-11-10",
                "event_location": "ITC Gardenia, Bangalore",
                "services": ["Wedding Photography", "Pre-Wedding Shoot", "Videography"],
                "guest_count": 100,
                "total_amount": 180000,
                "advance_paid": 90000,
                "status": "pending",
                "order_date": "2025-10-01",
                "special_instructions": "Include drone shots for venue"
            },
            {
                "order_id": "ORD005",
                "customer_name": "James & Kavya",
                "customer_email": "james.kavya@example.com",
                "customer_phone": "+91 9876543212",
                "vendor_name": "Sweet Melodies DJ Services",
                "vendor_category": "Music & Entertainment",
                "event_date": "2025-12-20",
                "event_location": "Leela Palace, Bangalore",
                "services": ["DJ Services", "Sound System", "Lighting"],
                "guest_count": 180,
                "total_amount": 85000,
                "advance_paid": 40000,
                "status": "completed",
                "order_date": "2025-08-15",
                "special_instructions": "Mix of Bollywood and Western music"
            }
        ]
        
        # Insert orders
        result = orders_collection.insert_many(sample_orders)
        print(f"Successfully imported {len(result.inserted_ids)} sample orders")
        
        # Print summary
        print("\n" + "="*60)
        print("SAMPLE ORDERS IMPORT SUMMARY")
        print("="*60)
        
        for order in sample_orders:
            print(f"\nOrder ID: {order['order_id']}")
            print(f"Customer: {order['customer_name']}")
            print(f"Vendor: {order['vendor_name']}")
            print(f"Status: {order['status'].upper()}")
            print(f"Amount: ₹{order['total_amount']:,}")
        
        print("\n" + "="*60)
        print(f"\nTotal Orders: {len(sample_orders)}")
        print(f"Pending Orders: {len([o for o in sample_orders if o['status'] == 'pending'])}")
        print(f"Completed Orders: {len([o for o in sample_orders if o['status'] == 'completed'])}")
        
        client.close()
        
    except Exception as e:
        print(f"Error importing orders: {e}")

def get_all_orders():
    """Display all orders in the database"""
    try:
        client = MongoClient(MONGO_URI)
        db = client[DB_NAME]
        orders_collection = db[ORDERS_COLLECTION]
        
        orders = list(orders_collection.find({}))
        
        print("\n" + "="*60)
        print(f"ALL ORDERS IN DATABASE ({len(orders)} orders)")
        print("="*60)
        
        for order in orders:
            print(f"\nOrder ID: {order.get('order_id')}")
            print(f"Customer: {order.get('customer_name')}")
            print(f"Vendor: {order.get('vendor_name')}")
            print(f"Status: {order.get('status')}")
            print(f"Amount: ₹{order.get('total_amount'):,}")
        
        client.close()
        
    except Exception as e:
        print(f"Error fetching orders: {e}")

if __name__ == "__main__":
    print("="*60)
    print("SAMPLE ORDER DATA IMPORTER")
    print("="*60)
    
    import_sample_orders()
    
    # Display all orders
    get_all_orders()
    
    print("\n" + "="*60)
    print("IMPORT COMPLETE!")
    print("="*60)
    print("\nNote: Make sure to replace vendor names in the sample data")
    print("with actual vendor business names from your vendors collection.")
