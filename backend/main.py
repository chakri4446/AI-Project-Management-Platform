from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

import secrets
from datetime import datetime, timedelta
from sqlalchemy import func

from database import SessionLocal
from models import (
    User,
    Project,
    Requirement,
    Task,
    Sprint,
    ProjectMember,
    Comment,
    Risk,
    Invitation,
    Document,
    Message,
    Meeting
)

from schemas import (
    UserCreate,
    UserResponse,
    ProjectCreate,
    ProjectUpdate,
    ProjectResponse,
    RequirementCreate,
    RequirementResponse,
    TaskCreate,
    TaskUpdate,
    TaskResponse,
    SprintCreate,
    SprintUpdate,
    SprintResponse,
    ProjectMemberCreate,
    ProjectMemberResponse,
    CommentCreate,
    CommentResponse,
    RiskCreate,
    RiskResponse,
    LoginRequest,
    LoginResponse,
    InvitationCreate,
    InvitationResponse,
    InvitationAccept,
    DocumentResponse,
    DocumentReview,
    MessageCreate,
    MessageResponse,
    MeetingCreate,
    MeetingUpdate,
    MeetingResponse,
    DashboardResponse
)

from security import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user
)

from ai_service import analyze_requirement


app = FastAPI()


# ============================================================
# CORS
# ============================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://ai-project-management-frontend-pjcg.onrender.com",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# DATABASE
# ============================================================

def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()

def require_manager(
    current_user: dict = Depends(get_current_user)
):
    if current_user.get("role") != "manager":
        raise HTTPException(
            status_code=403,
            detail="Manager access required"
        )

    return current_user

def require_admin(
    current_user: dict = Depends(get_current_user)
):
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )

    return current_user


def require_employee(
    current_user: dict = Depends(get_current_user)
):
    if current_user.get("role") not in ("employee", "member"):
        raise HTTPException(
            status_code=403,
            detail="Employee access required"
        )
    return current_user


# ============================================================
# ROOT
# ============================================================

@app.get("/")
def home():
    return {
        "message": "AI Project Management Platform API"
    }


# ============================================================
# USERS
# ============================================================

@app.get(
    "/users",
    response_model=list[UserResponse]
)
def get_users(
    db: Session = Depends(get_db)
):
    users = db.query(User).all()

    return users


