from fastapi import FastAPI

app = FastAPI()

MESSAGE = "Hello, World!"
STATUS = "ok"
VERSION = "1.0.0"


@app.get("/")
def read_root():
    return {"message": MESSAGE}


@app.get("/health")
def health():
    return {"status": STATUS}


@app.get("/version")
def version():
    return {"version": VERSION}
