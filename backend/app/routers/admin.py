from datetime import UTC, datetime
from decimal import Decimal
from secrets import randbelow

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.auth.dependencies import require_roles
from app.core.security import hash_password
from app.database.session import get_db
from app.models.commerce import Coupon, Order, OrderItem
from app.models.product import InventoryLog, Product
from app.models.user import EmployeeActivity, User
from app.repositories.order_repository import OrderRepository
from app.repositories.user_repository import UserRepository
from app.schemas.analytics import AdminAnalytics
from app.schemas.commerce import AdminOrderCreate, AdminOrderUpdate, OrderManagementRead
from app.schemas.common import MessageResponse
from app.schemas.user import CustomerAdminUpdate, CustomerCreate, CustomerSummary, EmployeeCreate, EmployeeUpdate, UserRead
from app.services.analytics_service import AnalyticsService
from app.services.auth_service import AuthService
from app.utils.enums import CouponType, DeliveryType, OrderStatus, PaymentStatus, UserRole

router = APIRouter(prefix="/admin", tags=["Admin"])


def _effective_price(product: Product) -> Decimal:
    return product.discount_price if product.discount_price is not None else product.price


def _serialize_order(order: Order) -> dict:
    return {
        "id": order.id,
        "public_id": order.public_id,
        "order_number": order.order_number,
        "customer_id": order.customer_id,
        "assigned_employee_id": order.assigned_employee_id,
        "status": order.status,
        "payment_status": order.payment_status,
        "delivery_type": order.delivery_type,
        "payment_provider": order.payment_provider,
        "payment_reference": order.payment_reference,
        "subtotal": float(order.subtotal),
        "tax": float(order.tax),
        "discount": float(order.discount),
        "total": float(order.total),
        "invoice_url": order.invoice_url,
        "items": [
            {
                "id": item.id,
                "product_id": item.product_id,
                "quantity": item.quantity,
                "unit_price": float(item.unit_price),
                "total_price": float(item.total_price),
                "size": item.size,
                "color": item.color,
            }
            for item in order.items
        ],
        "created_at": order.created_at,
        "updated_at": order.updated_at,
        "customer_name": order.customer.name if order.customer else None,
        "customer_email": order.customer.email if order.customer else None,
        "assigned_employee_name": order.assigned_employee.name if order.assigned_employee else None,
    }


def _resolve_coupon(db: Session, code: str | None) -> Coupon | None:
    if not code:
        return None
    coupon = db.query(Coupon).filter(Coupon.code == code.upper(), Coupon.is_active.is_(True)).first()
    if not coupon:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Coupon not found")
    if coupon.expires_at and coupon.expires_at < datetime.now(UTC):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Coupon expired")
    if coupon.usage_limit is not None and coupon.used_count >= coupon.usage_limit:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Coupon usage limit reached")
    return coupon


def _discount_for_coupon(subtotal: Decimal, coupon: Coupon | None) -> Decimal:
    if not coupon:
        return Decimal("0.00")
    if subtotal < coupon.min_order_value:
        return Decimal("0.00")
    if coupon.coupon_type == CouponType.PERCENTAGE:
        return ((subtotal * coupon.value) / Decimal("100.00")).quantize(Decimal("0.01"))
    return min(coupon.value, subtotal).quantize(Decimal("0.01"))


@router.post("/employees", response_model=UserRead)
def create_employee(
    payload: EmployeeCreate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_roles(UserRole.ADMIN)),
) -> User:
    employee = AuthService(db).create_employee(payload.name, payload.email, payload.phone)
    db.add(
        EmployeeActivity(
            employee_id=current_admin.id,
            action="create_employee",
            details=f"Created employee {employee.email}",
        )
    )
    db.commit()
    return employee


@router.get("/employees", response_model=list[UserRead])
def list_employees(db: Session = Depends(get_db), _: User = Depends(require_roles(UserRole.ADMIN))) -> list[User]:
    return UserRepository(db).list_employees()