@app.post(
    "/users",
    response_model=UserResponse
)
def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):

    existing_user = db.query(User).filter(
        User.email == user_data.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    hashed_password = hash_password(
        user_data.password
    )

    new_user = User(
        name=user_data.name,
        email=user_data.email,
        password_hash=hashed_password,
        role="member"
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user
@app.post(
    "/admin/managers",
    response_model=UserResponse
)
def create_manager(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_admin)
):

    existing_user = db.query(User).filter(
        User.email == user_data.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    hashed_password = hash_password(
        user_data.password
    )

    new_manager = User(
        name=user_data.name,
        email=user_data.email,
        password_hash=hashed_password,
        role="manager"
    )

    db.add(new_manager)
    db.commit()
    db.refresh(new_manager)

    return new_manager

@app.post(
    "/manager/invitations",
    response_model=InvitationResponse
)
def create_employee_invitation(
    invitation_data: InvitationCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_manager)
):
    # Check that the project exists
    project = db.query(Project).filter(
        Project.id == invitation_data.project_id
    ).first()

    if project is None:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    # Check whether the employee already exists
    existing_user = db.query(User).filter(
        User.email == invitation_data.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="A user with this email already exists"
        )

    # Generate a unique invitation token
    invitation_token = secrets.token_urlsafe(32)

    # Invitation expires after 24 hours
    expires_at = datetime.utcnow() + timedelta(hours=24)

    new_invitation = Invitation(
        manager_id=current_user["user_id"],
        email=invitation_data.email,
        project_id=invitation_data.project_id,
        token=invitation_token,
        status="PENDING",
        expires_at=expires_at
    )

    db.add(new_invitation)
    db.commit()
    db.refresh(new_invitation)

    return new_invitation

@app.post(
    "/invitations/accept",
    response_model=UserResponse
)
def accept_employee_invitation(
    invitation_data: InvitationAccept,
    db: Session = Depends(get_db)
):
    # Find the invitation
    invitation = db.query(Invitation).filter(
        Invitation.token == invitation_data.token
    ).first()

    if invitation is None:
        raise HTTPException(
            status_code=404,
            detail="Invalid invitation"
        )

    # Check invitation status
    if invitation.status != "PENDING":
        raise HTTPException(
            status_code=400,
            detail="Invitation has already been used"
        )

    # Check expiration
    if (
        invitation.expires_at is not None
        and invitation.expires_at < datetime.utcnow()
    ):
        invitation.status = "EXPIRED"
        db.commit()

        raise HTTPException(
            status_code=400,
            detail="Invitation has expired"
        )

    # Check whether email already exists
    existing_user = db.query(User).filter(
        User.email == invitation.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="A user with this email already exists"
        )

    # Hash employee password
    hashed_password = hash_password(
        invitation_data.password
    )

    # Create employee account
    new_employee = User(
        name=invitation_data.name,
        email=invitation.email,
        password_hash=hashed_password,
        role="employee"
    )

    db.add(new_employee)
    db.commit()
    db.refresh(new_employee)

    # Add employee to the project
    new_project_member = ProjectMember(
        project_id=invitation.project_id,
        user_id=new_employee.id,
        role="employee"
    )

    db.add(new_project_member)

    # Mark invitation as accepted
    invitation.status = "ACCEPTED"

    db.commit()

    return new_employee
# ============================================================
# LOGIN
# ============================================================

@app.post(
    "/login",
    response_model=LoginResponse
)
def login(
    login_data: LoginRequest,
    db: Session = Depends(get_db)
):

    user = db.query(User).filter(
        User.email == login_data.email
    ).first()

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not verify_password(
        login_data.password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    # --------------------------------------------------------
    # ROLE CHECK
    # --------------------------------------------------------

    if user.role != login_data.role:
        raise HTTPException(
            status_code=403,
            detail=(
                f"This account is registered as a "
                f"{user.role}, not a {login_data.role}."
            )
        )

    # --------------------------------------------------------
    # CREATE JWT
    # --------------------------------------------------------

    access_token = create_access_token({
        "user_id": user.id,
        "email": user.email,
        "role": user.role
    })

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


# ============================================================
# PROJECTS
# ============================================================

# ============================================================
# PROJECTS
# ============================================================

@app.post(
    "/projects",
    response_model=ProjectResponse
)
def create_project(
    project_data: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_manager)
):

    # Always use the authenticated manager as the project owner.
    # Do not trust created_by sent by the frontend.
    new_project = Project(
        name=project_data.name,
        description=project_data.description,
        status=project_data.status,
        start_date=project_data.start_date,
        end_date=project_data.end_date,
        created_by=current_user["user_id"]
    )

    db.add(new_project)
    db.commit()
    db.refresh(new_project)

    return new_project


@app.get(
    "/projects",
    response_model=list[ProjectResponse]
)
def get_projects(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):

    role = current_user.get("role")
    user_id = current_user.get("user_id")

    # Admin can see all projects
    if role == "admin":
        return db.query(Project).all()

    # Manager can see only projects created by that manager
    if role == "manager":
        return db.query(Project).filter(
            Project.created_by == user_id
        ).all()

    # Employee can see only projects where they are a member
    if role in ("employee", "member"):
        return (
            db.query(Project)
            .join(
                ProjectMember,
                ProjectMember.project_id == Project.id
            )
            .filter(ProjectMember.user_id == user_id)
            .all()
        )

    raise HTTPException(
        status_code=403,
        detail="You do not have access to projects"
    )


@app.get(
    "/projects/{project_id}",
    response_model=ProjectResponse
)
def get_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):

    return _can_access_project(
        db,
        project_id,
        current_user
    )


@app.put(
    "/projects/{project_id}",
    response_model=ProjectResponse
)
def update_project(
    project_id: int,
    project_data: ProjectUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_manager)
):

    project = _can_access_project(
        db,
        project_id,
        current_user
    )

    if project_data.name is not None:
        project.name = project_data.name

    if project_data.description is not None:
        project.description = project_data.description

    if project_data.status is not None:
        project.status = project_data.status

    if project_data.start_date is not None:
        project.start_date = project_data.start_date

    if project_data.end_date is not None:
        project.end_date = project_data.end_date

    db.commit()
    db.refresh(project)

    return project


