import asyncio
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
import models
from auth import hash_password

SEED_POSTS = [
    {
        "title": "The Future of Artificial Intelligence",
        "content": "Artificial Intelligence is evolving at an unprecedented pace. From generative models to AGI predictions, the landscape is changing daily. How will society adapt to these paradigm shifts? The focus is now on alignment and ethical deployment."
    },
    {
        "title": "Machine Learning in Production",
        "content": "Deploying ML models is often harder than training them. MLOps practices like model registries, automated CI/CD pipelines for data, and drift monitoring are becoming essential skills for any data scientist or engineer."
    },
    {
        "title": "Rust vs Python: The Best of Both Worlds",
        "content": "Python's ease of use combined with Rust's performance is creating a new ecosystem. Tools like Ruff and Polars show that we can write core logic in Rust and expose it to Python for the ultimate developer experience."
    },
    {
        "title": "Why Ronaldo is Better Than Messi (Opinion)",
        "content": "The debate has raged for over a decade. Some argue Messi has more natural talent, but Ronaldo's incredible work ethic, adaptability across different leagues (Premier League, La Liga, Serie A), and sheer athleticism make him the ultimate football machine."
    },
    {
        "title": "The Rise of FastAPI",
        "content": "FastAPI has taken the Python web development world by storm. Its automatic OpenAPI docs, reliance on Pydantic for validation, and native async support make it a joy to build modern APIs."
    },
    {
        "title": "Understanding Large Language Models",
        "content": "LLMs like GPT-4 and Claude are transforming how we interact with computers. They are essentially predicting the next token, but the emergent abilities they showcase—reasoning, coding, and creativity—are mind-boggling."
    },
    {
        "title": "Is Web3 Dead?",
        "content": "After the massive hype cycle, Web3 seems to have quieted down. However, builders are still quietly developing decentralized infrastructure. Will we see a resurgence, or was it just a fad?"
    },
    {
        "title": "The Magic of React Server Components",
        "content": "React Server Components (RSC) represent a fundamental shift in how we build React applications. By moving rendering to the server, we can ship zero JavaScript to the client for static parts of our app."
    },
    {
        "title": "CSS Grid vs Flexbox",
        "content": "While Flexbox is great for one-dimensional layouts (rows or columns), CSS Grid brings true two-dimensional layout capabilities to the web. Mastering both is key to modern web design."
    },
    {
        "title": "The Importance of Sleep for Developers",
        "content": "We often brag about pulling all-nighters, but sleep deprivation kills productivity and code quality. Prioritizing 8 hours of sleep is the best 'productivity hack' you can implement."
    },
    {
        "title": "Messi's World Cup Triumph",
        "content": "For many, winning the World Cup cemented Messi as the undisputed GOAT. The fairy-tale ending in Qatar was a beautiful moment in sports history, regardless of where you stand on the debate."
    },
    {
        "title": "Getting Started with Go",
        "content": "Go's simplicity and built-in concurrency primitives make it an excellent choice for backend systems. It compiles to a single binary and is incredibly fast. Let's look at why you should learn Go this year."
    }
]

async def seed_data(db: AsyncSession):
    # Check if there are any posts
    result = await db.execute(select(func.count(models.Post.id)))
    count = result.scalar_one()
    
    if count >= 10:
        return # Database already seeded

    # Ensure a default user exists
    result = await db.execute(select(models.User).where(models.User.username == "admin"))
    admin = result.scalars().first()
    
    if not admin:
        admin = models.User(
            username="admin",
            email="admin@example.com",
            password_hash=hash_password("adminpassword123")
        )
        db.add(admin)
        await db.commit()
        await db.refresh(admin)

    # Add posts
    for post_data in SEED_POSTS:
        # check if title already exists to prevent duplicates if partially seeded
        result = await db.execute(select(models.Post).where(models.Post.title == post_data["title"]))
        if not result.scalars().first():
            post = models.Post(
                title=post_data["title"],
                content=post_data["content"],
                user_id=admin.id
            )
            db.add(post)
    
    await db.commit()