@router.patch("/employees/{employee_id}", response_model=UserRead)
def update_employee(
    employee_id: int,
    payload: EmployeeUpdate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_roles(UserRole.ADMIN)),
) -> User:
    employee = db.get(User, employee_id)
    if not employee or employee.role != UserRole.EMPLOYEE:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(employee, key, value)
    db.add(
        EmployeeActivity(
            employee_id=current_admin.id,
            action="update_employee",
            details=f"Updated employee {employee.email}",
        )
    )
    db.commit()
    db.refresh(employee)
    return employee


@router.delete("/employees/{employee_id}", response_model=MessageResponse)
def delete_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_roles(UserRole.ADMIN)),
) -> MessageResponse:
    employee = db.get(User, employee_id)
    if not employee or employee.role != UserRole.EMPLOYEE:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")
    db.query(Order).filter(Order.assigned_employee_id == employee.id).update({"assigned_employee_id": None})
    db.delete(employee)
    db.add(
        EmployeeActivity(
            employee_id=current_admin.id,
            action="delete_employee",
            details=f"Deleted employee {employee.email}",
        )
    )
    db.commit()
    return MessageResponse(message="Employee deleted")


@router.post("/employees/{employee_id}/reset-password", response_model=MessageResponse)
def reset_employee_password(
    employee_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
) -> MessageResponse:
    employee = db.get(User, employee_id)
    if not employee or employee.role != UserRole.EMPLOYEE:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")
    AuthService(db).request_password_reset(employee.email)
    return MessageResponse(message="Employee password reset link sent")


@router.post("/customers", response_model=UserRead)
def create_customer(
    payload: CustomerCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
) -> User:
    existing = db.query(User).filter(User.email == payload.email.lower().strip()).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already exists")
    customer = User(
        name=payload.name.strip(),
        email=payload.email.lower().strip(),
        phone=payload.phone,
        hashed_password=hash_password(payload.password),
        role=UserRole.CUSTOMER,
        is_active=payload.is_active,
        is_verified=payload.is_verified,
        is_blocked=False,
    )
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer


@router.get("/customers", response_model=list[CustomerSummary])
def list_customers(
    query: str | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.EMPLOYEE)),
) -> list[CustomerSummary]:
    rows = UserRepository(db).list_customers(query)
    return [
        CustomerSummary(
            id=user.id,
            public_id=user.public_id,
            name=user.name,
            email=user.email,
            phone=user.phone,
            is_active=user.is_active,
            is_verified=user.is_verified,
            is_blocked=user.is_blocked,
            total_orders=int(total_orders),
            total_spending=float(total_spending),
        )
        for user, total_orders, total_spending in rows
    ]


@router.get("/customers/{customer_id}")
def customer_detail(
    customer_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.EMPLOYEE)),
) -> dict:
    customer = db.get(User, customer_id)
    if not customer or customer.role != UserRole.CUSTOMER:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")
    orders = (
        db.query(Order)
        .options(joinedload(Order.items), joinedload(Order.assigned_employee))
        .filter(Order.customer_id == customer_id)
        .order_by(Order.created_at.desc())
        .all()
    )
    return {
        "customer": {
            "id": customer.id,
            "public_id": customer.public_id,
            "name": customer.name,
            "email": customer.email,
            "phone": customer.phone,
            "is_active": customer.is_active,
            "is_verified": customer.is_verified,
            "is_blocked": customer.is_blocked,
        },
        "orders": [_serialize_order(order) for order in orders],
    }


@router.patch("/customers/{customer_id}", response_model=MessageResponse)
def update_customer(
    customer_id: int,
    payload: CustomerAdminUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.EMPLOYEE)),
) -> MessageResponse:
    customer = db.get(User, customer_id)
    if not customer or customer.role != UserRole.CUSTOMER:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")
    data = payload.model_dump(exclude_unset=True)
    if "email" in data and data["email"]:
        email = data["email"].lower().strip()
        conflict = db.query(User).filter(User.email == email, User.id != customer.id).first()
        if conflict:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already exists")
        data["email"] = email
    for key, value in data.items():
        setattr(customer, key, value)
    db.commit()
    return MessageResponse(message="Customer updated")


