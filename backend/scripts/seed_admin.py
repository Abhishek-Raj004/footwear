import os
import random
from datetime import UTC, datetime, timedelta
from decimal import Decimal

from sqlalchemy import and_

from app.core.security import hash_password
from app.database.base import Base
from app.database.session import SessionLocal, engine
from app.models.commerce import (
    BlogCategory,
    BlogPost,
    CartItem,
    ContactMessage,
    Coupon,
    Order,
    OrderItem,
    Shipment,
    WishlistItem,
)
from app.models.product import Category, InventoryLog, Product, ProductImage, Review
from app.models.user import Address, EmployeeActivity, User
from app.utils.enums import CouponType, DeliveryType, OrderStatus, PaymentStatus, UserRole

SEED_COUNT = int(os.getenv("SEED_COUNT", "20"))
SEED_RANDOM = random.Random(int(os.getenv("SEED_RANDOM_SEED", "42")))
SEED_EMAIL_DOMAIN = os.getenv("SEED_EMAIL_DOMAIN", "footwearstore.com").strip().lower()

DEFAULT_CATEGORIES = [
    ("Sneakers", "sneakers"),
    ("Running Shoes", "running-shoes"),
    ("Casual Shoes", "casual-shoes"),
    ("Formal Shoes", "formal-shoes"),
    ("Boots", "boots"),
    ("Sandals", "sandals"),
    ("Sports Shoes", "sports-shoes"),
]

BRANDS = [
    "Nike",
    "Adidas",
    "Puma",
    "Reebok",
    "New Balance",
    "Asics",
    "Skechers",
    "Under Armour",
]

COLORS = ["Black", "White", "Blue", "Red", "Green", "Gray", "Brown", "Navy"]
SIZES = ["6", "7", "8", "9", "10", "11"]
CITIES = ["Bengaluru", "Mumbai", "Delhi", "Pune", "Hyderabad", "Chennai", "Jaipur", "Kolkata"]
STATES = ["Karnataka", "Maharashtra", "Delhi", "Telangana", "Tamil Nadu", "Rajasthan", "West Bengal"]
CONTACT_SUBJECTS = ["Order Query", "Return Request", "Payment Help", "Store Info", "Shipment Delay"]
ORDER_STATUSES = [
    OrderStatus.PENDING,
    OrderStatus.CONFIRMED,
    OrderStatus.PACKED,
    OrderStatus.SHIPPED,
    OrderStatus.OUT_FOR_DELIVERY,
    OrderStatus.DELIVERED,
    OrderStatus.CANCELLED,
    OrderStatus.REFUNDED,
]


def _count(model, db) -> int:
    return int(db.query(model).count())


def _normalize_reserved_local_emails(db) -> None:
    users = db.query(User).all()
    updated = 0
    for user in users:
        email = (user.email or "").strip().lower()
        if not email.endswith(".local") or "@" not in email:
            continue
        local_part = email.split("@", 1)[0]
        candidate = f"{local_part}@{SEED_EMAIL_DOMAIN}"
        if db.query(User).filter(User.email == candidate, User.id != user.id).first():
            candidate = f"{local_part}.{user.id}@{SEED_EMAIL_DOMAIN}"
        user.email = candidate
        updated += 1
    if updated:
        db.commit()
        print(f"Normalized {updated} reserved .local emails to @{SEED_EMAIL_DOMAIN}.")


def _ensure_admin(db) -> User:
    admin_email = os.getenv("ADMIN_EMAIL", f"admin@{SEED_EMAIL_DOMAIN}").lower()
    admin_password = os.getenv("ADMIN_PASSWORD", "ChangeMe@123")
    admin_name = os.getenv("ADMIN_NAME", "Platform Admin")
    admin_phone = os.getenv("ADMIN_PHONE", "+910000000000")

    admin = db.query(User).filter(User.email == admin_email).first()
    if not admin:
        admin = User(
            name=admin_name,
            email=admin_email,
            phone=admin_phone,
            hashed_password=hash_password(admin_password),
            role=UserRole.ADMIN,
            is_active=True,
            is_verified=True,
            is_blocked=False,
        )
        db.add(admin)
        db.commit()
        db.refresh(admin)
        print(f"Created admin user: {admin_email}")
    else:
        print(f"Admin already exists: {admin_email}")
    return admin