@app.delete(
    "/projects/{project_id}"
)
def delete_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_manager)
):

    project = _can_access_project(
        db,
        project_id,
        current_user
    )

    # Get all tasks belonging to this project
    tasks = db.query(Task).filter(
        Task.project_id == project_id
    ).all()

    # Delete comments belonging to those tasks
    for task in tasks:
        db.query(Comment).filter(
            Comment.task_id == task.id
        ).delete()

    # Delete tasks
    db.query(Task).filter(
        Task.project_id == project_id
    ).delete()

    # Delete requirements
    db.query(Requirement).filter(
        Requirement.project_id == project_id
    ).delete()

    # Delete sprints
    db.query(Sprint).filter(
        Sprint.project_id == project_id
    ).delete()

    # Delete project members
    db.query(ProjectMember).filter(
        ProjectMember.project_id == project_id
    ).delete()

    # Delete risks
    db.query(Risk).filter(
        Risk.project_id == project_id
    ).delete()

    # Finally delete the project
    db.delete(project)

    db.commit()

    return {
        "message": "Project and related data deleted successfully"
    }


# ============================================================
# REQUIREMENTS
# ============================================================

# ============================================================
# REQUIREMENTS
# ============================================================

@app.post(
    "/projects/{project_id}/requirements",
    response_model=RequirementResponse
)
def create_requirement(
    project_id: int,
    requirement_data: RequirementCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_manager)
):

    project = db.query(Project).filter(
        Project.id == project_id
    ).first()

    if project is None:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    analysis = analyze_requirement(
        requirement_data.requirement_text
    )

    new_requirement = Requirement(
        project_id=project_id,
        requirement_text=requirement_data.requirement_text,
        analysis_result=analysis
    )

    db.add(new_requirement)
    db.commit()
    db.refresh(new_requirement)

    return new_requirement

@app.put(
    "/projects/{project_id}/requirements/{requirement_id}/analysis",
    response_model=RequirementResponse
)
def update_requirement_analysis(
    project_id: int,
    requirement_id: int,
    requirement_data: RequirementCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_manager)
):
    requirement = db.query(Requirement).filter(
        Requirement.id == requirement_id,
        Requirement.project_id == project_id
    ).first()

    if requirement is None:
        raise HTTPException(
            status_code=404,
            detail="Requirement not found"
        )

    requirement.analysis_result = (
        requirement_data.requirement_text
    )

    db.commit()
    db.refresh(requirement)

    return requirement

@app.delete(
    "/projects/{project_id}/requirements/{requirement_id}"
)
def delete_requirement(
    project_id: int,
    requirement_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_manager)
):

    requirement = db.query(Requirement).filter(
        Requirement.id == requirement_id,
        Requirement.project_id == project_id
    ).first()

    if requirement is None:
        raise HTTPException(
            status_code=404,
            detail="Requirement not found"
        )

    db.delete(requirement)
    db.commit()

    return {
        "message": "Requirement deleted successfully"
    }

@app.get(
    "/projects/{project_id}/requirements",
    response_model=list[RequirementResponse]
)
def get_requirements(
    project_id: int,
    db: Session = Depends(get_db)
):

    requirements = db.query(Requirement).filter(
        Requirement.project_id == project_id
    ).all()

    return requirements


# ============================================================
# TASKS
# ============================================================

