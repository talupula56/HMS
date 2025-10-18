#######################################################################################################################################
#######################################################################################################################################
#######################################################################################################################################




# main.py
import os
from fastapi import FastAPI
from concurrent.futures import ThreadPoolExecutor
from app.routers import client_compiler, mynewfile_c,mynewfile_csharp  # ← import fixed filename

app = FastAPI()

# Initialize thread pool for subprocess execution
app.state.executor = ThreadPoolExecutor(max_workers=10)

# Include routers
app.include_router(client_compiler.router)
app.include_router(mynewfile_c.router)  # ← fixed to router
app.include_router(mynewfile_csharp.router)

# Cleanup thread pool on shutdown
@app.on_event("shutdown")
def shutdown_event():
    app.state.executor.shutdown(wait=True)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, workers=4)
