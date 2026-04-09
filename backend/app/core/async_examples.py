"""
Practical examples of using async SQLAlchemy in route handlers.

These examples show common patterns for:
- CRUD operations
- Querying
- Transactions
- Error handling
- Relationship management
"""

# ============================================================================
# EXAMPLE 1: BASIC CRUD OPERATIONS
# ============================================================================

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db_dependencies import get_db
from app.db.models_example import User

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/{user_id}")
async def get_user(user_id: int, db: AsyncSession = Depends(get_db)):
    """
    Get a user by ID.
    
    Example async database query pattern.
    """
    # Build query
    query = select(User).where(User.id == user_id)
    
    # Execute async query
    result = await db.execute(query)
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user


@router.post("/")
async def create_user(
    username: str,
    email: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new user.
    
    Example of:
    - Creating ORM instance
    - Adding to session
    - Committing transaction
    - Refreshing object
    """
    # Create new user instance
    user = User(
        username=username,
        email=email,
        hashed_password="hashed_password_here"
    )
    
    # Add to session
    db.add(user)
    
    try:
        # Commit transaction
        await db.commit()
    except Exception as e:
        # Rollback on error
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Could not create user"
        )
    
    # Refresh to get database-generated values
    await db.refresh(user)
    
    return user


@router.put("/{user_id}")
async def update_user(
    user_id: int,
    username: str = None,
    email: str = None,
    db: AsyncSession = Depends(get_db)
):
    """
    Update a user.
    
    Example of:
    - Querying existing record
    - Modifying attributes
    - Committing changes
    """
    # Get existing user
    query = select(User).where(User.id == user_id)
    result = await db.execute(query)
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Update fields
    if username:
        user.username = username
    if email:
        user.email = email
    
    # Commit changes
    await db.commit()
    await db.refresh(user)
    
    return user


@router.delete("/{user_id}")
async def delete_user(user_id: int, db: AsyncSession = Depends(get_db)):
    """
    Delete a user.
    
    Example of:
    - Query and delete pattern
    - Commit deletion
    """
    query = select(User).where(User.id == user_id)
    result = await db.execute(query)
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Delete and commit
    await db.delete(user)
    await db.commit()
    
    return {"deleted": True}


# ============================================================================
# EXAMPLE 2: LIST WITH PAGINATION
# ============================================================================

from typing import List


@router.get("/")
async def list_users(
    skip: int = 0,
    limit: int = 10,
    db: AsyncSession = Depends(get_db)
):
    """
    List users with pagination.
    
    Example of:
    - Offset/limit pagination
    - Returning multiple results
    - Type hints with List
    """
    query = select(User).offset(skip).limit(limit)
    result = await db.execute(query)
    users = result.scalars().all()
    
    return users


# ============================================================================
# EXAMPLE 3: FILTERING AND SEARCHING
# ============================================================================


@router.get("/search/by-username/{username}")
async def search_by_username(username: str, db: AsyncSession = Depends(get_db)):
    """
    Search users by username (fuzzy match).
    
    Example of:
    - LIKE queries
    - Case-insensitive search
    - Filtering
    """
    from sqlalchemy import func, or_
    
    query = select(User).where(
        func.lower(User.username).like(f"%{username.lower()}%")
    )
    
    result = await db.execute(query)
    users = result.scalars().all()
    
    return users


# ============================================================================
# EXAMPLE 4: AGGREGATION QUERIES
# ============================================================================


@router.get("/stats")
async def get_user_stats(db: AsyncSession = Depends(get_db)):
    """
    Get statistics about users.
    
    Example of:
    - COUNT queries
    - Aggregation functions
    - Complex selects
    """
    from sqlalchemy import func
    
    # Count total users
    count_query = select(func.count()).select_from(User)
    result = await db.execute(count_query)
    total_users = result.scalar()
    
    # Count active users
    active_query = select(func.count()).select_from(User).where(User.is_active)
    result = await db.execute(active_query)
    active_users = result.scalar()
    
    return {
        "total_users": total_users,
        "active_users": active_users,
        "inactive_users": total_users - active_users
    }


# ============================================================================
# EXAMPLE 5: BATCH OPERATIONS
# ============================================================================


@router.post("/batch-create")
async def batch_create_users(
    users_data: List[dict],
    db: AsyncSession = Depends(get_db)
):
    """
    Create multiple users in one transaction.
    
    Example of:
    - Bulk insert
    - Atomic transactions
    - Error handling across batch
    """
    new_users = []
    
    try:
        # Create all users
        for user_data in users_data:
            user = User(**user_data)
            db.add(user)
            new_users.append(user)
        
        # Commit all at once
        await db.commit()
        
        # Refresh all objects
        for user in new_users:
            await db.refresh(user)
        
        return new_users
        
    except Exception as e:
        # Rollback entire batch if any fails
        await db.rollback()
        raise HTTPException(
            status_code=400,
            detail=f"Batch operation failed: {str(e)}"
        )


# ============================================================================
# EXAMPLE 6: MANUAL TRANSACTION CONTROL
# ============================================================================


@router.post("/transfer-subscription")
async def transfer_subscription(
    from_user_id: int,
    to_user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Example of explicit transaction control.
    
    Demonstrates:
    - Manual transaction handling
    - Multiple operations in one transaction
    - Atomicity guarantee
    """
    try:
        # Begin transaction (explicit)
        async with db.begin_nested():
            # Get both users
            from_user = await db.get(User, from_user_id)
            to_user = await db.get(User, to_user_id)
            
            if not from_user or not to_user:
                raise ValueError("User not found")
            
            # Perform operations
            from_user.is_active = False
            to_user.is_active = True
            
            # Both changes will be committed together
        
        # Commit transaction
        await db.commit()
        
        return {
            "message": "Transfer completed",
            "from_user": from_user_id,
            "to_user": to_user_id
        }
        
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


# ============================================================================
# EXAMPLE 7: USING ASYNC CONTEXT MANAGERS
# ============================================================================


@router.post("/bulk-update")
async def bulk_update_users(db: AsyncSession = Depends(get_db)):
    """
    Example of async context manager pattern.
    
    The db parameter is already a context manager,
    so session is automatically managed.
    """
    from sqlalchemy import update
    
    # Update query
    stmt = update(User).where(User.is_active == True).values(is_active=False)
    
    result = await db.execute(stmt)
    await db.commit()
    
    return {"updated": result.rowcount}


# ============================================================================
# EXAMPLE 8: HANDLING CONCURRENCY
# ============================================================================


@router.post("/{user_id}/increment-credits")
async def increment_credits(user_id: int, amount: int, db: AsyncSession = Depends(get_db)):
    """
    Example showing concurrency-safe operations.
    
    In a concurrent environment, multiple requests might try to update
    the same user. AsyncSession handles this safely.
    """
    from sqlalchemy import func
    
    # Atomic increment using database function
    query = (
        select(User)
        .where(User.id == user_id)
        .with_for_update()  # Row-level lock
    )
    
    result = await db.execute(query)
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Safely increment
    user.credits = getattr(user, 'credits', 0) + amount
    await db.commit()
    await db.refresh(user)
    
    return user


# ============================================================================
# EXAMPLE 9: ASYNC QUERY PATTERNS
# ============================================================================


@router.get("/active")
async def get_active_users(
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """
    Get all active users.
    
    Async query patterns demonstrated:
    - Filtering
    - Ordering
    - Limiting
    - Scalars extraction
    """
    from sqlalchemy import desc
    
    query = (
        select(User)
        .where(User.is_active == True)
        .order_by(desc(User.created_at))
        .limit(limit)
    )
    
    result = await db.execute(query)
    users = result.scalars().all()
    
    return users


# ============================================================================
# USEFUL PATTERNS
# ============================================================================

"""
Common AsyncSession patterns:

1. Get by ID:
   user = await db.get(User, user_id)

2. Query single result:
   result = await db.execute(select(User).where(...))
   user = result.scalar_one()  # or scalar_one_or_none()

3. Query multiple results:
   result = await db.execute(select(User).where(...))
   users = result.scalars().all()  # or .unique().all()

4. Count:
   result = await db.execute(select(func.count()).select_from(User))
   count = result.scalar()

5. Exists:
   result = await db.execute(select(User).where(...).exists())
   exists = result.scalar()

6. Add/Delete:
   db.add(instance)
   await db.delete(instance)
   await db.commit()

7. Refresh:
   await db.refresh(instance)

8. Raw SQL:
   result = await db.execute(text("SELECT * FROM users WHERE id = :id"), {"id": 1})

9. Transaction:
   async with db.begin():
       # operations
       # auto-commits or rolls back

10. Nested transaction:
    async with db.begin_nested():
        # operations
        # savepoint handling
"""