@app.post(
    "/projects/{project_id}/tasks",
    response_model=TaskResponse
)
def create_task(
    project_id: int,
    task_data: TaskCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_manager)
):

    project = db.query(Project).filter(
        Project.id == project_id
    ).first()

    if project is None:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    requirement = db.query(Requirement).filter(
        Requirement.id == task_data.requirement_id,
        Requirement.project_id == project_id
    ).first()

    if requirement is None:
        raise HTTPException(
            status_code=404,
            detail="Requirement not found"
        )

    new_task = Task(
        project_id=project_id,
        requirement_id=task_data.requirement_id,
        sprint_id=task_data.sprint_id,
        assigned_to=task_data.assigned_to,
        title=task_data.title,
        description=task_data.description,
        priority=task_data.priority,
        status=task_data.status,
        due_date=task_data.due_date
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return new_task


@app.get(
    "/projects/{project_id}/tasks",
    response_model=list[TaskResponse]
)
def get_tasks(
    project_id: int,
    db: Session = Depends(get_db)
):

    tasks = db.query(Task).filter(
        Task.project_id == project_id
    ).all()

    return tasks
@app.get(
    "/my-tasks",
    response_model=list[TaskResponse]
)
def get_my_tasks(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    user_id = current_user.get("user_id")

    if current_user.get("role") not in ("employee", "member"):
        raise HTTPException(
            status_code=403,
            detail="Employee access required"
        )

    tasks = db.query(Task).filter(
        Task.assigned_to == user_id
    ).all()

    return tasks


@app.put("/projects/{project_id}/tasks/{task_id}",
    response_model=TaskResponse
)
def update_task(
    project_id: int,
    task_id: int,
    task_data: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_manager)
):

    task = db.query(Task).filter(
        Task.id == task_id,
        Task.project_id == project_id
    ).first()

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    if task_data.sprint_id is not None:
        task.sprint_id = task_data.sprint_id

    if task_data.assigned_to is not None:
        task.assigned_to = task_data.assigned_to

    if task_data.title is not None:
        task.title = task_data.title

    if task_data.description is not None:
        task.description = task_data.description

    if task_data.priority is not None:
        task.priority = task_data.priority

    if task_data.status is not None:
        task.status = task_data.status

    if task_data.due_date is not None:
        task.due_date = task_data.due_date

    db.commit()
    db.refresh(task)

    return task

@app.put(
    "/my-tasks/{task_id}",
    response_model=TaskResponse
)
def update_my_task(
    task_id: int,
    task_data: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    # Only employees can use this endpoint
    if current_user.get("role") not in ("employee", "member"):
        raise HTTPException(
            status_code=403,
            detail="Employee access required"
        )

    user_id = current_user.get("user_id")

    # Find only a task assigned to this employee
    task = db.query(Task).filter(
        Task.id == task_id,
        Task.assigned_to == user_id
    ).first()

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found or not assigned to you"
        )

    # Update only the fields provided by the employee
    update_data = task_data.model_dump(
        exclude_unset=True
    )

    for key, value in update_data.items():
        setattr(task, key, value)

    db.commit()
    db.refresh(task)

    return task


@app.delete(
    "/projects/{project_id}/tasks/{task_id}"
)
def delete_task(
    project_id: int,
    task_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_manager)
):

    task = db.query(Task).filter(
        Task.id == task_id,
        Task.project_id == project_id
    ).first()

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    db.delete(task)
    db.commit()

    return {
        "message": "Task deleted successfully"
    }


# ============================================================
# SPRINTS
# ============================================================

@app.post(
    "/projects/{project_id}/sprints",
    response_model=SprintResponse
)
def create_sprint(
    project_id: int,
    sprint_data: SprintCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_manager)
):


    project = db.query(Project).filter(
        Project.id == project_id
    ).first()

    if project is None:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    new_sprint = Sprint(
        project_id=project_id,
        name=sprint_data.name,
        goal=sprint_data.goal,
        start_date=sprint_data.start_date,
        end_date=sprint_data.end_date,
        status=sprint_data.status
    )

    db.add(new_sprint)
    db.commit()
    db.refresh(new_sprint)

    return new_sprint


@app.get(
    "/projects/{project_id}/sprints",
    response_model=list[SprintResponse]
)
def get_sprints(
    project_id: int,
    db: Session = Depends(get_db)
):

    sprints = db.query(Sprint).filter(
        Sprint.project_id == project_id
    ).all()

    return sprints


@app.put(
    "/projects/{project_id}/sprints/{sprint_id}",
    response_model=SprintResponse
)
def update_sprint(
    project_id: int,
    sprint_id: int,
    sprint_data: SprintUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_manager)
):

    sprint = db.query(Sprint).filter(
        Sprint.id == sprint_id,
        Sprint.project_id == project_id
    ).first()

    if sprint is None:
        raise HTTPException(
            status_code=404,
            detail="Sprint not found"
        )

    if sprint_data.name is not None:
        sprint.name = sprint_data.name

    if sprint_data.goal is not None:
        sprint.goal = sprint_data.goal

    if sprint_data.start_date is not None:
        sprint.start_date = sprint_data.start_date

    if sprint_data.end_date is not None:
        sprint.end_date = sprint_data.end_date

    if sprint_data.status is not None:
        sprint.status = sprint_data.status

    db.commit()
    db.refresh(sprint)

    return sprint


