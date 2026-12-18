import time

from fastapi import Depends, FastAPI, HTTPException, Request, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

import repository as repo
from database import Base, engine, get_db
from schemas import (
    UserCreate, UserUpdate, UserResponse,
    ProductCreate, ProductUpdate, ProductResponse,
    OrderCreate, OrderUpdate, OrderResponse,
)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Интернет-магазин API", version="1.0.0")


@app.middleware("http")
async def add_process_time(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    response.headers["X-Process-Time"] = str(time.perf_counter() - start)
    return response


# USERS
@app.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(data: UserCreate, db: Session = Depends(get_db)):
    return repo.create_user(db, data.model_dump())


@app.get("/users", response_model=list[UserResponse])
def read_users(db: Session = Depends(get_db)):
    return repo.get_users(db)


@app.get("/users/{user_id}", response_model=UserResponse)
def read_user(user_id: int, db: Session = Depends(get_db)):
    user = repo.get_user(db, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return user


@app.patch("/users/{user_id}", response_model=UserResponse)
def patch_user(user_id: int, data: UserUpdate, db: Session = Depends(get_db)):
    user = repo.get_user(db, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return repo.update_user(db, user, data.model_dump(exclude_unset=True))


@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_user(user_id: int, db: Session = Depends(get_db)):
    user = repo.get_user(db, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    repo.delete_user(db, user)


# PRODUCTS
@app.post("/products", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(data: ProductCreate, db: Session = Depends(get_db)):
    return repo.create_product(db, data.model_dump())


@app.get("/products", response_model=list[ProductResponse])
def read_products(min_price: float | None = None, db: Session = Depends(get_db)):
    if min_price is not None and min_price < 0:
        raise HTTPException(status_code=400, detail="min_price не может быть отрицательной")
    return repo.get_products(db, min_price)


@app.get("/products/{product_id}", response_model=ProductResponse)
def read_product(product_id: int, db: Session = Depends(get_db)):
    product = repo.get_product(db, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Товар не найден")
    return product


@app.patch("/products/{product_id}", response_model=ProductResponse)
def patch_product(product_id: int, data: ProductUpdate, db: Session = Depends(get_db)):
    product = repo.get_product(db, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Товар не найден")
    return repo.update_product(db, product, data.model_dump(exclude_unset=True))


@app.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_product(product_id: int, db: Session = Depends(get_db)):
    product = repo.get_product(db, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Товар не найден")
    try:
        repo.delete_product(db, product)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Нельзя удалить товар, который уже есть в заказах"
        )


# ORDERS
@app.post("/orders", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(data: OrderCreate, db: Session = Depends(get_db)):
    if repo.get_user(db, data.user_id) is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    for item in data.items:
        if repo.get_product(db, item.product_id) is None:
            raise HTTPException(status_code=404, detail=f"Товар {item.product_id} не найден")

    return repo.create_order(
        db,
        data.user_id,
        [item.model_dump() for item in data.items]
    )


@app.get("/orders", response_model=list[OrderResponse])
def read_orders(db: Session = Depends(get_db)):
    return repo.get_orders(db)


@app.get("/orders/{order_id}", response_model=OrderResponse)
def read_order(order_id: int, db: Session = Depends(get_db)):
    order = repo.get_order(db, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Заказ не найден")
    return order


@app.patch("/orders/{order_id}", response_model=OrderResponse)
def patch_order(order_id: int, data: OrderUpdate, db: Session = Depends(get_db)):
    order = repo.get_order(db, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Заказ не найден")

    changes = data.model_dump(exclude_unset=True)

    if "user_id" in changes and repo.get_user(db, changes["user_id"]) is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    if "items" in changes:
        for item in changes["items"]:
            if repo.get_product(db, item["product_id"]) is None:
                raise HTTPException(
                    status_code=404,
                    detail=f"Товар {item['product_id']} не найден"
                )

    return repo.update_order(db, order, changes)


@app.delete("/orders/{order_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_order(order_id: int, db: Session = Depends(get_db)):
    order = repo.get_order(db, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Заказ не найден")
    repo.delete_order(db, order)
