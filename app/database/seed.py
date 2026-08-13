import uuid
from datetime import datetime
from app.database.db import SessionLocal, Base, engine, User, Order, Transaction

def init_db():
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully.")

def seed_data():
    db = SessionLocal()
    
    # Check if data already exists
    if db.query(User).first():
        print("Database already seeded.")
        db.close()
        return

    print("Seeding database with mock customer operations data...")

    # Create Users
    user1 = User(id="USR-101", name="Alice Johnson", email="alice@example.com", tier="VIP")
    user2 = User(id="USR-102", name="Bob Smith", email="bob@example.com", tier="Standard")
    user3 = User(id="USR-103", name="Charlie Davis", email="charlie@example.com", tier="Premium")

    db.add_all([user1, user2, user3])
    db.commit()

    # Create Orders
    order1 = Order(
        id="ORD-5001",
        user_id="USR-101",
        status="Delivered",
        total_amount=129.99,
        item_name="Wireless Noise-Canceling Headphones",
        shipping_address="123 Tech Lane, San Francisco, CA"
    )
    order2 = Order(
        id="ORD-5002",
        user_id="USR-102",
        status="Shipped",
        total_amount=45.50,
        item_name="Ergonomic Mousepad",
        shipping_address="456 Market St, Seattle, WA"
    )
    order3 = Order(
        id="ORD-5003",
        user_id="USR-103",
        status="Processing",
        total_amount=599.00,
        item_name="UltraWide 4K Gaming Monitor",
        shipping_address="789 Broadway, New York, NY"
    )

    db.add_all([order1, order2, order3])
    db.commit()

    # Create Transactions
    tx1 = Transaction(
        id="TXN-9001",
        order_id="ORD-5001",
        amount=129.99,
        payment_method="Credit Card (Visa ending in 4242)",
        status="Success"
    )
    tx2 = Transaction(
        id="TXN-9002",
        order_id="ORD-5002",
        amount=45.50,
        payment_method="PayPal",
        status="Success"
    )
    tx3 = Transaction(
        id="TXN-9003",
        order_id="ORD-5003",
        amount=599.00,
        payment_method="Credit Card (Mastercard ending in 8888)",
        status="Success"
    )

    db.add_all([tx1, tx2, tx3])
    db.commit()
    db.close()
    print("Database seeding completed.")

if __name__ == "__main__":
    init_db()
    seed_data()