@app.delete(
    "/projects/{project_id}/sprints/{sprint_id}"
)
def delete_sprint(
    project_id: int,
    sprint_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_manager)
):

    sprint = db.query(Sprint).filter(
        Sprint.id == sprint_id,
        Sprint.project_id == project_id
    ).first()

    if sprint is None:
        raise HTTPException(
            status_code=404,
            detail="Sprint not found"
        )

    db.delete(sprint)
    db.commit()

    return {
        "message": "Sprint deleted successfully"
    }


# ============================================================
# PROJECT MEMBERS
# ============================================================

@app.post(
    "/projects/{project_id}/members",
    response_model=ProjectMemberResponse
)
def add_project_member(
    project_id: int,
    member_data: ProjectMemberCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_manager)
):

    project = db.query(Project).filter(
        Project.id == project_id
    ).first()

    if project is None:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    user = db.query(User).filter(
        User.id == member_data.user_id
    ).first()

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    existing_member = db.query(ProjectMember).filter(
        ProjectMember.project_id == project_id,
        ProjectMember.user_id == member_data.user_id
    ).first()

    if existing_member:
        raise HTTPException(
            status_code=400,
            detail="User is already a project member"
        )

    new_member = ProjectMember(
        project_id=project_id,
        user_id=member_data.user_id,
        role=member_data.role
    )

    db.add(new_member)
    db.commit()
    db.refresh(new_member)

    return new_member


@app.get(
    "/projects/{project_id}/members",
    response_model=list[ProjectMemberResponse]
)
def get_project_members(
    project_id: int,
    db: Session = Depends(get_db)
):

    members = db.query(ProjectMember).filter(
        ProjectMember.project_id == project_id
    ).all()

    return members


@app.delete(
    "/projects/{project_id}/members/{user_id}"
)
def remove_project_member(
    project_id: int,
    user_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_manager)
):

    member = db.query(ProjectMember).filter(
        ProjectMember.project_id == project_id,
        ProjectMember.user_id == user_id
    ).first()

    if member is None:
        raise HTTPException(
            status_code=404,
            detail="Project member not found"
        )

    db.delete(member)
    db.commit()

    return {
        "message": "Member removed successfully"
    }


# ============================================================
# COMMENTS
# ============================================================

@app.post(
    "/projects/{project_id}/tasks/{task_id}/comments",
    response_model=CommentResponse
)
def create_comment(
    project_id: int,
    task_id: int,
    comment_data: CommentCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    # Find the task and make sure it belongs to this project
    task = db.query(Task).filter(
        Task.id == task_id,
        Task.project_id == project_id
    ).first()

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    # Get the logged-in user's ID from the JWT
    user_id = current_user.get("user_id")

    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid user information"
        )

    # Employees can comment only on tasks assigned to them
    if current_user.get("role") in ("employee", "member"):
        if task.assigned_to != user_id:
            raise HTTPException(
                status_code=403,
                detail="You can comment only on your assigned tasks"
            )

    # Make sure the logged-in user actually exists
    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    # Ignore comment_data.user_id.
    # The user identity comes from the authenticated JWT.
    new_comment = Comment(
        task_id=task_id,
        user_id=user_id,
        content=comment_data.content
    )

    db.add(new_comment)
    db.commit()
    db.refresh(new_comment)

    return new_comment


