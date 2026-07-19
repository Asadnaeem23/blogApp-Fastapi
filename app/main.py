from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from starlette.exceptions import HTTPException as StarletteHTTPException

import models
from auth import ensure_post_owner, get_current_user
from database import Base, engine, get_db
from pagination import Pagination, build_pagination_meta
from routers import users, posts
from schema import PaginatedPostResponse, PostCreate, PostResponse, PostUpdate, UserPublic, UserPrivate, UserUpdate


app = FastAPI()
app.include_router(users.router)
app.include_router(posts.router)

async def get_post_or_404(db: AsyncSession, post_id: int) -> models.Post:
    result = await db.execute(
        select(models.Post)
        .options(selectinload(models.Post.author))
        .where(models.Post.id == post_id)
    )
    post = result.scalars().first()
    if post:
        return post
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")


@app.on_event("startup")
async def create_tables() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    from database import SessionLocal
    from seed import seed_data
    async with SessionLocal() as db:
        await seed_data(db)

app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/media", StaticFiles(directory="media"), name="media")

templates = Jinja2Templates(directory="templates")


@app.get("/", include_in_schema=False, name="home")
@app.get("/posts", include_in_schema=False, name="posts")
async def home(
    request: Request,
    p: Annotated[Pagination, Depends()],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    total = (
        await db.execute(select(func.count(models.Post.id)).select_from(models.Post))
    ).scalar_one()
    pagination = build_pagination_meta(total, p.page, p.limit)
    result = await db.execute(
        select(models.Post)
        .options(selectinload(models.Post.author))
        .order_by(models.Post.date_posted.desc())
        .offset(pagination.skip)
        .limit(pagination.limit)
    )
    posts = result.scalars().all()
    return templates.TemplateResponse(
        request,
        "home.html",
        {"posts": posts, "pagination": pagination, "title": "Home"},
    )


@app.get("/posts/new", include_in_schema=False, name="create_post_page")
async def create_post_page(request: Request):
    """Serve the 'Create Post' form page."""
    # AUTH TODO: When you add authentication, you can remove this page route
    # guard and instead check if the user is logged in. If not, redirect to login.
    return templates.TemplateResponse(
        request,
        "create_post.html",
        {"title": "New Post"},
    )


@app.get("/posts/{post_id}", include_in_schema=False, name="post_detail")
async def post_page(request: Request, post_id: int, db: Annotated[AsyncSession, Depends(get_db)]):
    post = await get_post_or_404(db, post_id)
    title = post.title[:50]
    return templates.TemplateResponse(
        request,
        "post.html",
        {"post": post, "title": title},
    )



@app.get("/users/{user_id}/posts", include_in_schema=False, name="user_posts")
async def user_posts_page(
    request: Request,
    user_id: int,
    p: Annotated[Pagination, Depends()],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(select(models.User).where(models.User.id == user_id))
    user = result.scalars().first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    total = (
        await db.execute(
            select(func.count(models.Post.id)).where(models.Post.user_id == user_id)
        )
    ).scalar_one()
    pagination = build_pagination_meta(total, p.page, p.limit)
    result = await db.execute(
        select(models.Post)
        .options(selectinload(models.Post.author))
        .where(models.Post.user_id == user_id)
        .order_by(models.Post.date_posted.desc())
        .offset(pagination.skip)
        .limit(pagination.limit)
    )
    posts = result.scalars().all()
    return templates.TemplateResponse(
        request,
        "user_posts.html",
        {
            "posts": posts,
            "pagination": pagination,
            "user": user,
            "title": f"{user.username}'s Posts",
        },
    )




# ─── Form Pages ────────────────────────────────────────────────────────────────
# These routes only SERVE the HTML page. The actual create/edit/delete
# is handled by JavaScript fetch() calls to the /api/ endpoints above.
# This is a common pattern: separate your "page routes" from "API routes".


@app.get("/users/new", include_in_schema=False, name="create_user_page")
async def create_user_page(request: Request):
    """Serve the 'Create User' form page."""
    return templates.TemplateResponse(
        request,
        "create_user.html",
        {"title": "Register"},
    )




@app.get("/posts/{post_id}/edit", include_in_schema=False, name="edit_post_page")
async def edit_post_page(
    request: Request,
    post_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Serve the 'Edit Post' form page. The JS will fetch post data from the API."""
    # AUTH TODO: When you add authentication, check that the logged-in user
    # is the author of this post. If not, return 403 Forbidden.
    post = await get_post_or_404(db, post_id)
    return templates.TemplateResponse(
        request,
        "edit_post.html",
        {"post": post, "title": f"Edit — {post.title[:40]}"},
    )

@app.get("/login", include_in_schema=False)
async def login_page(request: Request):
    return templates.TemplateResponse(
        request,
        "login.html",
        {"title": "Login"},
    )


@app.get("/register", include_in_schema=False)
async def register_page(request: Request):
    return templates.TemplateResponse(
        request,
        "register.html",
        {"title": "Register"},
    )

@app.get("/password-reset", include_in_schema=False, name="password_reset_request_page")
async def password_reset_request_page(request: Request):
    return templates.TemplateResponse(
        request,
        "password_reset_request.html",
        {"title": "Reset Password"},
    )


@app.get("/password-reset/{token}", include_in_schema=False, name="password_reset_confirm_page")
async def password_reset_confirm_page(request: Request, token: str):
    return templates.TemplateResponse(
        request,
        "password_reset_confirm.html",
        {"title": "Set New Password", "token": token},
    )



@app.exception_handler(StarletteHTTPException)
async def general_http_exception_handler(request: Request, exception: StarletteHTTPException):
    message = (
        exception.detail
        if exception.detail
        else "An error occurred. Please check your request and try again."
    )
    if request.url.path.startswith("/api"):
        return JSONResponse(
            status_code=exception.status_code,
            content={"detail": message},
        )
    return templates.TemplateResponse(
        request,
        "error.html",
        {
            "status_code": exception.status_code,
            "title": exception.status_code,
            "message": message,
        },
        status_code=exception.status_code,
    )



@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exception: RequestValidationError):
    if request.url.path.startswith("/api"):
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content={"detail": exception.errors()},
        )
    return templates.TemplateResponse(
        request,
        "error.html",
        {
            "status_code": status.HTTP_422_UNPROCESSABLE_CONTENT,
            "title": status.HTTP_422_UNPROCESSABLE_CONTENT,
            "message": "Invalid request. Please check your input and try again.",
        },
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
    )