def _seed_users(db) -> tuple[list[User], list[User]]:
    existing_employees = db.query(User).filter(User.role == UserRole.EMPLOYEE).count()
    for i in range(existing_employees + 1, SEED_COUNT + 1):
        db.add(
            User(
                name=f"Employee {i}",
                email=f"employee{i}@{SEED_EMAIL_DOMAIN}",
                phone=f"+9199000{i:05d}",
                hashed_password=hash_password("Password@123"),
                role=UserRole.EMPLOYEE,
                employee_id=f"EMP-{10000 + i}",
                is_active=True,
                is_verified=True,
                is_blocked=False,
            )
        )

    existing_customers = db.query(User).filter(User.role == UserRole.CUSTOMER).count()
    for i in range(existing_customers + 1, SEED_COUNT + 1):
        db.add(
            User(
                name=f"Customer {i}",
                email=f"customer{i}@{SEED_EMAIL_DOMAIN}",
                phone=f"+9188000{i:05d}",
                hashed_password=hash_password("Password@123"),
                role=UserRole.CUSTOMER,
                is_active=True,
                is_verified=True,
                is_blocked=False,
            )
        )

    db.commit()
    employees = db.query(User).filter(User.role == UserRole.EMPLOYEE).order_by(User.id).all()
    customers = db.query(User).filter(User.role == UserRole.CUSTOMER).order_by(User.id).all()
    return employees, customers


def _seed_categories(db) -> list[Category]:
    for name, slug in DEFAULT_CATEGORIES:
        exists = db.query(Category).filter(Category.slug == slug).first()
        if not exists:
            db.add(
                Category(
                    name=name,
                    slug=slug,
                    description=f"Explore our {name.lower()} collection.",
                    image_url=f"https://picsum.photos/seed/{slug}/800/600",
                    is_active=True,
                )
            )

    db.commit()
    current = _count(Category, db)
    for i in range(current + 1, SEED_COUNT + 1):
        db.add(
            Category(
                name=f"Category {i}",
                slug=f"category-{i}",
                description=f"Seeded category {i} for testing.",
                image_url=f"https://picsum.photos/seed/category{i}/800/600",
                is_active=True,
            )
        )
    db.commit()
    return db.query(Category).order_by(Category.id).all()


def _seed_products(db, categories: list[Category]) -> list[Product]:
    current = _count(Product, db)
    for i in range(current + 1, SEED_COUNT + 1):
        category = categories[(i - 1) % len(categories)]
        price = Decimal(str(1800 + (i * 95)))
        discount = Decimal(str(round(float(price) * 0.88, 2))) if i % 2 == 0 else None
        product = Product(
            name=f"Test Shoe {i}",
            slug=f"test-shoe-{i}",
            description=f"Comfort-driven footwear model {i}, ideal for all-day wear and testing workflows.",
            sku=f"SKU-{i:05d}",
            category_id=category.id,
            brand=BRANDS[(i - 1) % len(BRANDS)],
            price=price,
            discount_price=discount,
            stock_quantity=18 + (i % 12),
            low_stock_threshold=5,
            sizes=SIZES[: 3 + (i % 3)],
            colors=COLORS[: 2 + (i % 4)],
            is_active=True,
            rating_avg=Decimal(str(round(3.7 + (i % 4) * 0.3, 2))),
            rating_count=5 + (i % 20),
            sold_count=10 + (i * 2),
        )
        db.add(product)
    db.commit()

    products = db.query(Product).order_by(Product.id).all()

    image_current = _count(ProductImage, db)
    if image_current < SEED_COUNT:
        product_ids_with_image = {row.product_id for row in db.query(ProductImage.product_id).all()}
        for product in products:
            if _count(ProductImage, db) >= SEED_COUNT:
                break
            if product.id not in product_ids_with_image:
                db.add(
                    ProductImage(
                        product_id=product.id,
                        image_url=f"https://picsum.photos/seed/product{product.id}/900/700",
                        alt_text=product.name,
                        sort_order=0,
                    )
                )
                product_ids_with_image.add(product.id)
        db.commit()

    return products


