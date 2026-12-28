from fastapi import FastAPI

app = FastAPI(title="HS Football Recruiting Rankings")

@app.get("/")
def home():
    return {"message": "HS Football Recruting Rankings API is running"}
