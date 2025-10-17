from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from utils.weekends import (
    tasks_start_end_on_weekends,
    tasks_on_weekends_year,
    tasks_on_weekends_by_comp_id,
)
from utils.json_parsing import arr_nodes_to_json

router = APIRouter()

class StartEndWeekends(BaseModel):
    month: str
    year: str

@router.post("/get_weekends_se")
async def get_weekends_se(request: Request, body: StartEndWeekends):
    arr_of_task_nodes = request.app.state.arr_of_task_nodes

    if arr_of_task_nodes is None:
        return {"status": "error", "message": "Please upload the JSON file"}

    try:
        _map = {
            "january": 1, "february": 2, "march": 3, "april": 4, "may": 5,
            "june": 6, "july": 7, "august": 8, "september": 9,
            "october": 10, "november": 11, "december": 12
        }
        month = _map[body.month.lower()]
        year = int(body.year)
        response = tasks_start_end_on_weekends(month, year, arr_of_task_nodes)
        # return {"tasks_se_on_weekends": arr_nodes_to_json(response)}
        return {"tasks": arr_nodes_to_json(response)["tasks"]}
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid month or year")


class StartEndWeekendsByYear(BaseModel):
    year: str

@router.post("/get_weekends_by_year_se")
async def get_weekends_by_year_se(request: Request, body: StartEndWeekendsByYear):
    arr_of_task_nodes = request.app.state.arr_of_task_nodes

    if arr_of_task_nodes is None:
        return {"status": "error", "message": "Please upload the JSON file"}

    try:
        year = int(body.year)
        response = tasks_on_weekends_year(year, arr_of_task_nodes)
        # return {"tasks_se_on_weekends_by_year": arr_nodes_to_json(response)}
        return {"tasks": arr_nodes_to_json(response)["tasks"]}
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid year")


class TaskLandsOrNotWeekend(BaseModel):
    component_id: str

@router.post("/see_task_lands_or_not_weekend")
async def see_task_lands_or_not_weekend(request: Request, body: TaskLandsOrNotWeekend):
    arr_of_task_nodes = request.app.state.arr_of_task_nodes

    try:
        component_id = int(body.component_id)
        response = tasks_on_weekends_by_comp_id(component_id, arr_of_task_nodes)
        # return {"tasks_lands_or_not_weekend_by_component_id": response}
        return {"tasks": [response]}  # <-- always return an array
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid component_id: {e}")
