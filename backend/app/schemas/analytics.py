from pydantic import BaseModel


class AdminAnalytics(BaseModel):
    total_revenue: float
    total_orders: int
    pending_orders: int
    low_stock_products: int
    total_customers: int
    best_selling_products: list[dict]


class EmployeeAnalytics(BaseModel):
    assigned_orders: int
    shipped_today: int
    pending_queries: int