def _seed_addresses(db, users: list[User]) -> list[Address]:
    current = _count(Address, db)
    for i in range(current + 1, SEED_COUNT + 1):
        user = users[(i - 1) % len(users)]
        db.add(
            Address(
                user_id=user.id,
                label="home",
                line1=f"{100 + i}, Seed Residency",
                line2="Near Central Mall",
                city=CITIES[(i - 1) % len(CITIES)],
                state=STATES[(i - 1) % len(STATES)],
                country="India",
                postal_code=f"560{i:03d}",
                is_default_shipping=True,
                is_default_billing=True,
            )
        )
    db.commit()
    return db.query(Address).order_by(Address.id).all()


def _seed_reviews(db, customers: list[User], products: list[Product]) -> None:
    current = _count(Review, db)
    for i in range(current + 1, SEED_COUNT + 1):
        user = customers[(i - 1) % len(customers)]
        product = products[(i * 3) % len(products)]
        db.add(
            Review(
                product_id=product.id,
                user_id=user.id,
                rating=3 + (i % 3),
                comment=f"Seed review {i}: solid comfort and quality.",
            )
        )
    db.commit()


def _seed_coupons(db) -> list[Coupon]:
    current = _count(Coupon, db)
    now = datetime.now(UTC)
    for i in range(current + 1, SEED_COUNT + 1):
        coupon_type = CouponType.PERCENTAGE if i % 2 == 0 else CouponType.FIXED
        db.add(
            Coupon(
                code=f"SEED{i:03d}",
                coupon_type=coupon_type,
                value=Decimal("10.00") if coupon_type == CouponType.PERCENTAGE else Decimal(str(100 + i * 5)),
                min_order_value=Decimal("999.00"),
                usage_limit=100 + i,
                used_count=i % 7,
                expires_at=now + timedelta(days=30 + i),
                is_active=True,
            )
        )
    db.commit()
    return db.query(Coupon).order_by(Coupon.id).all()


def _seed_wishlist_and_cart(db, customers: list[User], products: list[Product]) -> None:
    wishlist_pairs = {(row.user_id, row.product_id) for row in db.query(WishlistItem.user_id, WishlistItem.product_id).all()}
    cart_pairs = {(row.user_id, row.product_id) for row in db.query(CartItem.user_id, CartItem.product_id).all()}

    wishlist_current = _count(WishlistItem, db)
    i = 0
    while wishlist_current < SEED_COUNT and i < SEED_COUNT * 5:
        user = customers[i % len(customers)]
        product = products[(i * 2) % len(products)]
        key = (user.id, product.id)
        if key not in wishlist_pairs:
            db.add(WishlistItem(user_id=user.id, product_id=product.id))
            wishlist_pairs.add(key)
            wishlist_current += 1
        i += 1

    cart_current = _count(CartItem, db)
    j = 0
    while cart_current < SEED_COUNT and j < SEED_COUNT * 5:
        user = customers[j % len(customers)]
        product = products[(j * 3 + 1) % len(products)]
        key = (user.id, product.id)
        if key not in cart_pairs:
            db.add(
                CartItem(
                    user_id=user.id,
                    product_id=product.id,
                    quantity=1 + (j % 3),
                    selected_size=SIZES[j % len(SIZES)],
                    selected_color=COLORS[j % len(COLORS)],
                )
            )
            cart_pairs.add(key)
            cart_current += 1
        j += 1
    db.commit()


def _calc_discount(subtotal: Decimal, coupon: Coupon | None) -> Decimal:
    if not coupon:
        return Decimal("0.00")
    if coupon.coupon_type == CouponType.PERCENTAGE:
        return ((subtotal * coupon.value) / Decimal("100.0")).quantize(Decimal("0.01"))
    return min(subtotal, coupon.value).quantize(Decimal("0.01"))


