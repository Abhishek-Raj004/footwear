from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr


class BlogCategoryCreate(BaseModel):
    name: str
    slug: str
    description: str | None = None


class BlogPostCreate(BaseModel):
    title: str
    slug: str
    excerpt: str | None = None
    content: str
    image_url: str | None = None
    is_featured: bool = False
    is_published: bool = True
    category_id: int | None = None


class BlogPostRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    public_id: str
    title: str
    slug: str
    excerpt: str | None = None
    content: str
    image_url: str | None = None
    is_featured: bool
    is_published: bool
    category_id: int | None = None
    created_at: datetime
    updated_at: datetime


class ContactMessageCreate(BaseModel):
    name: str
    email: EmailStr
    subject: str
    message: str


class ContactMessageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    subject: str
    message: str
    is_resolved: bool
    created_at: datetime
    updated_at: datetime
