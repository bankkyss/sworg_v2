"""
Main entry point for the backend API.
"""
from fastapi import FastAPI

app = FastAPI(title="Backend API")

@app.get("/")
async def root():
    return {"message": "Welcome to the Backend API"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)