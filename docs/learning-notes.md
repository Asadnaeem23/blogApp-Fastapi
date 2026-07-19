# FastAPI Learning Notes

(Notes will be appended when you say "update notes".)

## 2026-05-16

- FastAPI accepts both sync (`def`) and async (`async def`) path operations.
- Dicts and lists returned from endpoints are automatically serialized to JSON.
- Auto docs are available at `/docs` (Swagger UI) and `/redoc` (ReDoc).
- `HTMLResponse` is used when you want to return HTML instead of JSON.
- `include_in_schema=False` hides a route from the generated docs.

### Current app routes (from app/main.py)

- `GET /` returns JSON: `{ "message": "Hello World" }`
- `GET /books` returns the `books` list.
- `GET /book1` and `GET /api/book1` both return HTML for the first book.

### Running with auto-reload

- Use Uvicorn with reload during learning:
    - `D:\FastApi\fastapi-learning\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --app-dir D:\FastApi\fastapi-learning`

### TemplateResponse breakdown (HTML rendering)

Code pattern:

```python
def home(request: Request):
        return templates.TemplateResponse(
                request,
                "home.html",
                {"books": books}
        )
```

Step by step:

- `def home(request: Request)`
    - Defines a path operation function named `home`.
    - `request` is the incoming HTTP request object.
    - `Request` is a type hint from `from fastapi import Request`.
- `templates.TemplateResponse(...)`
    - Renders an HTML template and returns it as an HTTP response.
- Parameter 1: `request`
    - Required by Jinja2/Starlette for template context and URL generation.
- Parameter 2: `"home.html"`
    - The template file name inside the `templates/` folder.
- Parameter 3: `{ "books": books }`
    - Context dictionary sent to the template.
    - Keys become variables in the HTML template.

Example usage inside a template:

```html
{% for book in books %}
    <h1>{{ book.title }}</h1>
{% endfor %}
```

Example minimal flow:

```python
from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates

app = FastAPI()
templates = Jinja2Templates(directory="templates")

books = [
        {"title": "Python"},
        {"title": "FastAPI"}
]

@app.get("/")
def home(request: Request):
        return templates.TemplateResponse(
                request,
                "home.html",
                {"books": books}
        )
```

## 2026-05-17

### What the current app does (from app/main.py)

- Uses Jinja templates with `Jinja2Templates(directory="templates")`.
- Serves static files from `static/` with `app.mount("/static", ...)`.
- Keeps posts in an in-memory list named `posts`.

### Current routes and responses

- `GET /` and `GET /posts` render `home.html` with all posts.
- `GET /api/posts` returns the `posts` list as JSON.
- `GET /api/posts/{post_id}` renders `post.html` for a single post.

### Post lookup helper

The `find_post(post_id)` helper searches the list and returns the post or `None`:

```python
def find_post(post_id: int) -> dict | None:
    for post in posts:
        if post["id"] == post_id:
            return post
    return None
```

This keeps the lookup logic in one place and makes both API and template routes easier to read.

### TemplateResponse syntax (HTML rendering)

Code pattern used in the project:

```python
@app.get("/posts", include_in_schema=False, name="posts")
def home(request: Request):
    return templates.TemplateResponse(
        request,
        "home.html",
        {"posts": posts, "title": "Home"},
    )
```

Step by step:

- `@app.get("/posts", ...)` registers the URL path and HTTP method.
- `def home(request: Request)` declares the handler and receives the request object.
- `templates.TemplateResponse(...)` renders the HTML template.
- Argument 1: `request` (required by Jinja2/Starlette for URL generation).
- Argument 2: the template file name (for example, `"home.html"`).
- Argument 3: a context dict (keys become variables inside the template).

### Single post page (post.html)

Route pattern:

```python
@app.get("/api/posts/{post_id}", include_in_schema=False, name="post_detail")
def post_detail(post_id: int, request: Request):
    post = find_post(post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post with id {post_id} not found",
        )

    title = post["title"][:50]
    return templates.TemplateResponse(
        request,
        "post.html",
        {"post": post, "title": title},
    )
```

Key syntax points:

- `post_id: int` makes FastAPI validate and convert the URL parameter.
- `HTTPException` is used for a clean 404 response when no post is found.
- `name="post_detail"` lets templates link to the route using `url_for`.

### Validation and params recap

- Path params come from the URL pattern, for example `/api/posts/{post_id}`.
- Type hints like `post_id: int` perform validation and conversion automatically.
- If validation fails (like a non-integer value), FastAPI returns a 422 error.

### Template link rendering (url_for)

Template line:

```html
<a class="article-title" href="{{ url_for('post_detail', post_id=post.id) }}">{{ post.title }}</a>
```

How it renders:

- `{{ ... }}` is a Jinja2 expression that outputs a value into HTML.
- `url_for('post_detail', post_id=post.id)` builds a URL for the route named `post_detail`.
- The route name comes from the FastAPI decorator: `@app.get(..., name="post_detail")`.
- `post_id=post.id` fills the path parameter in the URL.

Example result (if `post.id == 2`):

```html
<a class="article-title" href="/api/posts/2">Python is Great for Web Development</a>
```
