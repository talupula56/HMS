import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from concurrent.futures import ThreadPoolExecutor
from app.routers import client_compiler,mynewfile_c
from app.dependences.config import global_test_cases
from fastapi.responses import HTMLResponse


app = FastAPI()

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

## get custom ui
@app.get("/", response_class=HTMLResponse)
async def root():
    with open("static/index.html") as f:
        return f.read()


# Initialize thread pool for subprocess execution
app.state.executor = ThreadPoolExecutor(max_workers=10)

# Include router
app.include_router(client_compiler.router)
app.include_router(mynewfile.router)

# Cleanup thread pool on shutdown
@app.on_event("shutdown")
def shutdown_event():
    app.state.executor.shutdown(wait=True)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, workers=4)