@app.get(
    "/projects/{project_id}/tasks/{task_id}/comments",
    response_model=list[CommentResponse]
)
def get_comments(
    project_id: int,
    task_id: int,
    db: Session = Depends(get_db)
):
    task = db.query(Task).filter(
        Task.id == task_id,
        Task.project_id == project_id
    ).first()

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    comments = db.query(Comment).filter(
        Comment.task_id == task_id
    ).order_by(Comment.created_at.asc(), Comment.id.asc()).all()

    result = []

    for comment in comments:
        user = db.query(User).filter(
            User.id == comment.user_id
        ).first()

        result.append({
            "id": comment.id,
            "task_id": comment.task_id,
            "user_id": comment.user_id,
            "user_name": user.name if user else "Unknown User",
            "content": comment.content,
            "created_at": comment.created_at
        })

    return result


    task = db.query(Task).filter(
        Task.id == task_id,
        Task.project_id == project_id
    ).first()

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    comments = db.query(Comment).filter(
        Comment.task_id == task_id
    ).all()

    return comments


@app.delete(
    "/projects/{project_id}/tasks/{task_id}/comments/{comment_id}"
)
def delete_comment(
    project_id: int,
    task_id: int,
    comment_id: int,
    db: Session = Depends(get_db)
):

    task = db.query(Task).filter(
        Task.id == task_id,
        Task.project_id == project_id
    ).first()

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    comment = db.query(Comment).filter(
        Comment.id == comment_id,
        Comment.task_id == task_id
    ).first()

    if comment is None:
        raise HTTPException(
            status_code=404,
            detail="Comment not found"
        )

    db.delete(comment)
    db.commit()

    return {
        "message": "Comment deleted successfully"
    }


# ============================================================
# RISKS
# ============================================================

@app.post(
    "/projects/{project_id}/risks",
    response_model=RiskResponse
)
def create_risk(
    project_id: int,
    risk_data: RiskCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_manager)
):

    project = db.query(Project).filter(
        Project.id == project_id
    ).first()

    if project is None:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    if risk_data.task_id is not None:

        task = db.query(Task).filter(
            Task.id == risk_data.task_id,
            Task.project_id == project_id
        ).first()

        if task is None:
            raise HTTPException(
                status_code=404,
                detail="Related task not found"
            )

    new_risk = Risk(
        project_id=project_id,
        task_id=risk_data.task_id,
        risk_level=risk_data.risk_level,
        description=risk_data.description,
        recommendation=risk_data.recommendation
    )

    db.add(new_risk)
    db.commit()
    db.refresh(new_risk)

    return new_risk


@app.get(
    "/projects/{project_id}/risks",
    response_model=list[RiskResponse]
)
def get_risks(
    project_id: int,
    db: Session = Depends(get_db)
):

    risks = db.query(Risk).filter(
        Risk.project_id == project_id
    ).all()

    return risks


@app.delete(
    "/projects/{project_id}/risks/{risk_id}"
)
def delete_risk(
    project_id: int,
    risk_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_manager)
):

    risk = db.query(Risk).filter(
        Risk.id == risk_id,
        Risk.project_id == project_id
    ).first()

    if risk is None:
        raise HTTPException(
            status_code=404,
            detail="Risk not found"
        )

    db.delete(risk)
    db.commit()

    return {
        "message": "Risk deleted successfully"
    }

# ============================================================
# INVITATIONS - MANAGER WORKFLOW
# ============================================================

@app.get("/manager/invitations", response_model=list[InvitationResponse])
def get_manager_invitations(
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_manager)
):
    return db.query(Invitation).filter(
        Invitation.manager_id == current_user["user_id"]
    ).order_by(Invitation.id.desc()).all()


@app.delete("/manager/invitations/{invitation_id}")
def cancel_manager_invitation(
    invitation_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_manager)
):
    invitation = db.query(Invitation).filter(
        Invitation.id == invitation_id,
        Invitation.manager_id == current_user["user_id"]
    ).first()
    if invitation is None:
        raise HTTPException(status_code=404, detail="Invitation not found")
    if invitation.status != "PENDING":
        raise HTTPException(status_code=400, detail="Only pending invitations can be cancelled")
    invitation.status = "CANCELLED"
    db.commit()
    return {"message": "Invitation cancelled successfully"}


# ============================================================
# EMPLOYEE DASHBOARD
# ============================================================

