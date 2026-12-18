from sqlalchemy import select
from sqlalchemy.orm import Session

from models import User, Product, Order, OrderItem


# Users
def create_user(db: Session, data: dict):
    obj = User(**data)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def get_users(db: Session):
    return db.scalars(select(User)).all()


def get_user(db: Session, user_id: int):
    return db.get(User, user_id)


def update_user(db: Session, obj: User, data: dict):
    for key, value in data.items():
        setattr(obj, key, value)
    db.commit()
    db.refresh(obj)
    return obj


def delete_user(db: Session, obj: User):
    db.delete(obj)
    db.commit()


# Products
def create_product(db: Session, data: dict):
    obj = Product(**data)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def get_products(db: Session, min_price: float | None = None):
    query = select(Product)
    if min_price is not None:
        query = query.where(Product.price >= min_price)
    return db.scalars(query).all()


def get_product(db: Session, product_id: int):
    return db.get(Product, product_id)


def update_product(db: Session, obj: Product, data: dict):
    for key, value in data.items():
        setattr(obj, key, value)
    db.commit()
    db.refresh(obj)
    return obj


def delete_product(db: Session, obj: Product):
    db.delete(obj)
    db.commit()


# Orders
def create_order(db: Session, user_id: int, items: list[dict]):
    obj = Order(user_id=user_id)
    obj.items = [OrderItem(**item) for item in items]
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def get_orders(db: Session):
    return db.scalars(select(Order)).all()


def get_order(db: Session, order_id: int):
    return db.get(Order, order_id)


def update_order(db: Session, obj: Order, data: dict):
    if "user_id" in data:
        obj.user_id = data["user_id"]
    if "items" in data:
        obj.items = [OrderItem(**item) for item in data["items"]]
    db.commit()
    db.refresh(obj)
    return obj


def delete_order(db: Session, obj: Order):
    db.delete(obj)
    db.commit()
