import secrets
from datetime import UTC, datetime
from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.core.config import get_settings
from app.models.commerce import CartItem, Coupon, Order, OrderItem, Shipment, WishlistItem
from app.models.product import InventoryLog, Product
from app.models.user import Address, User
from app.repositories.order_repository import OrderRepository
from app.schemas.commerce import CartSummary, CheckoutRequest
from app.utils.enums import CouponType, DeliveryType, OrderStatus, PaymentStatus


class CommerceService:
    def __init__(self, db: Session):
        self.db = db
        self.settings = get_settings()
        self.orders = OrderRepository(db)

    def _effective_price(self, product: Product) -> Decimal:
        return product.discount_price if product.discount_price is not None else product.price

    def _cart_items(self, user_id: int) -> list[CartItem]:
        stmt = (
            select(CartItem)
            .options(joinedload(CartItem.product).joinedload(Product.images))
            .where(CartItem.user_id == user_id)
            .order_by(CartItem.created_at.desc())
        )
        return list(self.db.execute(stmt).unique().scalars().all())

    def wishlist_items(self, user_id: int) -> list[WishlistItem]:
        stmt = select(WishlistItem).options(joinedload(WishlistItem.product).joinedload(Product.images)).where(WishlistItem.user_id == user_id)
        return list(self.db.execute(stmt).unique().scalars().all())

    def add_to_wishlist(self, user_id: int, product_id: int) -> WishlistItem:
        existing = self.db.execute(
            select(WishlistItem).where(WishlistItem.user_id == user_id, WishlistItem.product_id == product_id)
        ).scalars().first()
        if existing:
            return existing
        product = self.db.get(Product, product_id)
        if not product or not product.is_active:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
        item = WishlistItem(user_id=user_id, product_id=product_id)
        self.db.add(item)
        self.db.commit()
        self.db.refresh(item)
        return item

    def remove_from_wishlist(self, user_id: int, product_id: int) -> None:
        item = self.db.execute(
            select(WishlistItem).where(WishlistItem.user_id == user_id, WishlistItem.product_id == product_id)
        ).scalars().first()
        if item:
            self.db.delete(item)
            self.db.commit()

    def add_to_cart(
        self,
        user_id: int,
        product_id: int,
        quantity: int,
        selected_size: str | None = None,
        selected_color: str | None = None,
    ) -> CartItem:
        product = self.db.get(Product, product_id)
        if not product or not product.is_active:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
        if product.stock_quantity < quantity:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Insufficient stock")
        item = self.db.execute(
            select(CartItem).where(CartItem.user_id == user_id, CartItem.product_id == product_id)
        ).scalars().first()
        if item:
            item.quantity = min(item.quantity + quantity, 20)
            item.selected_size = selected_size or item.selected_size
            item.selected_color = selected_color or item.selected_color
        else:
            item = CartItem(
                user_id=user_id,
                product_id=product_id,
                quantity=quantity,
                selected_size=selected_size,
                selected_color=selected_color,
            )
            self.db.add(item)
        self.db.commit()
        self.db.refresh(item)
        return item

    def update_cart_item(self, user_id: int, cart_item_id: int, quantity: int) -> CartItem:
        item = self.db.execute(select(CartItem).where(CartItem.user_id == user_id, CartItem.id == cart_item_id)).scalars().first()
        if not item:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cart item not found")
        if item.product.stock_quantity < quantity:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Insufficient stock")
        item.quantity = quantity
        self.db.commit()
        self.db.refresh(item)
        return item

    def remove_cart_item(self, user_id: int, cart_item_id: int) -> None:
        item = self.db.execute(select(CartItem).where(CartItem.user_id == user_id, CartItem.id == cart_item_id)).scalars().first()
        if item:
            self.db.delete(item)
            self.db.commit()

    def _apply_coupon(self, subtotal: Decimal, coupon_code: str | None) -> tuple[Coupon | None, Decimal]:
        if not coupon_code:
            return None, Decimal("0.00")
        coupon = self.db.execute(
            select(Coupon).where(Coupon.code == coupon_code.upper(), Coupon.is_active.is_(True))
        ).scalars().first()
        if not coupon:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid coupon code")
        if coupon.expires_at and coupon.expires_at < datetime.now(UTC):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Coupon expired")
        if coupon.usage_limit is not None and coupon.used_count >= coupon.usage_limit:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Coupon usage exceeded")
        if subtotal < coupon.min_order_value:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Minimum order value is {coupon.min_order_value}",
            )
        if coupon.coupon_type == CouponType.PERCENTAGE:
            discount = (subtotal * coupon.value) / Decimal("100.0")
        else:
            discount = coupon.value
        discount = min(discount, subtotal)
        return coupon, discount.quantize(Decimal("0.01"))

    def cart_summary(self, user_id: int, coupon_code: str | None = None) -> CartSummary:
        cart_items = self._cart_items(user_id)
        subtotal = Decimal("0.00")
        item_payloads = []
        for item in cart_items:
            unit_price = self._effective_price(item.product)
            line_total = unit_price * item.quantity
            subtotal += line_total
            image = item.product.images[0].image_url if item.product.images else None
            item_payloads.append(
                {
                    "id": item.id,
                    "product_id": item.product_id,
                    "quantity": item.quantity,
                    "selected_size": item.selected_size,
                    "selected_color": item.selected_color,
                    "product_name": item.product.name,
                    "product_slug": item.product.slug,
                    "image_url": image,
                    "unit_price": float(unit_price),
                    "line_total": float(line_total),
                }
            )
        _, discount = self._apply_coupon(subtotal, coupon_code)
        taxable = max(subtotal - discount, Decimal("0.00"))
        tax = taxable * Decimal(str(self.settings.tax_rate))
        total = taxable + tax
        return CartSummary(
            items=item_payloads,
            subtotal=float(subtotal.quantize(Decimal("0.01"))),
            tax=float(tax.quantize(Decimal("0.01"))),
            discount=float(discount.quantize(Decimal("0.01"))),
            total=float(total.quantize(Decimal("0.01"))),
            applied_coupon_code=coupon_code,
        )

    def _resolve_address(self, user: User, address_id: int | None, address_payload: dict | None) -> Address | None:
        if address_id:
            address = self.db.execute(select(Address).where(Address.id == address_id, Address.user_id == user.id)).scalars().first()
            if not address:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Address not found")
            return address
        if not address_payload:
            return None
        address = Address(user_id=user.id, **address_payload)
        self.db.add(address)
        self.db.flush()
        return address

    def checkout(self, user: User, payload: CheckoutRequest) -> Order:
        cart_items = self._cart_items(user.id)
        if not cart_items:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cart is empty")

        summary = self.cart_summary(user.id, payload.coupon_code)
        coupon = None
        if payload.coupon_code:
            coupon, _ = self._apply_coupon(Decimal(str(summary.subtotal)), payload.coupon_code)

        shipping = self._resolve_address(user, payload.shipping_address_id, payload.shipping_address)
        billing = self._resolve_address(user, payload.billing_address_id, payload.billing_address)

        order = Order(
            order_number=f"ORD-{datetime.now(UTC).strftime('%Y%m%d')}-{secrets.randbelow(900000) + 100000}",
            customer_id=user.id,
            coupon_id=coupon.id if coupon else None,
            delivery_type=DeliveryType(payload.delivery_type),
            payment_provider=payload.payment_provider,
            payment_status=PaymentStatus.PENDING if payload.payment_provider != "cod" else PaymentStatus.PAID,
            status=OrderStatus.PENDING if payload.payment_provider != "cod" else OrderStatus.CONFIRMED,
            shipping_address_id=shipping.id if shipping else None,
            billing_address_id=billing.id if billing else None,
            subtotal=Decimal(str(summary.subtotal)),
            tax=Decimal(str(summary.tax)),
            discount=Decimal(str(summary.discount)),
            total=Decimal(str(summary.total)),
        )
        self.db.add(order)
        self.db.flush()

        for item in cart_items:
            product = item.product
            if product.stock_quantity < item.quantity:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Insufficient stock for {product.name}")
            unit_price = self._effective_price(product)
            line_total = unit_price * item.quantity
            self.db.add(
                OrderItem(
                    order_id=order.id,
                    product_id=product.id,
                    quantity=item.quantity,
                    unit_price=unit_price,
                    total_price=line_total,
                    size=item.selected_size,
                    color=item.selected_color,
                )
            )
            product.stock_quantity -= item.quantity
            product.sold_count += item.quantity
            self.db.add(
                InventoryLog(
                    product_id=product.id,
                    delta=-item.quantity,
                    reason=f"Order placement {order.order_number}",
                    created_by_id=user.id,
                )
            )
            self.db.delete(item)

        if coupon:
            coupon.used_count += 1

        self.db.commit()
        return self.orders.get(order.id)  # type: ignore[return-value]

    def list_orders_for_user(self, user: User) -> list[Order]:
        if user.role.value == "customer":
            return self.orders.list_for_customer(user.id)
        return self.orders.search()

    def update_order_status(self, order_id: int, new_status: OrderStatus) -> Order:
        order = self.orders.get(order_id)
        if not order:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
        order.status = new_status
        if new_status == OrderStatus.DELIVERED:
            order.payment_status = PaymentStatus.PAID
        self.db.commit()
        return self.orders.get(order_id)  # type: ignore[return-value]

    def assign_order(self, order_id: int, employee_id: int) -> Order:
        order = self.orders.get(order_id)
        employee = self.db.get(User, employee_id)
        if not order:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
        if not employee or employee.role.value != "employee":
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid employee")
        order.assigned_employee_id = employee_id
        self.db.commit()
        return self.orders.get(order_id)  # type: ignore[return-value]

    def add_shipment(self, order_id: int, carrier: str, tracking_number: str) -> Shipment:
        order = self.orders.get(order_id)
        if not order:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
        shipment = order.shipment
        if shipment:
            shipment.carrier = carrier
            shipment.tracking_number = tracking_number
            shipment.status = "In Transit"
        else:
            shipment = Shipment(order_id=order_id, carrier=carrier, tracking_number=tracking_number, status="In Transit")
            self.db.add(shipment)
        order.status = OrderStatus.SHIPPED
        self.db.commit()
        self.db.refresh(shipment)
        return shipment
