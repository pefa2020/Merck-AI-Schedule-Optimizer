from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from utils.holidays import (
    tasks_through_holidays_by_comp_id,
    tasks_on_holidays_by_comp_id,
    tasks_on_holidays_by_year,
    tasks_on_holidays_by_month_year
)
from utils.json_parsing import arr_nodes_to_json

router = APIRouter()

class TaskThroughHoliday(BaseModel):
    component_id: str

@router.post("/see_task_through_holiday")
async def see_task_through_holiday(request: Request, body: TaskThroughHoliday):
    try:
        component_id = int(body.component_id)
        task_nodes = request.app.state.arr_of_task_nodes

        if task_nodes is None:
            raise HTTPException(status_code=400, detail="Task data not initialized.")

        response = tasks_through_holidays_by_comp_id([component_id], task_nodes)
        return {"tasks": response}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid component_id {e}")


class TaskLandsOrNotHoliday(BaseModel):
    component_id: str

@router.post("/see_task_lands_or_not_holiday")
async def see_task_lands_or_not_holiday(request: Request, body: TaskLandsOrNotHoliday):
    try:
        component_id = int(body.component_id)
        task_nodes = request.app.state.arr_of_task_nodes

        if task_nodes is None:
            raise HTTPException(status_code=400, detail="Task data not initialized.")

        response = tasks_on_holidays_by_comp_id([component_id], task_nodes)
        return {"tasks": response}

    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid component_id {e}")


class StartEndHolidaysByYear(BaseModel):
    year: str

@router.post("/get_holidays_by_year_se")
async def get_holidays_by_year_se(request: Request, body: StartEndHolidaysByYear):
    task_nodes = request.app.state.arr_of_task_nodes

    if task_nodes is None:
        return {"status": "error", "message": "Please upload the JSON file"}

    try:
        year = int(body.year)
        response = tasks_on_holidays_by_year(year, task_nodes)
        return {"tasks": arr_nodes_to_json(response)["tasks"]}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid year {e}")


class StartEndHolidays(BaseModel):
    month: str
    year: str

@router.post("/get_holidays_se")
async def get_holidays_se(request: Request, body: StartEndHolidays):
    task_nodes = request.app.state.arr_of_task_nodes

    if task_nodes is None:
        return {"status": "error", "message": "Please upload the JSON file"}

    try:
        _map = {
            "january": 1, "february": 2, "march": 3, "april": 4, "may": 5,
            "june": 6, "july": 7, "august": 8, "september": 9,
            "october": 10, "november": 11, "december": 12
        }
        month = _map[body.month.lower()]
        year = int(body.year)

        response = tasks_on_holidays_by_month_year(month, year, task_nodes)
        return {"tasks": arr_nodes_to_json(response)["tasks"]}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid month or year: {e}")