def _seed_orders(
    db,
    customers: list[User],
    employees: list[User],
    addresses: list[Address],
    products: list[Product],
    coupons: list[Coupon],
) -> list[Order]:
    current = _count(Order, db)
    address_map = {}
    for address in addresses:
        address_map.setdefault(address.user_id, address)

    for i in range(current + 1, SEED_COUNT + 1):
        customer = customers[(i - 1) % len(customers)]
        employee = employees[(i - 1) % len(employees)] if employees else None
        addr = address_map.get(customer.id)
        coupon = coupons[(i - 1) % len(coupons)] if coupons and i % 3 == 0 else None

        p1 = products[(i - 1) % len(products)]
        p2 = products[(i * 2) % len(products)]
        q1 = 1 + (i % 2)
        q2 = 1 + ((i + 1) % 2)
        price1 = p1.discount_price if p1.discount_price is not None else p1.price
        price2 = p2.discount_price if p2.discount_price is not None else p2.price
        subtotal = (price1 * q1) + (price2 * q2)
        discount = _calc_discount(subtotal, coupon)
        taxable = subtotal - discount
        tax = (taxable * Decimal("0.12")).quantize(Decimal("0.01"))
        total = (taxable + tax).quantize(Decimal("0.01"))

        status = ORDER_STATUSES[(i - 1) % len(ORDER_STATUSES)]
        payment_status = PaymentStatus.PAID if status in {OrderStatus.DELIVERED, OrderStatus.SHIPPED} else PaymentStatus.PENDING

        order = Order(
            order_number=f"SEEDORD{i:06d}",
            customer_id=customer.id,
            assigned_employee_id=employee.id if employee else None,
            coupon_id=coupon.id if coupon else None,
            status=status,
            payment_status=payment_status,
            delivery_type=DeliveryType.HOME_DELIVERY if i % 2 == 0 else DeliveryType.STORE_PICKUP,
            payment_provider="cod" if i % 3 == 0 else ("stripe" if i % 3 == 1 else "razorpay"),
            payment_reference=f"SEEDPAY{i:08d}",
            shipping_address_id=addr.id if addr else None,
            billing_address_id=addr.id if addr else None,
            subtotal=subtotal.quantize(Decimal("0.01")),
            tax=tax,
            discount=discount,
            total=total,
            invoice_url=f"/invoices/seedord-{i:06d}.pdf",
        )
        db.add(order)
        db.flush()

        db.add(
            OrderItem(
                order_id=order.id,
                product_id=p1.id,
                quantity=q1,
                unit_price=price1,
                total_price=(price1 * q1).quantize(Decimal("0.01")),
                size=SIZES[i % len(SIZES)],
                color=COLORS[i % len(COLORS)],
            )
        )
        db.add(
            OrderItem(
                order_id=order.id,
                product_id=p2.id,
                quantity=q2,
                unit_price=price2,
                total_price=(price2 * q2).quantize(Decimal("0.01")),
                size=SIZES[(i + 1) % len(SIZES)],
                color=COLORS[(i + 1) % len(COLORS)],
            )
        )
        p1.sold_count += q1
        p2.sold_count += q2

    db.commit()
    return db.query(Order).order_by(Order.id).all()


def _seed_shipments(db, orders: list[Order]) -> None:
    current = _count(Shipment, db)
    existing_order_ids = {row.order_id for row in db.query(Shipment.order_id).all()}
    carrier_pool = ["BlueDart", "Delhivery", "Ecom Express", "DHL"]

    added = 0
    for order in orders:
        if current + added >= SEED_COUNT:
            break
        if order.id in existing_order_ids:
            continue
        db.add(
            Shipment(
                order_id=order.id,
                carrier=carrier_pool[(order.id - 1) % len(carrier_pool)],
                tracking_number=f"TRK{order.id:010d}",
                status="In Transit" if order.status in {OrderStatus.SHIPPED, OrderStatus.OUT_FOR_DELIVERY} else "Created",
                eta=datetime.now(UTC) + timedelta(days=(order.id % 6) + 1),
            )
        )
        added += 1
    db.commit()


def _seed_blog(db, admin: User) -> None:
    current_categories = _count(BlogCategory, db)
    if not db.query(BlogCategory).filter(BlogCategory.slug == "style-tips").first():
        db.add(BlogCategory(name="Style Tips", slug="style-tips", description="Shoe styling and care tips."))
        db.commit()
        current_categories += 1

    for i in range(current_categories + 1, SEED_COUNT + 1):
        db.add(
            BlogCategory(
                name=f"Blog Category {i}",
                slug=f"blog-category-{i}",
                description=f"Seeded blog category {i}.",
            )
        )
    db.commit()

    categories = db.query(BlogCategory).order_by(BlogCategory.id).all()
    current_posts = _count(BlogPost, db)
    for i in range(current_posts + 1, SEED_COUNT + 1):
        category = categories[(i - 1) % len(categories)] if categories else None
        db.add(
            BlogPost(
                title=f"Footwear Guide {i}",
                slug=f"footwear-guide-{i}",
                excerpt=f"Quick tips from seeded blog post {i}.",
                content=f"This is seeded content for blog post {i}. It helps testing blog listing and detail pages.",
                image_url=f"https://picsum.photos/seed/blog{i}/1000/700",
                is_featured=i % 5 == 0,
                is_published=True,
                category_id=category.id if category else None,
                author_id=admin.id,
            )
        )
    db.commit()


