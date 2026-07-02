from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.dependencies import require_roles
from app.database.session import get_db
from app.models.commerce import BlogCategory, BlogPost, ContactMessage
from app.models.user import User
from app.schemas.common import MessageResponse
from app.schemas.content import BlogCategoryCreate, BlogPostCreate, BlogPostRead, ContactMessageCreate, ContactMessageRead
from app.utils.enums import UserRole

router = APIRouter(tags=["Content"])


@router.get("/blog/posts", response_model=list[BlogPostRead])
def list_blog_posts(db: Session = Depends(get_db)) -> list[BlogPost]:
    stmt = select(BlogPost).where(BlogPost.is_published.is_(True)).order_by(BlogPost.created_at.desc())
    return list(db.execute(stmt).scalars().all())


@router.get("/blog/posts/{slug}", response_model=BlogPostRead)
def get_blog_post(slug: str, db: Session = Depends(get_db)) -> BlogPost:
    post = db.execute(select(BlogPost).where(BlogPost.slug == slug, BlogPost.is_published.is_(True))).scalars().first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    return post


@router.post("/blog/categories", response_model=MessageResponse)
def create_blog_category(
    payload: BlogCategoryCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
) -> MessageResponse:
    category = BlogCategory(**payload.model_dump())
    db.add(category)
    db.commit()
    return MessageResponse(message="Blog category created")


@router.post("/blog/posts", response_model=BlogPostRead)
def create_blog_post(
    payload: BlogPostCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
) -> BlogPost:
    post = BlogPost(**payload.model_dump(), author_id=current_user.id)
    db.add(post)
    db.commit()
    db.refresh(post)
    return post


@router.post("/contact", response_model=MessageResponse)
def submit_contact(payload: ContactMessageCreate, db: Session = Depends(get_db)) -> MessageResponse:
    msg = ContactMessage(**payload.model_dump())
    db.add(msg)
    db.commit()
    return MessageResponse(message="Your message has been received")


@router.get("/contact/messages", response_model=list[ContactMessageRead])
def list_contact_messages(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.EMPLOYEE)),
) -> list[ContactMessage]:
    stmt = select(ContactMessage).order_by(ContactMessage.created_at.desc())
    return list(db.execute(stmt).scalars().all())
