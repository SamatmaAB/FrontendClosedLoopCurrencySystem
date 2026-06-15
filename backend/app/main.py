from fastapi import FastAPI
from app.routes import users, transactions, events, contributions

app = FastAPI(title="Campus Currency Engine", version="1.0.0")

# Hook up the web routes
app.include_router(users.router, prefix="/api/v1")
app.include_router(transactions.router, prefix="/api/v1")
app.include_router(events.router, prefix="/api/v1")
app.include_router(contributions.router, prefix="/api/v1")

@app.get("/")
def read_root():
    return {"status": "healthy", "engine": "Campus Currency API"}