def _seed_contacts(db) -> None:
    current = _count(ContactMessage, db)
    for i in range(current + 1, SEED_COUNT + 1):
        db.add(
            ContactMessage(
                name=f"Visitor {i}",
                email=f"visitor{i}@example.com",
                subject=CONTACT_SUBJECTS[(i - 1) % len(CONTACT_SUBJECTS)],
                message=f"This is seeded contact message number {i}.",
                is_resolved=i % 3 == 0,
            )
        )
    db.commit()


def _seed_inventory_logs(db, products: list[Product], admin: User) -> None:
    current = _count(InventoryLog, db)
    for i in range(current + 1, SEED_COUNT + 1):
        product = products[(i - 1) % len(products)]
        delta = SEED_RANDOM.choice([-5, -3, -2, 2, 4, 7, 10])
        db.add(
            InventoryLog(
                product_id=product.id,
                delta=delta,
                reason=f"Seed inventory adjustment {i}",
                created_by_id=admin.id,
            )
        )
    db.commit()


def _seed_employee_activity(db, employees: list[User], admin: User) -> None:
    actors = [admin] + employees
    actions = ["create_employee", "update_order", "inventory_update", "customer_support", "shipment_update"]
    current = _count(EmployeeActivity, db)
    for i in range(current + 1, SEED_COUNT + 1):
        actor = actors[(i - 1) % len(actors)]
        db.add(
            EmployeeActivity(
                employee_id=actor.id,
                action=actions[(i - 1) % len(actions)],
                details=f"Seed activity log {i} for testing audit trails.",
            )
        )
    db.commit()


def _print_summary(db) -> None:
    summary_models = [
        ("users", User),
        ("addresses", Address),
        ("employee_activities", EmployeeActivity),
        ("categories", Category),
        ("products", Product),
        ("product_images", ProductImage),
        ("reviews", Review),
        ("inventory_logs", InventoryLog),
        ("wishlist_items", WishlistItem),
        ("cart_items", CartItem),
        ("coupons", Coupon),
        ("orders", Order),
        ("order_items", OrderItem),
        ("shipments", Shipment),
        ("blog_categories", BlogCategory),
        ("blog_posts", BlogPost),
        ("contact_messages", ContactMessage),
    ]
    print("\nSeed summary:")
    for label, model in summary_models:
        print(f"  {label}: {_count(model, db)}")


def seed_admin() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        _normalize_reserved_local_emails(db)
        admin = _ensure_admin(db)
        employees, customers = _seed_users(db)
        categories = _seed_categories(db)
        products = _seed_products(db, categories)
        addresses = _seed_addresses(db, customers)
        _seed_reviews(db, customers, products)
        coupons = _seed_coupons(db)
        _seed_wishlist_and_cart(db, customers, products)
        orders = _seed_orders(db, customers, employees, addresses, products, coupons)
        _seed_shipments(db, orders)
        _seed_blog(db, admin)
        _seed_contacts(db)
        _seed_inventory_logs(db, products, admin)
        _seed_employee_activity(db, employees, admin)

        # Ensure each customer has at least one default address for checkout tests.
        for customer in customers:
            has_address = db.query(Address).filter(and_(Address.user_id == customer.id, Address.is_default_shipping.is_(True))).first()
            if not has_address:
                db.add(
                    Address(
                        user_id=customer.id,
                        label="home",
                        line1=f"{200 + customer.id}, Checkout Street",
                        city=CITIES[customer.id % len(CITIES)],
                        state=STATES[customer.id % len(STATES)],
                        country="India",
                        postal_code=f"560{customer.id:03d}",
                        is_default_shipping=True,
                        is_default_billing=True,
                    )
                )
        db.commit()

        _print_summary(db)
        print("\nSeeding complete.")
    finally:
        db.close()


if __name__ == "__main__":
    seed_admin()
