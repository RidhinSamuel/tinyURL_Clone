from fastapi import FastAPI

app = FastAPI(
    docs_url = "/docs"
)

@app.get("/")
def helloWorld():
    return {"Message":"FastApi Working"}