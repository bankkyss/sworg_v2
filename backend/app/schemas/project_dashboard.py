from pydantic import BaseModel
from typing import Optional, List

class ProjectDashboardResponse(BaseModel):
    project_id: int
    project_name: str
    total_tasks: int
    completed_tasks: int
    team_members: int
    progress_percentage: float
    
    class Config:
        orm_mode = True