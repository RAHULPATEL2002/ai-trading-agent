from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User, Role
from app.models.user_role import UserRole
from app.models.trading_account import TradingAccount


class UserRepository:
    @staticmethod
    async def get_by_id(db: AsyncSession, user_id: UUID) -> Optional[User]:
        result = await db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def get_by_email(db: AsyncSession, email: str) -> Optional[User]:
        result = await db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    @staticmethod
    async def create(
        db: AsyncSession,
        email: str,
        hashed_password: str,
        is_active: bool = True,
        is_superuser: bool = False,
    ) -> User:
        user = User(
            email=email,
            hashed_password=hashed_password,
            is_active=is_active,
            is_superuser=is_superuser,
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
        return user

    @staticmethod
    async def get_all_active(db: AsyncSession, skip: int = 0, limit: int = 10):
        result = await db.execute(
            select(User)
            .where(User.is_active == True)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()


class RoleRepository:
    @staticmethod
    async def get_by_name(db: AsyncSession, name: str) -> Optional[Role]:
        result = await db.execute(select(Role).where(Role.name == name))
        return result.scalar_one_or_none()

    @staticmethod
    async def create(db: AsyncSession, name: str, description: str = None) -> Role:
        role = Role(name=name, description=description)
        db.add(role)
        await db.commit()
        await db.refresh(role)
        return role

    @staticmethod
    async def get_all(db: AsyncSession):
        result = await db.execute(select(Role))
        return result.scalars().all()


class UserRoleRepository:
    @staticmethod
    async def assign_role(
        db: AsyncSession, user_id: UUID, role_id: UUID
    ) -> UserRole:
        user_role = UserRole(user_id=user_id, role_id=role_id)
        db.add(user_role)
        await db.commit()
        await db.refresh(user_role)
        return user_role

    @staticmethod
    async def get_user_roles(db: AsyncSession, user_id: UUID):
        result = await db.execute(
            select(UserRole).where(UserRole.user_id == user_id)
        )
        return result.scalars().all()

    @staticmethod
    async def remove_role(
        db: AsyncSession, user_id: UUID, role_id: UUID
    ) -> bool:
        result = await db.execute(
            select(UserRole).where(
                (UserRole.user_id == user_id) & (UserRole.role_id == role_id)
            )
        )
        user_role = result.scalar_one_or_none()
        if user_role:
            await db.delete(user_role)
            await db.commit()
            return True
        return False


class TradingAccountRepository:
    @staticmethod
    async def get_by_id(
        db: AsyncSession, account_id: UUID
    ) -> Optional[TradingAccount]:
        result = await db.execute(
            select(TradingAccount).where(TradingAccount.id == account_id)
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def get_user_accounts(
        db: AsyncSession, user_id: UUID
    ):
        result = await db.execute(
            select(TradingAccount).where(TradingAccount.user_id == user_id)
        )
        return result.scalars().all()

    @staticmethod
    async def create(
        db: AsyncSession,
        user_id: UUID,
        broker_name: str,
        account_type: str,
        base_currency: str = "USD",
    ) -> TradingAccount:
        account = TradingAccount(
            user_id=user_id,
            broker_name=broker_name,
            account_type=account_type,
            base_currency=base_currency,
        )
        db.add(account)
        await db.commit()
        await db.refresh(account)
        return account

    @staticmethod
    async def deactivate(db: AsyncSession, account_id: UUID) -> Optional[TradingAccount]:
        account = await TradingAccountRepository.get_by_id(db, account_id)
        if account:
            account.is_active = False
            await db.commit()
            await db.refresh(account)
        return account
