from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
import requests
import json
from agent import extract_info, extract_entities

router = APIRouter()

class QueryRequest(BaseModel):
    query: str
    json_url: str | None = None  # Optional: allows querying in-memory data if needed

@router.post("/query_json")
async def query_json(request: Request, payload: QueryRequest):
    try:
        if payload.json_url:
            if not payload.json_url.startswith("http"):
                raise HTTPException(status_code=400, detail="Invalid JSON URL provided.")

            response = requests.get(payload.json_url)
            if response.status_code != 200:
                raise HTTPException(status_code=400, detail=f"Failed to download JSON. HTTP {response.status_code}")

            try:
                json_data = response.json()
            except json.JSONDecodeError:
                raise HTTPException(status_code=400, detail="Invalid JSON format")

        else:
            # Fallback to in-memory data
            json_data = {
                "tasks": request.app.state.df_json_parsed
            }

        entities = extract_entities(payload.query, json_data["tasks"])
        response_data = extract_info(payload.query, json_data)

        return {
            "entities": entities,
            "answer": response_data.get("answer", "No answer found"),
            "confidence": response_data.get("confidence"),
            "affected_tasks": response_data.get("affected_tasks", [])
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
