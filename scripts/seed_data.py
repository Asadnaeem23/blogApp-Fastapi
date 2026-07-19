import asyncio
from datetime import UTC, datetime, timedelta

from sqlalchemy import delete, func, select

from auth import hash_password
from database import Base, engine, SessionLocal
import models

USERS = [
    {"username": "aisha_ai", "email": "aisha.ai@example.com", "password": "AishaPass123"},
    {"username": "bilal_ml", "email": "bilal.ml@example.com", "password": "BilalPass123"},
    {"username": "sara_dev", "email": "sara.dev@example.com", "password": "SaraPass123"},
    {"username": "hamza_sports", "email": "hamza.sports@example.com", "password": "HamzaPass123"},
]

POSTS = [
    ("aisha_ai", "How AI Assistants Are Changing Everyday Work", "AI assistants are moving from novelty tools into everyday productivity partners. They help draft emails, summarize long documents, generate ideas, explain code, and automate repetitive tasks. The real value appears when humans use them as collaborators while still applying judgment, taste, and domain knowledge."),
    ("aisha_ai", "Responsible AI Needs More Than Good Intentions", "Responsible AI means testing systems for bias, privacy risks, hallucinations, and misuse before they affect users. Teams need clear evaluation data, human review paths, audit logs, and honest product limits. Trust is built through careful engineering, not marketing language."),
    ("bilal_ml", "Machine Learning Is Pattern Learning, Not Magic", "Machine learning systems improve by finding patterns in examples. A model trained on clean, relevant data can make useful predictions, but weak data leads to weak results. Feature quality, evaluation metrics, and careful validation often matter more than choosing the flashiest algorithm."),
    ("bilal_ml", "Why Overfitting Breaks ML Models", "Overfitting happens when a model memorizes training data instead of learning general patterns. It may score beautifully during development and then fail on new examples. Regularization, cross-validation, simpler models, and better datasets are classic ways to fight it."),
    ("sara_dev", "Python Remains the Friendly Giant of Programming", "Python is popular because it is readable, flexible, and surrounded by excellent libraries. It works well for web apps, automation, AI, data science, scripting, and education. Its speed is not always perfect, but its developer speed is hard to beat."),
    ("sara_dev", "JavaScript Owns the Browser and Much More", "JavaScript started as the language of the web browser, but it now powers servers, mobile apps, desktop tools, and build systems. The ecosystem can feel noisy, yet its reach is unmatched. If an app needs an interactive front end, JavaScript is usually nearby."),
    ("sara_dev", "Rust Makes Systems Programming Feel Safer", "Rust focuses on memory safety without giving up low-level control. Its ownership model takes time to learn, but it prevents entire classes of bugs. For performance-sensitive services, CLIs, embedded work, and infrastructure tools, Rust has become a serious contender."),
    ("sara_dev", "FastAPI Is a Great Match for Modern APIs", "FastAPI combines Python type hints, automatic documentation, validation, and strong async support. It lets developers build clean APIs quickly while keeping the code readable. For learning backend development, it gives a practical path from simple routes to production-style patterns."),
    ("aisha_ai", "Generative AI Works Best With Clear Prompts", "A good prompt gives context, constraints, examples, and a clear target. Instead of asking for a vague answer, explain the audience, format, tone, and success criteria. Prompting is not magic wording; it is structured communication with a probabilistic system."),
    ("bilal_ml", "Data Cleaning Is the Hidden ML Superpower", "Before training a model, teams spend serious time fixing labels, removing duplicates, handling missing values, and checking outliers. Clean data makes models easier to train and easier to trust. Many ML wins come from better data work rather than bigger models."),
    ("hamza_sports", "Ronaldo Is Far Better Than Messi: The Case", "Cristiano Ronaldo's supporters point to his athletic dominance, aerial ability, Champions League record, goal scoring across multiple leagues, and relentless longevity. Messi is extraordinary, but Ronaldo's adaptability and physical evolution make the debate far closer than casual fans admit."),
    ("hamza_sports", "Greatness in Football Depends on What You Value", "Football debates often become emotional because fans value different things. Some prefer playmaking, dribbling, and vision. Others value clutch goals, athleticism, mentality, and success in different environments. That is why the Ronaldo versus Messi argument never really ends."),
]


async def main() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with SessionLocal() as db:
        await db.execute(delete(models.PasswordResetToken))
        await db.execute(delete(models.Post))
        await db.execute(delete(models.User))
        await db.commit()

        users_by_name = {}
        for user_data in USERS:
            user = models.User(
                username=user_data["username"],
                email=user_data["email"],
                password_hash=hash_password(user_data["password"]),
            )
            db.add(user)
            users_by_name[user_data["username"]] = user

        await db.flush()

        base_time = datetime.now(UTC) - timedelta(days=len(POSTS))
        for index, (username, title, content) in enumerate(POSTS, start=1):
            db.add(
                models.Post(
                    title=title,
                    content=content,
                    user_id=users_by_name[username].id,
                    date_posted=base_time + timedelta(days=index),
                )
            )

        await db.commit()

        user_count = await db.scalar(select(func.count(models.User.id)))
        post_count = await db.scalar(select(func.count(models.Post.id)))
        print(f"Seeded {user_count} users and {post_count} posts.")
        print("Login users:")
        for user_data in USERS:
            print(f"- {user_data['email']} / {user_data['password']}")


if __name__ == "__main__":
    asyncio.run(main())
