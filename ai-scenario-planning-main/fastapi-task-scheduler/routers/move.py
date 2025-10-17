from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from utils.movement import push_forward, push_backwards

router = APIRouter()

class MoveForwardRequest(BaseModel):
    component_id: str
    offset: str

@router.post("/forward_request")
async def forward_request(request: Request, forward_request: MoveForwardRequest):
    arr_of_task_nodes = request.app.state.arr_of_task_nodes

    if arr_of_task_nodes is None:
        raise HTTPException(status_code=400, detail="Please upload the JSON file")

    try:
        _id = int(forward_request.component_id)
        offset = int(forward_request.offset)

        if _id > 0 and _id <= len(arr_of_task_nodes):
            node = arr_of_task_nodes[_id - 1]
            modified = push_forward(node, offset)
            return {"updatedTasks": modified}
        else:
            raise HTTPException(status_code=400, detail="Invalid component id")

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


class MoveBackwardRequest(BaseModel):
    component_id: str
    offset: str
    move_successors: bool

@router.post("/backward_request")
async def back_request(request: Request, back_request: MoveBackwardRequest):
    arr_of_task_nodes = request.app.state.arr_of_task_nodes

    if arr_of_task_nodes is None:
        raise HTTPException(status_code=400, detail="Please upload the JSON file")

    try:
        _id = int(back_request.component_id)
        offset = int(back_request.offset)
        move_succ = back_request.move_successors

        if _id > 0 and _id <= len(arr_of_task_nodes):
            node = arr_of_task_nodes[_id - 1]
            modified = push_backwards(node, offset, move_succ)
            return {"updatedTasks": modified}
        else:
            raise HTTPException(status_code=400, detail="Invalid component id")

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
