from app import create_app
from extensions import db
from utils.seeder import seed_data
import os

app = create_app()

def reset_database():
    print("WARNING: This will delete the existing database and create a new one.")
    confirm = input("Are you sure? (y/n): ")
    if confirm.lower() != 'y':
        print("Operation cancelled.")
        return

    with app.app_context():
        # Drop all tables
        db.drop_all()
        print("All tables dropped.")
        
        # Create all tables
        db.create_all()
        print("New tables created.")
        
        # Seed data
        seed_data()
        print("Database seeded with initial data.")

if __name__ == '__main__':
    reset_database()
