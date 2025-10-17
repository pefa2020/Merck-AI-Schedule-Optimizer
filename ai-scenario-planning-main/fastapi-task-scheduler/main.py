from fastapi import FastAPI
from routers import upload, query, move, weekends, holidays

app = FastAPI()
app.state.df_json_parsed = None
app.state.arr_of_task_nodes = None

# Register routers
app.include_router(upload.router)
app.include_router(query.router)
app.include_router(move.router)
app.include_router(weekends.router)
app.include_router(holidays.router)
