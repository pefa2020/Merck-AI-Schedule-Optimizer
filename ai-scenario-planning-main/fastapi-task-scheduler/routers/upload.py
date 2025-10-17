from fastapi import APIRouter, UploadFile, File, Request, HTTPException
from dateutil import parser
import os, shutil
from utils.json_parsing import populate_arr_with_nodes
from utils.relationships import populate_dependencies_of_arr

router = APIRouter()

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Global JSON/task state (will be accessed by other routers)
df_json_parsed = None
arr_of_task_nodes = None

@router.post("/upload_json")
async def upload_json(file: UploadFile = File(...)):
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    return {"message": f"File '{file.filename}' uploaded successfully", "file_path": file_path}

@router.post("/init_json")
async def init_json(request: Request):
    try:
        json_to_parse = await request.json()

        if "tasks" not in json_to_parse:
            raise HTTPException(status_code=400, detail="Missing 'tasks' key")

        df_json_parsed = json_to_parse["tasks"][1:]  # ⬅️ exclude the first task if needed

        for item in df_json_parsed:
            item["start"] = parser.parse(item["start"]).strftime('%a %m/%d/%y')
            item["finish"] = parser.parse(item["finish"]).strftime('%a %m/%d/%y')

        arr_of_task_nodes = populate_arr_with_nodes(df_json_parsed)
        populate_dependencies_of_arr(arr_of_task_nodes, df_json_parsed)

        # ✅ Save to app.state so other routes can access it
        request.app.state.arr_of_task_nodes = arr_of_task_nodes
        request.app.state.df_json_parsed = df_json_parsed

        print("✅ app.state.arr_of_task_nodes initialized!")
        return {"message": "Initialization successful."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
