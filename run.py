import uvicorn

if __name__ == "__main__":
    # Start the dev server pointing to the FastAPI app in app/main.py
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
