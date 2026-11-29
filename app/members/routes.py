from app.members.schemas import MemberResponse, RoleUpdate, TransferOwnership
from app.workspaces.dependencies import require_role
from fastapi import APIRouter, Depends, HTTPException
from app.members import services
from app.workspaces.constants import OWNER, MEMBER, ADMIN

router = APIRouter(prefix="/workspaces", tags=["Members"])


@router.get("/{workspace_id}/members", response_model=list[MemberResponse])
async def list_members(
    workspace_id: str, member=Depends(require_role(OWNER, ADMIN, MEMBER))
):
    return await services.list_members(workspace_id)


@router.patch("/{workspace_id}/members/{user_id}", status_code=204)
async def change_member_role(
    workspace_id: str,
    user_id: str,
    data: RoleUpdate,
    member=Depends(require_role(OWNER)),
):
    target = await services.get_membership(workspace_id, user_id)
    if not target:
        raise HTTPException(status_code=404, detail="Member not found")

    if target["role"] == OWNER:
        raise HTTPException(status_code=400, detail="Owner's role cannot be changed")

    await services.update_member_role(workspace_id, user_id, data.role)


@router.delete("/{workspace_id}/members/{user_id}", status_code=204)
async def remove_member(
    workspace_id: str,
    user_id: str,
    member=Depends(require_role(OWNER, ADMIN)),
):
    target = await services.get_membership(workspace_id, user_id)
    if not target:
        raise HTTPException(status_code=404, detail="Member not found")

    if target["role"] == OWNER:
        raise HTTPException(status_code=403, detail="Owner cannot be removed")

    if member["role"] == ADMIN and target["role"] != MEMBER:
        raise HTTPException(status_code=403, detail="Admins can only remove members")

    await services.remove_member(workspace_id, user_id)


@router.post("/{workspace_id}/leave", status_code=204)
async def leave_workspace(
    workspace_id: str,
    member=Depends(require_role(OWNER, ADMIN, MEMBER)),
):
    if member["role"] == OWNER:
        raise HTTPException(
            status_code=400,
            detail="Owner cannot leave. Transfer ownership first.",
        )
    await services.remove_member(workspace_id, str(member["user_id"]))


@router.post("/{workspace_id}/transfer-ownership", status_code=204)
async def transfer_ownership(
    workspace_id: str,
    data: TransferOwnership,
    member=Depends(require_role(OWNER)),
):
    # can't transfer to yourself
    if data.new_owner_id == str(member["user_id"]):
        raise HTTPException(status_code=400, detail="You are already the owner")

    # new owner must already be a member of this workspace
    target = await services.get_membership(workspace_id, data.new_owner_id)
    if not target:
        raise HTTPException(status_code=404, detail="Member not found")

    await services.transfer_ownership(
        workspace_id, str(member["user_id"]), data.new_owner_id
    )
