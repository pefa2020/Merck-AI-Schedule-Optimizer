from fastapi import FastAPI, File, UploadFile, Form, HTTPException, Body, Request
from agent import extract_info, extract_entities
from pydantic import BaseModel
import requests
import json
import os
import shutil
import os
# added by Percy
import uvicorn
from dateutil import parser
from datetime import datetime, timedelta
from percy_agent import ListNode, populate_arr_with_nodes, populate_dependencies_of_arr, push_forward, arr_nodes_to_json, isHoliday, push_backwards, tasks_start_end_on_weekends, tasks_on_weekends_year, tasks_on_weekends_by_comp_id, tasks_on_holidays_by_comp_id, tasks_on_holidays_by_year, tasks_on_holidays_by_month_year, tasks_through_holidays_by_comp_id
from date_handling import date_format
from typing import Optional

app = FastAPI()

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

#Declare our global variable: JSON data
df_json_parsed = None
# arr_of_task_nodes = []
arr_of_task_nodes: Optional[list[ListNode]] = None


@app.post("/upload_json")
async def upload_json(file: UploadFile = File(...)):
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    return {"message": f"File '{file.filename}' uploaded successfully", "file_path": file_path}

# ✅ Define Pydantic Model for JSON Payload
class QueryRequest(BaseModel):
    query: str
    json_url: str

