import asyncio
import logging
from datetime import UTC, datetime, timedelta

from sqlalchemy import select

from app.database import async_session_maker
from app.models.job import Company, Job, JobStatus, JobType
from app.models.user import User, UserRole
from app.utils.security import hash_password

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def seed_database():
    async with async_session_maker() as session:
        logger.info("Loading local sample data.")

        candidate_email = "candidate@example.com"
        result = await session.execute(select(User).where(User.email == candidate_email))
        candidate = result.scalar_one_or_none()

        if not candidate:
            logger.info("Creating candidate user...")
            candidate = User(
                email=candidate_email,
                hashed_password=hash_password("password123"),
                first_name="Alex",
                last_name="Morgan",
                role=UserRole.CANDIDATE,
                is_active=True,
            )
            session.add(candidate)
            await session.commit()
            await session.refresh(candidate)
        else:
            logger.info("Candidate user already exists.")

        employer1_email = "employer1@example.com"
        result = await session.execute(select(User).where(User.email == employer1_email))
        employer1 = result.scalar_one_or_none()
        
        if not employer1:
            logger.info("Creating employer 1...")
            employer1 = User(
                email=employer1_email,
                hashed_password=hash_password("password123"),
                first_name="Nora",
                last_name="Chen",
                role=UserRole.EMPLOYER,
                is_active=True,
            )
            session.add(employer1)
            await session.commit()
            await session.refresh(employer1)

        employer2_email = "employer2@example.com"
        result = await session.execute(select(User).where(User.email == employer2_email))
        employer2 = result.scalar_one_or_none()
        
        if not employer2:
            logger.info("Creating employer 2...")
            employer2 = User(
                email=employer2_email,
                hashed_password=hash_password("password123"),
                first_name="Elias",
                last_name="Bekele",
                role=UserRole.EMPLOYER,
                is_active=True,
            )
            session.add(employer2)
            await session.commit()
            await session.refresh(employer2)

        result = await session.execute(select(Company).where(Company.name == "Global Tech Corp"))
        company1 = result.scalar_one_or_none()
        if not company1:
            logger.info("Creating Global Tech Corp.")
            company1 = Company(
                name="Global Tech Corp",
                description="We build deployment and monitoring tools for cloud infrastructure.",
                location="San Francisco, CA",
                industry="Technology",
                owner_id=employer1.id
            )
            session.add(company1)
            await session.commit()
            await session.refresh(company1)

        result = await session.execute(select(Company).where(Company.name == "InnovateHub Startups"))
        company2 = result.scalar_one_or_none()
        if not company2:
            logger.info("Creating InnovateHub Startups.")
            company2 = Company(
                name="InnovateHub Startups",
                description="We build scheduling and collaboration software for distributed teams.",
                location="Remote",
                industry="Software",
                owner_id=employer2.id
            )
            session.add(company2)
            await session.commit()
            await session.refresh(company2)

        result = await session.execute(select(Job).where(Job.company_id == company1.id))
        if not result.scalars().first():
            logger.info("Adding openings at Global Tech Corp.")
            jobs1 = [
                Job(
                    title="Junior Backend Developer",
                    description="Join our core API team to build scalable Python microservices.",
                    requirements="Python, FastAPI, PostgreSQL, Git",
                    location="San Francisco, CA",
                    is_remote=False,
                    job_type=JobType.FULL_TIME,
                    salary_min=80000,
                    salary_max=110000,
                    deadline=datetime.now(UTC) + timedelta(days=30),
                    status=JobStatus.ACTIVE,
                    company_id=company1.id,
                    posted_by=employer1.id,
                ),
                Job(
                    title="Data Science Intern",
                    description="Analyze deployment data and evaluate models that predict infrastructure demand.",
                    requirements="Python, Pandas, Scikit-learn, SQL",
                    location="Remote",
                    is_remote=True,
                    job_type=JobType.INTERNSHIP,
                    salary_min=40000,
                    salary_max=60000,
                    deadline=datetime.now(UTC) + timedelta(days=15),
                    status=JobStatus.ACTIVE,
                    company_id=company1.id,
                    posted_by=employer1.id,
                )
            ]
            session.add_all(jobs1)
            await session.commit()

        result = await session.execute(select(Job).where(Job.company_id == company2.id))
        if not result.scalars().first():
            logger.info("Adding openings at InnovateHub Startups.")
            jobs2 = [
                Job(
                    title="Frontend React Engineer",
                    description="Build accessible scheduling and reporting tools with React and TypeScript.",
                    requirements="React, TypeScript, Tailwind CSS",
                    location="New York, NY",
                    is_remote=True,
                    job_type=JobType.FULL_TIME,
                    salary_min=90000,
                    salary_max=130000,
                    deadline=datetime.now(UTC) + timedelta(days=45),
                    status=JobStatus.ACTIVE,
                    company_id=company2.id,
                    posted_by=employer2.id,
                ),
                Job(
                    title="Part-time UI/UX Designer",
                    description="Prototype scheduling workflows in Figma and test them with team leads.",
                    requirements="Figma, Wireframing, Prototyping",
                    location="Remote",
                    is_remote=True,
                    job_type=JobType.PART_TIME,
                    salary_min=50000,
                    salary_max=70000,
                    deadline=datetime.now(UTC) + timedelta(days=60),
                    status=JobStatus.ACTIVE,
                    company_id=company2.id,
                    posted_by=employer2.id,
                )
            ]
            session.add_all(jobs2)
            await session.commit()

        logger.info("Local sample data is ready. See the README for sign-in details.")


if __name__ == "__main__":
    asyncio.run(seed_database())
