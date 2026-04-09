import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from app.db.base import Base
from app.models.user import User, Role
from app.models.user_role import UserRole
from app.models.trading_account import TradingAccount


@pytest.fixture
async def async_db():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async_session_factory = async_sessionmaker(
        bind=engine,
        expire_on_commit=False,
        class_=AsyncSession,
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session_factory() as session:
        yield session

    await engine.dispose()


@pytest.mark.asyncio
async def test_create_user(async_db: AsyncSession):
    user = User(
        email="test@example.com",
        hashed_password="hashed_password",
        is_active=True,
        is_superuser=False,
    )
    async_db.add(user)
    await async_db.commit()
    await async_db.refresh(user)

    assert user.id is not None
    assert user.email == "test@example.com"
    assert user.is_active is True


@pytest.mark.asyncio
async def test_create_role(async_db: AsyncSession):
    role = Role(name="admin", description="Administrator role")
    async_db.add(role)
    await async_db.commit()
    await async_db.refresh(role)

    assert role.id is not None
    assert role.name == "admin"


@pytest.mark.asyncio
async def test_user_role_relationship(async_db: AsyncSession):
    user = User(
        email="test@example.com",
        hashed_password="hashed_password",
    )
    role = Role(name="admin")

    async_db.add(user)
    async_db.add(role)
    await async_db.commit()

    user_role = UserRole(user_id=user.id, role_id=role.id)
    async_db.add(user_role)
    await async_db.commit()

    result = await async_db.execute(select(UserRole))
    user_roles = result.scalars().all()
    assert len(user_roles) == 1


@pytest.mark.asyncio
async def test_trading_account(async_db: AsyncSession):
    user = User(
        email="trader@example.com",
        hashed_password="hashed_password",
    )
    async_db.add(user)
    await async_db.commit()
    await async_db.refresh(user)

    account = TradingAccount(
        user_id=user.id,
        broker_name="Interactive Brokers",
        account_type="paper",
        base_currency="USD",
    )
    async_db.add(account)
    await async_db.commit()
    await async_db.refresh(account)

    assert account.id is not None
    assert account.user_id == user.id
    assert account.account_type == "paper"
