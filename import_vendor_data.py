"""
Import vendor data from data_for_chatbot.json into MongoDB
This script reads the JSON data and imports it into the appropriate collections
"""

import json
from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()

# MongoDB Configuration
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')
DB_NAME = os.getenv('DB_NAME', 'wedding_db')

def load_json_data():
    """Load JSON data from file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data
    except Exception as e:
        print(f"Error loading JSON file: {e}")
        return {}

def import_to_mongodb(data):
    """Import data into MongoDB collections"""
    try:
        client = MongoClient(MONGO_URI)
        db = client[DB_NAME]
        
        print("=" * 60)
        print("IMPORTING DATA TO MONGODB")
        print("=" * 60)
        
        # Import vendors
        if 'vendors' in data:
            vendors_collection = db['vendors']
            vendors_data = data['vendors']
            
            # Clear existing data
            vendors_collection.delete_many({})
            
            # Insert vendors
            result = vendors_collection.insert_many(vendors_data)
            print(f"\n[OK] Imported {len(result.inserted_ids)} vendors")
            for vendor in vendors_data:
                print(f"   - {vendor.get('name')} ({vendor.get('_id')})")
        
        # Import services
        if 'services' in data:
            services_collection = db['services']
            services_data = data['services']
            
            # Clear existing data
            services_collection.delete_many({})
            
            # Insert services
            result = services_collection.insert_many(services_data)
            print(f"\n[OK] Imported {len(result.inserted_ids)} services")
            
        # Import bookings
        if 'bookings' in data:
            bookings_collection = db['bookings']
            bookings_data = data['bookings']
            
            # Clear existing data
            bookings_collection.delete_many({})
            
            # Insert bookings
            result = bookings_collection.insert_many(bookings_data)
            print(f"\n[OK] Imported {len(result.inserted_ids)} bookings")
        
        # Import accepted
        if 'accepted' in data:
            accepted_collection = db['accepted']
            accepted_data = data['accepted']
            
            # Clear existing data
            accepted_collection.delete_many({})
            
            # Insert accepted
            result = accepted_collection.insert_many(accepted_data)
            print(f"\n[OK] Imported {len(result.inserted_ids)} accepted bookings")
        
        # Import calendar
        if 'calendar' in data:
            calendar_collection = db['calendar']
            calendar_data = data['calendar']
            
            # Clear existing data
            calendar_collection.delete_many({})
            
            # Insert calendar
            result = calendar_collection.insert_many(calendar_data)
            print(f"\n[OK] Imported {len(result.inserted_ids)} calendar entries")
        
        client.close()
        print("\n" + "=" * 60)
        print("IMPORT COMPLETE!")
        print("=" * 60)
        
    except Exception as e:
        print(f"Error importing to MongoDB: {e}")

if __name__ == "__main__":
    # Load the JSON data
    data_file = 'data_for_chatbot.json'
    
    print("=" * 60)
    print("VENDOR DATA IMPORTER")
    print("=" * 60)
    
    # Load JSON data
    data = load_json_data(data_file)
    
    if data:
        print(f"\nFound data sections:")
        for section_name, section_data in data.items():
            if isinstance(section_data, list):
                print(f"   - {section_name}: {len(section_data)} items")
        
        # Import to MongoDB
        import_to_mongodb(data)
    else:
        print("[ERROR] Failed to load data file")