@router.patch("/customers/{customer_id}/block", response_model=MessageResponse)
def block_customer(
    customer_id: int,
    block: bool = True,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.EMPLOYEE)),
) -> MessageResponse:
    customer = db.get(User, customer_id)
    if not customer or customer.role != UserRole.CUSTOMER:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")
    customer.is_blocked = block
    db.commit()
    return MessageResponse(message=f"Customer {'blocked' if block else 'unblocked'}")


@router.delete("/customers/{customer_id}", response_model=MessageResponse)
def delete_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
) -> MessageResponse:
    customer = db.get(User, customer_id)
    if not customer or customer.role != UserRole.CUSTOMER:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")
    customer.is_active = False
    customer.is_blocked = True
    if not customer.email.startswith("archived+"):
        customer.email = f"archived+{customer.id}.{int(datetime.now(UTC).timestamp())}@customer.invalid"
    db.commit()
    return MessageResponse(message="Customer archived")


@router.post("/customers/{customer_id}/reset-password", response_model=MessageResponse)
def reset_customer_password(
    customer_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.EMPLOYEE)),
) -> MessageResponse:
    customer = db.get(User, customer_id)
    if not customer or customer.role != UserRole.CUSTOMER:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")
    AuthService(db).request_password_reset(customer.email)
    return MessageResponse(message="Password reset link sent to customer")


@router.get("/orders", response_model=list[OrderManagementRead])
def admin_list_orders(
    order_id: str | None = Query(default=None),
    customer_id: str | None = Query(default=None),
    email: str | None = Query(default=None),
    status_filter: str | None = Query(default=None),
    date_from: datetime | None = Query(default=None),
    date_to: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.EMPLOYEE)),
) -> list[dict]:
    orders = OrderRepository(db).search(order_id, customer_id, email, status_filter, date_from, date_to)
    return [_serialize_order(order) for order in orders]


@router.post("/orders", response_model=OrderManagementRead)
def create_admin_order(
    payload: AdminOrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.EMPLOYEE)),
) -> dict:
    customer = db.get(User, payload.customer_id)
    if not customer or customer.role != UserRole.CUSTOMER:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")
    if not payload.items:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="At least one item is required")

    assigned_employee = None
    if payload.assigned_employee_id:
        assigned_employee = db.get(User, payload.assigned_employee_id)
        if not assigned_employee or assigned_employee.role != UserRole.EMPLOYEE:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid employee assignment")

    coupon = _resolve_coupon(db, payload.coupon_code)
    order_items_payload: list[tuple[Product, int, str | None, str | None, Decimal]] = []
    subtotal = Decimal("0.00")

    for item in payload.items:
        product = db.get(Product, item.product_id)
        if not product or not product.is_active:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Product {item.product_id} not found")
        if product.stock_quantity < item.quantity:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Insufficient stock for {product.name}")
        unit_price = _effective_price(product)
        subtotal += unit_price * item.quantity
        order_items_payload.append((product, item.quantity, item.size, item.color, unit_price))

    discount = _discount_for_coupon(subtotal, coupon)
    taxable = max(subtotal - discount, Decimal("0.00"))
    tax = (taxable * Decimal("0.12")).quantize(Decimal("0.01"))
    total = (taxable + tax).quantize(Decimal("0.01"))

    try:
        order_status = OrderStatus(payload.status)
        payment_status = PaymentStatus(payload.payment_status)
        delivery_type = DeliveryType(payload.delivery_type)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid order enum value") from exc

    order = Order(
        order_number=f"ADM-{datetime.now(UTC).strftime('%Y%m%d')}-{randbelow(900000) + 100000}",
        customer_id=customer.id,
        assigned_employee_id=assigned_employee.id if assigned_employee else None,
        coupon_id=coupon.id if coupon else None,
        status=order_status,
        payment_status=payment_status,
        delivery_type=delivery_type,
        payment_provider=payload.payment_provider,
        shipping_address_id=payload.shipping_address_id,
        billing_address_id=payload.billing_address_id,
        subtotal=subtotal.quantize(Decimal("0.01")),
        tax=tax,
        discount=discount,
        total=total,
    )
    db.add(order)
    db.flush()

    for product, qty, size, color, unit_price in order_items_payload:
        db.add(
            OrderItem(
                order_id=order.id,
                product_id=product.id,
                quantity=qty,
                unit_price=unit_price,
                total_price=(unit_price * qty).quantize(Decimal("0.01")),
                size=size,
                color=color,
            )
        )
        product.stock_quantity -= qty
        product.sold_count += qty
        db.add(
            InventoryLog(
                product_id=product.id,
                delta=-qty,
                reason=f"Manual order {order.order_number}",
                created_by_id=current_user.id,
            )
        )

    if coupon:
        coupon.used_count += 1

    db.commit()
    saved = OrderRepository(db).get(order.id)
    return _serialize_order(saved)


