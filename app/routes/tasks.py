from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Task, User
from app.deps import get_current_user, get_current_admin
from app.schemas import TaskCreate, TaskUpdate, TaskOut
from app.core.logging_config import logger

router = APIRouter(tags=["Tasks"])


@router.post(
    "/",
    response_model=TaskOut,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new task",
)
def create_task(
    task: TaskCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        new_task = Task(
            title=task.title,
            description=task.description,
            completed=task.completed,
            user_id=current_user["user_id"],
        )
        db.add(new_task)
        db.commit()
        db.refresh(new_task)

        logger.info(
            f"Task created: ID {new_task.id} by user {current_user['username']}"
        )
        return new_task

    except Exception as e:
        logger.error(f"Error creating task for user {current_user['username']}: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create task",
        )


@router.get("/", response_model=List[TaskOut], summary="Get all tasks for current user")
def get_tasks(
    skip: int = Query(0, ge=0, description="Number of tasks to skip"),
    limit: int = Query(100, ge=1, le=100, description="Number of tasks to return"),
    completed: bool = Query(None, description="Filter by completion status"),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        query = db.query(Task).filter(Task.user_id == current_user["user_id"])

        if completed is not None:
            query = query.filter(Task.completed == completed)

        tasks = query.offset(skip).limit(limit).all()

        logger.debug(
            f"Retrieved {len(tasks)} tasks for user {current_user['username']}"
        )
        return tasks

    except Exception as e:
        logger.error(f"Error retrieving tasks for user {current_user['username']}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve tasks",
        )


@router.get("/all", response_model=List[TaskOut], summary="Get all tasks (Admin only)")
def get_all_tasks(
    skip: int = Query(0, ge=0, description="Number of tasks to skip"),
    limit: int = Query(100, ge=1, le=100, description="Number of tasks to return"),
    current_user: dict = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    try:
        tasks = db.query(Task).offset(skip).limit(limit).all()

        logger.info(
            f"Admin {current_user['username']} retrieved {len(tasks)} tasks from all users"
        )
        return tasks

    except Exception as e:
        logger.error(f"Error retrieving all tasks: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve tasks",
        )


@router.get("/{task_id}", response_model=TaskOut, summary="Get a specific task")
def get_task(
    task_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        task = db.query(Task).filter(Task.id == task_id).first()

        if not task:
            logger.warning(
                f"Task {task_id} not found (requested by {current_user['username']})"
            )
            raise HTTPException(status_code=404, detail="Task not found")

        if current_user["role"] != "admin" and task.user_id != current_user["user_id"]:
            logger.warning(
                f"User {current_user['username']} attempted to access "
                f"task {task_id} belonging to another user"
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access this task",
            )

        logger.debug(f"Task {task_id} retrieved by {current_user['username']}")
        return task

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving task {task_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve task",
        )


@router.put("/{task_id}", response_model=TaskOut, summary="Update a task")
def update_task(
    task_id: int,
    task_update: TaskUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        task = db.query(Task).filter(Task.id == task_id).first()

        if not task:
            logger.warning(
                f"Task {task_id} not found for update (requested by {current_user['username']})"
            )
            raise HTTPException(status_code=404, detail="Task not found")

        if current_user["role"] != "admin" and task.user_id != current_user["user_id"]:
            logger.warning(
                f"User {current_user['username']} attempted to update "
                f"task {task_id} belonging to another user"
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to update this task",
            )

        if task_update.title is not None:
            task.title = task_update.title
        if task_update.description is not None:
            task.description = task_update.description
        if task_update.completed is not None:
            task.completed = task_update.completed

        db.commit()
        db.refresh(task)

        logger.info(f"Task {task_id} updated by {current_user['username']}")
        return task

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating task {task_id}: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update task",
        )


@router.patch(
    "/{task_id}/complete", response_model=TaskOut, summary="Mark task as completed"
)
def complete_task(
    task_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        task = db.query(Task).filter(Task.id == task_id).first()

        if not task:
            logger.warning(
                f"Task {task_id} not found for completion (requested by {current_user['username']})"
            )
            raise HTTPException(status_code=404, detail="Task not found")

        if current_user["role"] != "admin" and task.user_id != current_user["user_id"]:
            logger.warning(
                f"User {current_user['username']} attempted to complete "
                f"task {task_id} belonging to another user"
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to update this task",
            )

        task.completed = True
        db.commit()
        db.refresh(task)

        logger.info(f"Task {task_id} marked as completed by {current_user['username']}")
        return task

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error completing task {task_id}: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to complete task",
        )


@router.delete(
    "/{task_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a task"
)
def delete_task(
    task_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        task = db.query(Task).filter(Task.id == task_id).first()

        if not task:
            logger.warning(
                f"Task {task_id} not found for deletion (requested by {current_user['username']})"
            )
            raise HTTPException(status_code=404, detail="Task not found")

        if current_user["role"] != "admin" and task.user_id != current_user["user_id"]:
            logger.warning(
                f"User {current_user['username']} attempted to delete "
                f"task {task_id} belonging to another user"
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to delete this task",
            )

        db.delete(task)
        db.commit()

        logger.info(f"Task {task_id} deleted by {current_user['username']}")
        return None

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting task {task_id}: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete task",
        )
