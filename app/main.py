from fastapi import Depends, FastAPI

from app.auth import get_current_user

app = FastAPI()

MESSAGE = "Hello, World!"
STATUS = "ok"
VERSION = "1.0.0"


@app.get("/")
def read_root(user: dict = Depends(get_current_user)):
    return {"message": MESSAGE}


@app.get("/health")
def health():
    return {"status": STATUS}


@app.get("/version")
def version(user: dict = Depends(get_current_user)):
    return {"version": VERSION}
