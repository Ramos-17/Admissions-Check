from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes.db_analysis import router as analysis_router
from routes.upload import router as upload_router

app = FastAPI()

# Let the React frontend (Vite dev server) call this API from the browser
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET", "POST"],
)

app.include_router(upload_router)
app.include_router(analysis_router)

@app.get("/")
def root():
    return {"message": "Works!"}
