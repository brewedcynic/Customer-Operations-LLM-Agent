from langchain_core.tools import tool
from app.database.db import SessionLocal, Order, User, Transaction
import requests
import os

@tool
def get_order_details(order_id: str) -> str:
    """Fetch order status, item name, total amount, and shipping address by order ID."""
    db = SessionLocal()
    try:
        order = db.query(Order).filter(Order.id == order_id).first()
        if not order:
            return f"Error: Order with ID {order_id} was not found in the database."
        
        return (
            f"Order ID: {order.id}\n"
            f"Item: {order.item_name}\n"
            f"Status: {order.status}\n"
            f"Total Amount: ${order.total_amount:.2f}\n"
            f"Shipping Address: {order.shipping_address}\n"
            f"User ID: {order.user_id}"
        )
    finally:
        db.close()

@tool
def get_account_info(user_email: str) -> str:
    """Fetch customer account details, subscription tier, and recent orders using user email."""
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == user_email).first()
        if not user:
            return f"Error: User with email {user_email} not found."
        
        orders_summary = ", ".join([o.id for o in user.orders]) if user.orders else "None"
        return (
            f"User ID: {user.id}\n"
            f"Name: {user.name}\n"
            f"Email: {user.email}\n"
            f"Tier: {user.tier}\n"
            f"Linked Order IDs: {orders_summary}"
        )
    finally:
        db.close()

@tool
def initiate_refund(order_id: str, reason: str) -> str:
    """Execute a refund workflow via simulated payment gateway REST API for a given order ID and reason."""
    db = SessionLocal()
    try:
        order = db.query(Order).filter(Order.id == order_id).first()
        if not order:
            return f"Error: Order {order_id} not found for refund processing."
        
        if order.status == "Refunded":
            return f"Notice: Order {order_id} has already been refunded."
        
        if order.status == "Cancelled":
            return f"Notice: Order {order_id} is cancelled and cannot be refunded again."

        # Simulate external REST API payment gateway call
        # In a real environment, this would call Stripe/PayPal API
        payload = {"order_id": order_id, "amount": order.total_amount, "reason": reason}
        
        # Update order status in DB
        order.status = "Refunded"
        
        # Update transaction status
        tx = db.query(Transaction).filter(Transaction.order_id == order_id).first()
        if tx:
            tx.status = "Refunded"
            
        db.commit()

        return (
            f"SUCCESS: Refund of ${order.total_amount:.2f} successfully processed for Order {order_id}.\n"
            f"Reason provided: {reason}\n"
            f"Gateway transaction status: COMPLETED."
        )
    except Exception as e:
        db.rollback()
        return f"Error processing refund via API gateway: {str(e)}"
    finally:
        db.close()

tools = [get_order_details, get_account_info, initiate_refund]
tools_dict = {tool.name: tool for tool in tools}
