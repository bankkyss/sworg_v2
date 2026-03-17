from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.models import Project, User
from app.database.session import get_db
from app.api.v1.auth import get_current_user
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectResponse
from app.schemas.user import UserResponse
from app.schemas.project_dashboard import ProjectDashboardResponse
from sqlalchemy.exc import IntegrityError

router = APIRouter(prefix="/projects", tags=["projects"])

@router.get("/", response_model=List[ProjectResponse])
async def list_projects(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    List all projects that the current user has access to.
    """
    projects = db.query(Project).filter(Project.members.any(User.id == current_user.id)).all()
    return projects

@router.post("/", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(
    project_data: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Create a new project.
    """
    try:
        project = Project(
            name=project_data.name,
            description=project_data.description,
            created_by=current_user.id
        )
        
        db.add(project)
        db.commit()
        db.refresh(project)
        
        # Add the creator as a member
        project.members.append(current_user)
        db.commit()
        
        return project
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Project with this name already exists"
        )

@router.get("/{id}", response_model=ProjectResponse)
async def get_project(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get project by ID.
    """
    project = db.query(Project).filter(Project.id == id).first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    # Check if user is a member of the project
    if not any(member.id == current_user.id for member in project.members):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this project"
        )
    
    return project

@router.put("/{id}", response_model=ProjectResponse)
async def update_project(
    id: int,
    project_data: ProjectUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Update project.
    """
    project = db.query(Project).filter(Project.id == id).first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    # Check if user is a member of the project
    if not any(member.id == current_user.id for member in project.members):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this project"
        )
    
    # Check if user is the creator or has admin rights
    if project.created_by != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to update this project"
        )
    
    # Update project fields
    if project_data.name is not None:
        project.name = project_data.name
    if project_data.description is not None:
        project.description = project_data.description
    
    db.commit()
    db.refresh(project)
    
    return project

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Delete project.
    """
    project = db.query(Project).filter(Project.id == id).first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    # Check if user is a member of the project
    if not any(member.id == current_user.id for member in project.members):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this project"
        )
    
    # Check if user is the creator or has admin rights
    if project.created_by != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to delete this project"
        )
    
    db.delete(project)
    db.commit()

@router.post("/{id}/invite", response_model=UserResponse)
async def invite_user_to_project(
    id: int,
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Invite user to project.
    """
    project = db.query(Project).filter(Project.id == id).first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    # Check if user is a member of the project
    if not any(member.id == current_user.id for member in project.members):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this project"
        )
    
    # Check if user is the creator or has admin rights
    if project.created_by != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to invite users to this project"
        )
    
    # Check if user exists
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Add user to project if not already a member
    if not any(member.id == user_id for member in project.members):
        project.members.append(user)
        db.commit()
    
    return user

@router.get("/{id}/dashboard", response_model=ProjectDashboardResponse)
async def get_project_dashboard(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get project progress dashboard.
    """
    project = db.query(Project).filter(Project.id == id).first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    # Check if user is a member of the project
    if not any(member.id == current_user.id for member in project.members):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this project"
        )
    
    # This is a placeholder for dashboard data
    # In a real implementation, this would include:
    # - Project progress metrics
    # - Task completion rates
    # - Team member activity
    # - Timeline information
    
    dashboard_data = {
        "project_id": project.id,
        "project_name": project.name,
        "total_tasks": len(project.tasks) if hasattr(project, 'tasks') else 0,
        "completed_tasks": len([task for task in project.tasks if task.status == "completed"]) if hasattr(project, 'tasks') else 0,
        "team_members": len(project.members),
        "progress_percentage": 0  # This would be calculated based on actual data
    }
    
    return dashboard_data