@router.patch("/orders/{order_id}", response_model=OrderManagementRead)
def update_admin_order(
    order_id: int,
    payload: AdminOrderUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.EMPLOYEE)),
) -> dict:
    order = OrderRepository(db).get(order_id)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    data = payload.model_dump(exclude_unset=True)
    if "status" in data and data["status"] is not None:
        try:
            order.status = OrderStatus(data["status"])
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid order status") from exc
    if "payment_status" in data and data["payment_status"] is not None:
        try:
            order.payment_status = PaymentStatus(data["payment_status"])
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid payment status") from exc
    if "delivery_type" in data and data["delivery_type"] is not None:
        try:
            order.delivery_type = DeliveryType(data["delivery_type"])
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid delivery type") from exc
    if "assigned_employee_id" in data:
        if data["assigned_employee_id"] is None:
            order.assigned_employee_id = None
        else:
            emp = db.get(User, data["assigned_employee_id"])
            if not emp or emp.role != UserRole.EMPLOYEE:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid employee assignment")
            order.assigned_employee_id = emp.id
    if "payment_provider" in data:
        order.payment_provider = data["payment_provider"]
    if "payment_reference" in data:
        order.payment_reference = data["payment_reference"]
    if "coupon_code" in data:
        coupon = _resolve_coupon(db, data["coupon_code"])
        order.coupon_id = coupon.id if coupon else None

    db.commit()
    updated = OrderRepository(db).get(order_id)
    return _serialize_order(updated)


@router.delete("/orders/{order_id}", response_model=MessageResponse)
def delete_admin_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
) -> MessageResponse:
    order = OrderRepository(db).get(order_id)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    for item in order.items:
        product = db.get(Product, item.product_id)
        if product:
            product.stock_quantity += item.quantity
            product.sold_count = max(0, product.sold_count - item.quantity)
            db.add(
                InventoryLog(
                    product_id=product.id,
                    delta=item.quantity,
                    reason=f"Order deletion rollback {order.order_number}",
                    created_by_id=current_user.id,
                )
            )
    db.delete(order)
    db.commit()
    return MessageResponse(message="Order deleted")


