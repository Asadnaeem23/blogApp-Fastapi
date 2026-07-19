from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

import models
from auth import ensure_post_owner, get_current_user
from database import get_db
from pagination import Pagination, build_pagination_meta
from schema import PaginatedPostResponse, PostCreate, PostResponse, PostUpdate

router = APIRouter(prefix="/api/posts", tags=["posts"])


@router.get("", response_model=PaginatedPostResponse)
async def get_posts(
	p: Annotated[Pagination, Depends()],
	db: Annotated[AsyncSession, Depends(get_db)],
	title: str | None = Query(default=None),
	author: str | None = Query(default=None),
):
	query = select(models.Post).options(selectinload(models.Post.author))
	count_query = select(func.count(models.Post.id)).select_from(models.Post)

	if title:
		title_filter = models.Post.title.ilike(f"%{title}%")
		query = query.where(title_filter)
		count_query = count_query.where(title_filter)

	if author:
		author_filter = models.User.username.ilike(f"%{author}%")
		query = query.join(models.User).where(author_filter)
		count_query = count_query.join(models.User).where(author_filter)

	total = (await db.execute(count_query)).scalar_one()
	pagination = build_pagination_meta(total, p.page, p.limit)

	result = await db.execute(
		query.order_by(models.Post.date_posted.desc())
		.offset(pagination.skip)
		.limit(pagination.limit),
	)
	posts = result.scalars().all()

	return {"data": posts, "pagination": pagination}


@router.post("", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
async def create_post(
	post: PostCreate,
	current_user: Annotated[models.User, Depends(get_current_user)],
	db: Annotated[AsyncSession, Depends(get_db)],
):
	new_post = models.Post(
		title=post.title,
		content=post.content,
		user_id=current_user.id,
	)
	db.add(new_post)
	await db.commit()
	await db.refresh(new_post)
	return new_post


@router.get("/{post_id}", response_model=PostResponse)
async def get_post(post_id: int, db: Annotated[AsyncSession, Depends(get_db)]):
	result = await db.execute(
		select(models.Post)
		.options(selectinload(models.Post.author))
		.where(models.Post.id == post_id)
	)
	post = result.scalars().first()
	if post:
		return post

	raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")


@router.put("/{post_id}", response_model=PostResponse)
async def update_post_full(
	post_id: int,
	post_data: PostCreate,
	current_user: Annotated[models.User, Depends(get_current_user)],
	db: Annotated[AsyncSession, Depends(get_db)],
):
	result = await db.execute(select(models.Post).where(models.Post.id == post_id))
	post = result.scalars().first()
	if not post:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")

	ensure_post_owner(post, current_user)

	post.title = post_data.title
	post.content = post_data.content
	await db.commit()
	await db.refresh(post)
	return post


@router.patch("/{post_id}", response_model=PostResponse)
async def update_post(
	post_id: int,
	post_data: PostUpdate,
	current_user: Annotated[models.User, Depends(get_current_user)],
	db: Annotated[AsyncSession, Depends(get_db)],
):
	result = await db.execute(select(models.Post).where(models.Post.id == post_id))
	post = result.scalars().first()

	if not post:
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail="Post not found",
		)

	ensure_post_owner(post, current_user)

	if post_data.title is not None:
		post.title = post_data.title

	if post_data.content is not None:
		post.content = post_data.content

	await db.commit()
	await db.refresh(post)
	return post


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_post(
	post_id: int,
	current_user: Annotated[models.User, Depends(get_current_user)],
	db: Annotated[AsyncSession, Depends(get_db)],
):
	result = await db.execute(select(models.Post).where(models.Post.id == post_id))
	post = result.scalars().first()
	if not post:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")

	ensure_post_owner(post, current_user)

	await db.delete(post)
	await db.commit()
