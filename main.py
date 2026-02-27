import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from app.api.find_investors import router as find_investors_router
from app.api.firms import router as firms_router

# Load environment variables from .env file
load_dotenv()

app = FastAPI(
    title="LP-GP Finder API",
    description="API for finding and managing investment firms.",
    version="1.0.0"
)

# Set up CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

@app.get("/")
def read_root():
    return {"message": "Welcome to the LP-GP Finder API"}

# Include the API routers
app.include_router(find_investors_router, prefix="/api")
app.include_router(firms_router, prefix="/api")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