@app.post("/query_json")
async def query_json(payload: QueryRequest):
    try:
        query = payload.query
        json_url = payload.json_url

        # Validate JSON URL
        if not json_url.startswith("http"):
            raise HTTPException(status_code=400, detail="Invalid JSON URL provided.")

        # 🔹 Download JSON file from URL
        response = requests.get(json_url)
        if response.status_code != 200:
            raise HTTPException(status_code=400, detail=f"Failed to download JSON file. HTTP {response.status_code}")

        # 🔹 Parse JSON content
        try:
            json_data = response.json()

        except json.JSONDecodeError:
            raise HTTPException(status_code=400, detail="Invalid JSON format.")

        # 🔹 Extract entities (Pass tasks list correctly)
        entities = extract_entities(query, json_data["tasks"])  # ✅ FIXED!

        # 🔹 Process query using JSON data
        response_data = extract_info(query, json_data)  

        return {
            "entities": entities,
            "answer": response_data.get("answer", "No answer found"),
            "confidence": response_data.get("confidence", None),
            "affected_tasks": response_data.get("affected_tasks", [])
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

 # Added by Percy
"""
 - Observations:
    - will pass a component_id , and a json_url
"""

@app.post(("/init_json"))
async def init_json(request: Request):
    global df_json_parsed
    global arr_of_task_nodes

    print("Arrive here!!!!!")
    
    # Define Global Variable now that we ensured there's a JSON
    try:
        json_to_parse = await request.json()
        
        # Making sure 'tasks' key exists in JSON
        if "tasks" not in json_to_parse:
            raise HTTPException(status_code=400, detail="Missing 'tasks' key in JSON data")
        
        
        df_json_parsed = json_to_parse["tasks"][1:]
        # Preprocessing step for df_json_parsed Global Variable
        for item in df_json_parsed:
            # Decode if item["start"] is a bytes object
            date_str_start = item["start"].decode("utf-8") if isinstance(item["start"], bytes) else item["start"]
            date_str_finish = item["finish"].decode("utf-8") if isinstance(item["finish"], bytes) else item["finish"] # this last one was a "start". Fixed now.

            
            # Use parser.parse for non-ISO formats
            date_obj_start = parser.parse(date_str_start)
            date_obj_finish = parser.parse(date_str_finish)

            # Format date as 'Mon 03/18/25'
            item["start"] = date_obj_start.strftime('%a %m/%d/%y')
            item["finish"] = date_obj_finish.strftime('%a %m/%d/%y')
            # print(item)
        
        # Populate arr with nodes
        arr_of_task_nodes = populate_arr_with_nodes(df_json_parsed)
        # Populate dependencies (successors/predecessors) in arr_of_task_nodes
        # print(df_json_parsed)
        
        print("This is arr of task NODES: ", arr_of_task_nodes)
        populate_dependencies_of_arr(arr_of_task_nodes, df_json_parsed)
        
        for node in arr_of_task_nodes:
            print(f"Task {node.component_id} predecessors: {[n.component_id for n in node.predecessors]}")
            print(f"Task {node.component_id} successors: {[n.component_id for n in node.successors]}")
        
        return
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

class MoveForwardRequest(BaseModel):
    component_id: str # will get the node later
    offset: str # amount of days

@app.post("/forward_request")
async def forward_request(forward_request: MoveForwardRequest):
    if arr_of_task_nodes is []:
        raise HTTPException(status_code=400, detail="Please upload the JSON file")
    try:
        
        _id = int(forward_request.component_id)
        offset = int(forward_request.offset)
        print("good till here with _id: ", _id, " and offset: ", offset)
        
        # Validate the Id is within bounds and will refer to a predefined node
        if _id > 0 and _id <= len(arr_of_task_nodes):
            # id is Valid
            # Get respective node
            node = arr_of_task_nodes[_id - 1]
            print("About to use push_forward func")
            modified = push_forward(node, offset)
            print("It went on successfully")
            # return { "new_arr_of_task_nodes": arr_nodes_to_json(arr_of_task_nodes) }
            print("Modified nodes returned:", modified)
            # return { "new_arr_of_task_nodes": modified }
            return {
                # "summary": f" Moved task {_id} forward by {offset} day(s).",
                "updatedTasks": modified
            }

            # return {"new_arr_of_task_nodes": "It went well" }
        else:
            raise HTTPException(status_code=400, detail="Invalid component id")
        
    except HTTPException as http_exc:
        raise http_exc  # Let FastAPI handle proper HTTP responses
    except Exception as e:
        import traceback
        traceback.print_exc()  # <--- this prints the full error to the termin
        raise HTTPException(status_code=500, detail=str(e))
    return

class MoveBackwardRequest(BaseModel):
    component_id: str # will get the node later
    offset: str # amount of days
    move_successors: bool
    
@app.post("/backward_request")
async def back_request(back_request: MoveBackwardRequest):
    print("Arrived at backward request")
    if arr_of_task_nodes is []:
        raise HTTPException(status_code=400, detail="Please upload the JSON file")
    try:
        _id = int(back_request.component_id)
        offset = int(back_request.offset)
        move_succ = True if back_request.move_successors else False
        
        print("good till here with _id: ", _id, ", offset: ", offset, " and move_succ: ", move_succ)
        
        # Validate the Id is within bounds and will refer to a predefined node
        if _id > 0 and _id <= len(arr_of_task_nodes):
            # id is Valid
            # Get respective node
            node = arr_of_task_nodes[_id - 1]
            # modified = push_backwards(node, offset, move_succ)
            modified = push_backwards(node, offset, move_succ)
            # return { "new_arr_of_task_nodes": arr_nodes_to_json(arr_of_task_nodes) }
            return {
                # "summary": f"⬅️ Moved task {_id} backward by {offset} day(s).",
                "updatedTasks": modified
            }
        else:
            raise HTTPException(status_code=400, detail="Invalid component id")
        
    except Exception as e:
        # raise HTTPException(status_code=500, detail=str(e))
        import traceback
        traceback.print_exc()  # This will show the real reason
        raise HTTPException(status_code=500, detail=str(e))
    return

class StartEndWeekends(BaseModel):
    month: str
    year: str

@app.post('/get_weekends_se')
async def get_weekends_se(request: StartEndWeekends):
    print("ARRIVED")
    if arr_of_task_nodes is None:
        # throw error response (JSON) right here and return from function. Don''t use raise
        return {
            'status': 'error',
            'message': 'Please upload the JSON file',
        }
    else:
        try:
            # will get a month name convert to number for strrtime usage
            _map = {
                'january': 1,
                'february': 2,
                'march': 3,
                'april': 4,
                'may': 5,
                'june': 6,
                'july': 7,
                'august': 8,
                'september': 9,
                'october': 10,
                'november': 11,
                'december': 12
            }
            month = _map[str(request.month).lower()]
            year = int(request.year)
            response = tasks_start_end_on_weekends(month, year, arr_of_task_nodes)
            if response == []:
                print("Response is NULL")
            for node in response:
                print("Here you go: ", node.component_id)
            print("month: ", month, " year: ", year)
            return { 'tasks_se_on_weekends': arr_nodes_to_json(response) }
        except Exception as e:
            raise HTTPException(status_code=400, detail="Invalid month or year")
    return

class StartEndWeekendsByYear(BaseModel):
    year: str

@app.post('/get_weekends_by_year_se')
async def get_weekends_by_year_se(request: StartEndWeekendsByYear):
    if arr_of_task_nodes is None:
        return {
            'status': 'error',
            'message': 'Please upload the JSON file',
        }
    else:
        try:
            year = int(request.year)
            response = tasks_on_weekends_year(year, arr_of_task_nodes)
            if response == []:
                print("Response is NULL")
            return { 'tasks_se_on_weekends_by_year': arr_nodes_to_json(response) }
        except Exception as e:
            raise HTTPException(status_code=400, detail="Invalid year")
    return

class TaskLandsOrNotWeekend(BaseModel):
    component_id : str

@app.post('/see_task_lands_or_not_weekend')
async def see_task_lands_or_not_weekend(request: TaskLandsOrNotWeekend):
    print("Arrived")
    # if arr_of_task_nodes is None:
    #     return {
    #         'status': 'error',
    #         'message': 'Please upload the JSON file',
    #     }
    # else:
    try:
        component_id = int(request.component_id)
        print("THIS IS  received component_id: ", component_id)
        response = tasks_on_weekends_by_comp_id(component_id, arr_of_task_nodes)
        if response == {}:
            print("Response is NULL")
        return { 'tasks_lands_or_not_weekend_by_component_id': response }
    except Exception as e:
        raise HTTPException(status_code=400, detail="Invalid component_id")
    return

class TaskThroughHoliday(BaseModel):
    component_id: str

@app.post('/see_task_through_holiday')
async def see_task_through_holiday(request: TaskThroughHoliday):
    print("Arrived")
    try:
        component_id = int(request.component_id)
        print("THIS IS recieved component_id: ", component_id)
        response = tasks_through_holidays_by_comp_id([component_id], arr_of_task_nodes)
        if not response:
                print("Response is NULL")
        # return { 'tasks_through_holiday_by_component_id': response }
        return { "tasks" : response}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid component_id {e}")
    return

class TaskLandsOrNotHoliday(BaseModel):
    component_id: str

@app.post('/see_task_lands_or_not_holiday')
async def see_task_lands_or_not_holiday(request: TaskLandsOrNotHoliday):
    print("Arrived")
    try:
        component_id = int(request.component_id)
        print("THIS IS recieved component_id: ", component_id)
        response = tasks_on_holidays_by_comp_id([component_id], arr_of_task_nodes)
        if not response:
                print("Response is NULL")
        # return { 'tasks_lands_or_not_holiday_by_component_id': response }
        return { "tasks" : response}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid component_id {e}")
    return

class StartEndHolidaysByYear(BaseModel):
    year: str

@app.post('/get_holidays_by_year_se')
async def get_holidays_by_year_se(request: StartEndHolidaysByYear):
    if arr_of_task_nodes is None:
        return {
            'status': 'error',
            'message': 'Please upload the JSON file',
        }
    else:
        try:
            year = int(request.year)
            response = tasks_on_holidays_by_year(year, arr_of_task_nodes)
            if not response:
                print("Response is NULL")
            # return { 'tasks_se_on_holidays_by_year': arr_nodes_to_json(response) }
            return { "tasks": arr_nodes_to_json(response)["tasks"] }
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Invalid year{e}")
    return

class StartEndHolidays(BaseModel):
    month: str
    year: str

@app.post('/get_holidays_se')
async def get_holidays_se(request: StartEndHolidays):
    print("ARRIVED")
    if arr_of_task_nodes is None:
        return {
            'status': 'error',
            'message': 'Please upload the JSON file',
        }

    try:
        _map = {
            'january': 1, 'february': 2, 'march': 3, 'april': 4,
            'may': 5, 'june': 6, 'july': 7, 'august': 8,
            'september': 9, 'october': 10, 'november': 11, 'december': 12
        }
        month = _map[request.month.lower()]
        year = int(request.year)

        response = tasks_on_holidays_by_month_year(month, year, arr_of_task_nodes)
        if not response:
            print("Response is NULL")
        for node in response:
            print("Here you go:", node.component_id)
        print("month:", month, "year:", year)

        # return { 'tasks_se_on_holidays': arr_nodes_to_json(response) }
        return { "tasks": arr_nodes_to_json(response)["tasks"] }

    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid month or year: {e}")