@app.get("/employee/dashboard", response_model=DashboardResponse)
def employee_dashboard(
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_employee)
):
    user_id = current_user["user_id"]
    task_list = db.query(Task).filter(Task.assigned_to == user_id).all()
    total = len(task_list)
    completed = sum(1 for t in task_list if t.status == "DONE")
    in_progress = sum(1 for t in task_list if t.status == "IN_PROGRESS")
    overdue = sum(1 for t in task_list if t.due_date and t.due_date < datetime.utcnow().date() and t.status != "DONE")
    progress = round((completed / total) * 100, 2) if total else 0
    return {
        "total_projects": db.query(ProjectMember).filter(ProjectMember.user_id == user_id).count(),
        "total_tasks": total,
        "completed_tasks": completed,
        "in_progress_tasks": in_progress,
        "pending_tasks": total - completed - in_progress,
        "overdue_tasks": overdue,
        "overall_progress": progress,
    }


# ============================================================
# TASK DOCUMENTATION / PDF UPLOAD
# ============================================================

MAX_DOCUMENT_SIZE = 10 * 1024 * 1024


def _can_access_task(db: Session, task_id: int, current_user: dict):
    task = db.query(Task).filter(Task.id == task_id).first()
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    role = current_user.get("role")
    if role == "manager":
        return task
    if role in ("employee", "member") and task.assigned_to == current_user.get("user_id"):
        return task
    raise HTTPException(status_code=403, detail="You do not have access to this task")


@app.post("/tasks/{task_id}/documents", response_model=DocumentResponse)
async def upload_task_document(
    task_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    task = _can_access_task(db, task_id, current_user)
    if not file.filename:
        raise HTTPException(status_code=400, detail="A file is required")
    content_type = (file.content_type or "").lower()
    if content_type != "application/pdf" and not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF documents are allowed")
    data = await file.read(MAX_DOCUMENT_SIZE + 1)
    if len(data) > MAX_DOCUMENT_SIZE:
        raise HTTPException(status_code=400, detail="PDF must be 10 MB or smaller")
    document = Document(
        task_id=task.id,
        project_id=task.project_id,
        uploaded_by=current_user["user_id"],
        original_filename=file.filename,
        content_type="application/pdf",
        file_data=data,
        status="PENDING",
    )
    db.add(document)
    db.commit()
    db.refresh(document)
    return document


@app.get("/tasks/{task_id}/documents", response_model=list[DocumentResponse])
def get_task_documents(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    _can_access_task(db, task_id, current_user)
    return db.query(Document).filter(Document.task_id == task_id).order_by(Document.id.desc()).all()


@app.get("/documents/{document_id}/download")
def download_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    document = db.query(Document).filter(Document.id == document_id).first()
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    _can_access_task(db, document.task_id, current_user)
    from fastapi.responses import Response
    return Response(
        content=document.file_data,
        media_type=document.content_type,
        headers={"Content-Disposition": f'attachment; filename="{document.original_filename}"'}
    )


@app.put("/documents/{document_id}/review", response_model=DocumentResponse)
def review_document(
    document_id: int,
    review: DocumentReview,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_manager)
):
    document = db.query(Document).filter(Document.id == document_id).first()
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    document.status = review.status
    document.review_note = review.review_note
    document.reviewed_by = current_user["user_id"]
    document.reviewed_at = datetime.utcnow()
    db.commit()
    db.refresh(document)
    return document


# ============================================================
# MANAGER DASHBOARD / ANALYTICS
# ============================================================

@app.get("/manager/dashboard", response_model=DashboardResponse)
def manager_dashboard(
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_manager)
):
    manager_id = current_user["user_id"]
    project_list = db.query(Project).filter(Project.created_by == manager_id).all()
    project_ids = [p.id for p in project_list]
    task_list = db.query(Task).filter(Task.project_id.in_(project_ids)).all() if project_ids else []
    total = len(task_list)
    completed = sum(1 for t in task_list if t.status == "DONE")
    in_progress = sum(1 for t in task_list if t.status == "IN_PROGRESS")
    overdue = sum(1 for t in task_list if t.due_date and t.due_date < datetime.utcnow().date() and t.status != "DONE")
    progress = round((completed / total) * 100, 2) if total else 0
    employee_count = db.query(ProjectMember).filter(ProjectMember.project_id.in_(project_ids), ProjectMember.role == "employee").count() if project_ids else 0
    return {
        "total_projects": len(project_list),
        "total_tasks": total,
        "completed_tasks": completed,
        "in_progress_tasks": in_progress,
        "pending_tasks": total - completed - in_progress,
        "overdue_tasks": overdue,
        "overall_progress": progress,
    }


