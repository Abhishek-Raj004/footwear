import hmac
import json
from hashlib import sha256

import razorpay
import stripe
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.commerce import Order
from app.utils.enums import PaymentStatus


class PaymentService:
    def __init__(self, db: Session):
        self.db = db
        self.settings = get_settings()
        if self.settings.stripe_secret_key:
            stripe.api_key = self.settings.stripe_secret_key
        self.razor_client = (
            razorpay.Client(auth=(self.settings.razorpay_key_id, self.settings.razorpay_key_secret))
            if self.settings.razorpay_key_id and self.settings.razorpay_key_secret
            else None
        )

    def create_payment(self, order: Order, provider: str) -> dict:
        if provider == "stripe":
            if not self.settings.stripe_secret_key:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Stripe is not configured")
            payment_intent = stripe.PaymentIntent.create(
                amount=int(float(order.total) * 100),
                currency="inr",
                metadata={"order_id": order.id, "order_number": order.order_number},
                automatic_payment_methods={"enabled": True},
            )
            order.payment_provider = "stripe"
            order.payment_reference = payment_intent["id"]
            self.db.commit()
            return {"provider": "stripe", "client_secret": payment_intent["client_secret"], "payment_intent_id": payment_intent["id"]}

        if provider == "razorpay":
            if not self.razor_client:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Razorpay is not configured")
            razor_order = self.razor_client.order.create(
                {"amount": int(float(order.total) * 100), "currency": "INR", "receipt": order.order_number}
            )
            order.payment_provider = "razorpay"
            order.payment_reference = razor_order["id"]
            self.db.commit()
            return {"provider": "razorpay", "order_id": razor_order["id"], "amount": razor_order["amount"]}

        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported payment provider")

    def verify_webhook(self, provider: str, payload: dict, signature: str | None = None) -> dict:
        if provider == "stripe":
            if not self.settings.stripe_webhook_secret:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Stripe webhook secret not set")
            if not signature:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Missing stripe signature")
            try:
                event = stripe.Webhook.construct_event(
                    payload=json.dumps(payload).encode("utf-8"),
                    sig_header=signature,
                    secret=self.settings.stripe_webhook_secret,
                )
            except Exception as exc:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid stripe webhook") from exc
            if event["type"] == "payment_intent.succeeded":
                intent = event["data"]["object"]
                self._mark_paid(intent.get("id"))
            return {"accepted": True, "provider": "stripe"}

        if provider == "razorpay":
            if not self.settings.razorpay_webhook_secret:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Razorpay webhook secret not set")
            if not signature:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Missing razorpay signature")
            digest = hmac.new(
                self.settings.razorpay_webhook_secret.encode("utf-8"),
                json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8"),
                sha256,
            ).hexdigest()
            if not hmac.compare_digest(digest, signature):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid razorpay signature")
            payment_entity = payload.get("payload", {}).get("payment", {}).get("entity", {})
            if payment_entity.get("status") == "captured":
                self._mark_paid(payment_entity.get("order_id"))
            return {"accepted": True, "provider": "razorpay"}

        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported provider")

    def _mark_paid(self, payment_reference: str | None) -> None:
        if not payment_reference:
            return
        order = self.db.query(Order).filter(Order.payment_reference == payment_reference).first()
        if order:
            order.payment_status = PaymentStatus.PAID
            self.db.commit()
