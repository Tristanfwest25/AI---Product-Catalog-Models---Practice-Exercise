"""
Exercise: Product Catalog Models
Module 3 | Lesson 6 | ~35 min

Objective:
  Define SQLAlchemy 2.0 ORM models for a product catalog and write
  queries using the ORM's select() API instead of raw SQL strings.
"""

from sqlalchemy import (
    create_engine, select,
    String, Float, Boolean, Integer, ForeignKey
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, Session
from typing import Optional, List

engine = create_engine("sqlite:///:memory:", echo=False) # Create an in-memory SQLite database engine with echo disabled


class Base(DeclarativeBase):
    pass


# ── Category model ───────────────────────────────────────────────────────────
class Category(Base): # Represents a product category in the catalog
    __tablename__ = "categories"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    products: Mapped[List["Product"]] = relationship(back_populates="category")  # One category has many products, linked via Product.category, using back_populates for bidirectional relationship

# ── Product model ────────────────────────────────────────────────────────────
class Product(Base): # Represents a product in the catalog
    __tablename__ = "products"  
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    in_stock: Mapped[bool] = mapped_column(Boolean, default=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"))
    category: Mapped["Category"] = relationship(back_populates="products")  # Each product belongs to one category, linked via Category.products, using back_populates for bidirectional relationship
    

# ── Test block ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    # Creates tables (run this once your models are defined)
    Base.metadata.create_all(engine)

    # ── Seed data ─────────────────────────────────────────────────────────────
    with Session(engine) as session:  # Start a new session for seeding initial data
        electronics = Category(name="Electronics")
        books       = Category(name="Books")
        sports      = Category(name="Sports")
        session.add_all([electronics, books, sports]) # Add all category instances to the session for insertion into the database
        session.flush()  # assigns IDs without committing

        session.add_all([
            Product(name="Wireless Headphones", price=79.99,  in_stock=True,  category_id=electronics.id),
            Product(name="Mechanical Keyboard", price=129.99, in_stock=True,  category_id=electronics.id),
            Product(name="USB-C Hub",           price=39.99,  in_stock=False, category_id=electronics.id),
            Product(name="Python Crash Course", price=39.99,  in_stock=True,  category_id=books.id),
            Product(name="SQL for Beginners",   price=29.99,  in_stock=True,  category_id=books.id),
            Product(name="Yoga Mat",            price=34.99,  in_stock=True,  category_id=sports.id),
        ])
        session.commit()

    # ── Query 1: All products in stock ────────────────────────────────────────
    print("Products in stock:")
    with Session(engine) as session: # Start a new session for querying products in stock
        
        products = session.execute(select(Product).where(Product.in_stock == True)).scalars().all()
        for p in products:
            print(f"  {p.name} — ${p.price:.2f}")  # Print each product's name and price
    

    # ── Query 2: Products under $50, ordered by price ─────────────────────────
    print("Products under $50 (cheapest first):")
    with Session(engine) as session: # Start a new session for querying products under $50
        
        products = session.execute(select(Product).where(Product.price < 50).order_by(Product.price)).scalars().all()
        for p in products:
            print(f"  {p.name} — ${p.price:.2f}")  # Print each product's name and price under $50, ordered by price
    

    # ── Query 3: All products with their category name ────────────────────────
    print("All products with category:")
    with Session(engine) as session: # Start a new session for querying all products with their category name
        
        products = session.execute(select(Product).join(Product.category)).scalars().all()
        for p in products:
            print(f"  {p.name} — ${p.price:.2f} — Category: {p.category.name}")  # Print each product's name, price, and its category name
    
    
    
    # OUTPUT:
    # Products in stock:
    #   Wireless Headphones — $79.99
    #   Mechanical Keyboard — $129.99
    #   Python Crash Course — $39.99
    #   SQL for Beginners — $29.99
    #   Yoga Mat — $34.99
    #
    # Products under $50 (cheapest first):
    #   SQL for Beginners — $29.99
    #   Yoga Mat — $34.99
    #   USB-C Hub — $39.99
    #   Python Crash Course — $39.99
    #
    # All products with category:
    #   Wireless Headphones — $79.99 — Category: Electronics
    #   Mechanical Keyboard — $129.99 — Category: Electronics
    #   USB-C Hub — $39.99 — Category: Electronics
    #   Python Crash Course — $39.99 — Category: Books
    #   SQL for Beginners — $29.99 — Category: Books
    #   Yoga Mat — $34.99 — Category: Sports