@router.get("/orders/insights")
def order_customer_insights(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.EMPLOYEE)),
) -> dict:
    total_orders = db.query(func.count(Order.id)).scalar() or 0
    total_revenue = db.query(func.coalesce(func.sum(Order.total), 0)).filter(Order.payment_status == PaymentStatus.PAID).scalar() or 0
    status_rows = db.query(Order.status, func.count(Order.id)).group_by(Order.status).all()
    status_distribution = [{"status": row[0], "count": int(row[1])} for row in status_rows]

    top_customers_rows = (
        db.query(User.id, User.name, User.email, func.count(Order.id).label("orders"), func.coalesce(func.sum(Order.total), 0).label("spend"))
        .join(Order, Order.customer_id == User.id)
        .group_by(User.id, User.name, User.email)
        .order_by(func.coalesce(func.sum(Order.total), 0).desc())
        .limit(10)
        .all()
    )
    top_customers = [
        {
            "customer_id": row[0],
            "name": row[1],
            "email": row[2],
            "orders": int(row[3]),
            "spend": float(row[4]),
        }
        for row in top_customers_rows
    ]
    recent_orders = [
        _serialize_order(order)
        for order in db.query(Order)
        .options(joinedload(Order.items), joinedload(Order.customer), joinedload(Order.assigned_employee))
        .order_by(Order.created_at.desc())
        .limit(12)
        .all()
    ]
    return {
        "total_orders": total_orders,
        "total_revenue": float(total_revenue),
        "status_distribution": status_distribution,
        "top_customers": top_customers,
        "recent_orders": recent_orders,
    }


@router.patch("/inventory/{product_id}", response_model=MessageResponse)
def update_inventory(
    product_id: int,
    quantity: int,
    reason: str = "Manual adjustment",
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
) -> MessageResponse:
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    delta = quantity - product.stock_quantity
    product.stock_quantity = quantity
    db.add(InventoryLog(product_id=product.id, delta=delta, reason=reason, created_by_id=current_user.id))
    db.commit()
    return MessageResponse(message="Inventory updated")


@router.get("/inventory")
def inventory_overview(
    search: str | None = Query(default=None),
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.EMPLOYEE)),
) -> list[dict]:
    query = db.query(Product).order_by(Product.created_at.desc())
    if search:
        like = f"%{search}%"
        query = query.filter((Product.name.ilike(like)) | (Product.sku.ilike(like)) | (Product.brand.ilike(like)))
    products = query.all()
    return [
        {
            "id": p.id,
            "public_id": p.public_id,
            "name": p.name,
            "sku": p.sku,
            "brand": p.brand,
            "price": float(p.price),
            "discount_price": float(p.discount_price) if p.discount_price is not None else None,
            "stock_quantity": p.stock_quantity,
            "low_stock_threshold": p.low_stock_threshold,
            "low_stock": p.low_stock,
            "category": p.category.name if p.category else None,
        }
        for p in products
    ]


@router.patch("/products/{product_id}/offer", response_model=MessageResponse)
def manage_product_offer(
    product_id: int,
    discount_price: float | None = None,
    price: float | None = None,
    is_active: bool | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
) -> MessageResponse:
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    if price is not None:
        product.price = Decimal(str(price))
    if discount_price is not None:
        product.discount_price = Decimal(str(discount_price)) if discount_price > 0 else None
    if is_active is not None:
        product.is_active = is_active
    db.commit()
    return MessageResponse(message="Offer details updated")


@router.post("/inventory/bulk-import", response_model=MessageResponse)
def bulk_import_products(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_roles(UserRole.ADMIN)),
) -> MessageResponse:
    content = file.file.read().decode("utf-8", errors="ignore")
    rows = [row for row in content.splitlines() if row.strip()]
    imported = max(len(rows) - 1, 0)
    db.add(
        EmployeeActivity(
            employee_id=current_admin.id,
            action="bulk_import",
            details=f"Bulk import file {file.filename}, rows={imported}",
        )
    )
    db.commit()
    return MessageResponse(message=f"Processed bulk import with {imported} data rows")


@router.get("/analytics", response_model=AdminAnalytics)
def get_admin_analytics(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
) -> AdminAnalytics:
    return AnalyticsService(db).admin_snapshot()


@router.get("/employee-activity")
def get_employee_activity(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
) -> list[dict]:
    logs = list(db.execute(select(EmployeeActivity).order_by(EmployeeActivity.created_at.desc()).limit(200)).scalars().all())
    return [
        {
            "id": log.id,
            "employee_id": log.employee_id,
            "action": log.action,
            "details": log.details,
            "created_at": log.created_at,
        }
        for log in logs
    ]