# ============================================================
# MANAGER / EMPLOYEE MESSAGES
# ============================================================


def _can_access_project(db: Session, project_id: int, current_user: dict):
    project = db.query(Project).filter(Project.id == project_id).first()
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    if current_user.get("role") == "admin":
        return project
    if current_user.get("role") == "manager" and project.created_by == current_user.get("user_id"):
        return project
    member = db.query(ProjectMember).filter(
        ProjectMember.project_id == project_id,
        ProjectMember.user_id == current_user.get("user_id")
    ).first()
    if member:
        return project
    raise HTTPException(status_code=403, detail="You do not have access to this project")


@app.post("/projects/{project_id}/messages", response_model=MessageResponse)
def create_message(
    project_id: int,
    message_data: MessageCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    _can_access_project(db, project_id, current_user)
    if not message_data.content.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    new_message = Message(
        project_id=project_id,
        sender_id=current_user["user_id"],
        content=message_data.content.strip(),
    )
    db.add(new_message)
    db.commit()
    db.refresh(new_message)
    return new_message



@app.get("/projects/{project_id}/messages", response_model=list[MessageResponse])
def get_messages(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    _can_access_project(db, project_id, current_user)

    messages = (
        db.query(Message)
        .filter(Message.project_id == project_id)
        .order_by(Message.created_at.asc(), Message.id.asc())
        .all()
    )

    result = []

    for msg in messages:
        sender = db.query(User).filter(
            User.id == msg.sender_id
        ).first()

        result.append({
            "id": msg.id,
            "project_id": msg.project_id,
            "sender_id": msg.sender_id,
            "sender_name": sender.name if sender else "Unknown User",
            "content": msg.content,
            "created_at": msg.created_at
        })

    return result


# ============================================================
# MEETINGS / CALL LINKS
# ============================================================

@app.post("/projects/{project_id}/meetings", response_model=MeetingResponse)
def create_meeting(
    project_id: int,
    meeting_data: MeetingCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_manager)
):
    project = _can_access_project(db, project_id, current_user)
    meeting = Meeting(
        project_id=project.id,
        created_by=current_user["user_id"],
        title=meeting_data.title,
        meeting_url=meeting_data.meeting_url,
        scheduled_at=meeting_data.scheduled_at,
        status="SCHEDULED",
    )
    db.add(meeting)
    db.commit()
    db.refresh(meeting)
    return meeting


@app.get("/projects/{project_id}/meetings", response_model=list[MeetingResponse])
def get_meetings(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    _can_access_project(db, project_id, current_user)
    return db.query(Meeting).filter(Meeting.project_id == project_id).order_by(Meeting.scheduled_at.asc()).all()


@app.put("/projects/{project_id}/meetings/{meeting_id}", response_model=MeetingResponse)
def update_meeting(
    project_id: int,
    meeting_id: int,
    meeting_data: MeetingUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_manager)
):
    _can_access_project(db, project_id, current_user)
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id, Meeting.project_id == project_id).first()
    if meeting is None:
        raise HTTPException(status_code=404, detail="Meeting not found")
    for key, value in meeting_data.model_dump(exclude_unset=True).items():
        setattr(meeting, key, value)
    db.commit()
    db.refresh(meeting)
    return meeting


# ============================================================
# AI-ASSISTED PROJECT RISK ANALYSIS
# ============================================================

@app.post("/projects/{project_id}/ai-risk-analysis")
def ai_risk_analysis(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_manager)
):
    from ai_service import analyze_project_risks
    project = db.query(Project).filter(Project.id == project_id).first()
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    requirements = db.query(Requirement).filter(Requirement.project_id == project_id).all()
    tasks = db.query(Task).filter(Task.project_id == project_id).all()
    context = f"Project: {project.name}\nDescription: {project.description or ''}\n"
    context += "Requirements:\n" + "\n".join(r.requirement_text for r in requirements)
    context += "\nTasks:\n" + "\n".join(f"{t.title} | {t.priority} | {t.status} | due {t.due_date}" for t in tasks)
    return {"project_id": project_id, "analysis": analyze_project_risks(context)}
