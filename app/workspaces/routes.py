from fastapi import APIRouter, Depends, HTTPException

from app.users.dependency import get_current_user
from app.workspaces.constants import OWNER, ADMIN, MEMBER
from app.workspaces.schemas import WorkspaceCreate, WorkspaceResponse, WorkspaceUpdate
from app.workspaces import services
from app.workspaces.dependencies import require_role

router = APIRouter(prefix="/workspaces", tags=["workspace"])


@router.post("", response_model=WorkspaceResponse, status_code=201)
async def create_workspace(
    data: WorkspaceCreate,
    current_user=Depends(get_current_user),
):
    return await services.create_workspace(data, current_user["id"])


@router.get("", response_model=list[WorkspaceResponse])
async def list_my_workspace(current_user=Depends(get_current_user)):
    return await services.list_my_workspace(current_user["id"])


@router.get("/{workspace_id}", response_model=WorkspaceResponse)
async def get_workspace(
    workspace_id: str,
    member=Depends(require_role(OWNER, ADMIN, MEMBER)),
):
    workspace = await services.get_workspace(workspace_id, member["role"])
    if not workspace:
        raise HTTPException(status_code=404, detail="Workspace not found")
    return workspace


@router.patch("/{workspace_id}", response_model=WorkspaceResponse)
async def update_workspace(
    workspace_id: str,
    data: WorkspaceUpdate,
    member=Depends(require_role(OWNER, ADMIN)),
):
    changes = data.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=400, detail="Nothing to update")

    workspace = await services.update_workspace(workspace_id, changes, member["role"])
    if not workspace:
        raise HTTPException(status_code=404, detail="Workspace not found")
    return workspace


@router.delete("/{workspace_id}", status_code=200)
async def delete_workspace(workspace_id: str, member=Depends(require_role(OWNER))):
    await services.delete_workspace(workspace_id)
    return {"message": "Workspace deleted"}
