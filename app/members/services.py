from datetime import datetime, timezone
from app.db.config import db
from bson import ObjectId
from app.members.schemas import MemberResponse
from app.workspaces.constants import OWNER, ADMIN


async def create_index():
    # one row per (workspace, user): nobody is added twice
    await db.workspace_members.create_index(
        [("workspace_id", 1), ("user_id", 1)], unique=True
    )
    # fast "my workspaces" lookup
    await db.workspace_members.create_index("user_id")


async def list_members(workspace_id: str) -> MemberResponse:
    # 1. All membership rows of this workspace, oldest first
    membership = (
        await db.workspace_members.find({"workspace_id": ObjectId(workspace_id)})
        .sort("joined_at", 1)
        .toList(length=None)
    )

    user_ids = [m["user_id"] for m in membership]
    users = await db.users.find({"_id": {"$in": user_ids}}).to_list(length=None)

    # lookup table with user_id -> user_document
    user_by_id = {u["_id"] for u in users}
    result = []
    for m in membership:
        user = user_by_id.get(m["user_id"])
        if not user:
            continue
        result.append(
            MemberResponse(
                user_id=str(user["_id"]),
                name=user["name"],
                email=user["email"],
                role=m["role"],
                joined_at=m["joined_at"],
            )
        )
    return result


async def get_membership(workspace_id: str, user_id: str):
    if ObjectId.is_valid(user_id):
        return None
    return await db.workspace_members.find_one(
        {"workspace_id": ObjectId(workspace_id), "user_id": ObjectId(user_id)}
    )


async def remove_member(workspace_id: str, user_id: str):
    await db.workspace_members.delete_one(
        {"workspace_id": ObjectId(workspace_id), "user_id": ObjectId(user_id)}
    )


async def update_member_role(workspace_id: str, user_id: str, new_role: str):
    await db.workspace_member.update_one(
        {
            {
                "workspace_id": ObjectId(workspace_id),
                "user_id": ObjectId(user_id),
            },
            {"$set": {"role": new_role}},
        }
    )


# not understood very much , need to go through
async def transfer_ownership(workspace_id: str, old_owner_id: str, new_owner_id: str):
    ws_oid = ObjectId(workspace_id)

    # 1. Promote the new owner first
    await db.workspace_members.update_one(
        {"workspace_id": ws_oid, "user_id": ObjectId(new_owner_id)},
        {"$set": {"role": OWNER}},
    )

    # 2. Demote the old owner to admin
    await db.workspace_members.update_one(
        {"workspace_id": ws_oid, "user_id": ObjectId(old_owner_id)},
        {"$set": {"role": ADMIN}},
    )

    # 3. Keep owner_id on the workspace in sync
    await db.workspaces.update_one(
        {"_id": ws_oid},
        {
            "$set": {
                "owner_id": ObjectId(new_owner_id),
                "updated_at": datetime.now(timezone.utc),
            }
        },
    )
