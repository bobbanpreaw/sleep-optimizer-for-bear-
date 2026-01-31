from fastapi import FastAPI, Depends, Form, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from sqlmodel import Session, select
from database import create_db_and_tables, get_session, SleepLog
from logic import calculate_sleep_cycles 

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.post("/login")
async def login(username: str = Form(...)):
    response = RedirectResponse(url="/", status_code=303)
    response.set_cookie(key="username", value=username) # เก็บชื่อพี่หมีไว้
    return response

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    username = request.cookies.get("username")
    if not username: return RedirectResponse(url="/login")
    return templates.TemplateResponse("index.html", {"request": request, "username": username})

@app.post("/calculate")
async def calculate(request: Request, wakeup_time: str = Form(...)):
    results = calculate_sleep_cycles(wakeup_time)
    username = request.cookies.get("username", "Guest")
    return templates.TemplateResponse("index.html", {
        "request": request, "results": results, "wakeup_time": wakeup_time, "username": username
    })

@app.post("/save_log")
async def save_log(request: Request, bedtime: str=Form(...), wakeup: str=Form(...), score: int=Form(...), session: Session=Depends(get_session)):
    user = request.cookies.get("username", "Guest")
    new_log = SleepLog(user_id=user, freshness_score=score, notes=f"นอน {bedtime} -> ตื่น {wakeup}")
    session.add(new_log)
    session.commit()
    return RedirectResponse(url="/history?msg=success", status_code=303)

@app.get("/history", response_class=HTMLResponse)
async def history(request: Request, session: Session=Depends(get_session)):
    logs = session.exec(select(SleepLog).order_by(SleepLog.id.desc())).all()
    return templates.TemplateResponse("history.html", {"request": request, "logs": logs})

@app.post("/delete/{log_id}")
async def delete_log(log_id: int, session: Session=Depends(get_session)):
    log = session.get(SleepLog, log_id)
    if log:
        session.delete(log)
        session.commit()
    return RedirectResponse(url="/history?msg=deleted", status_code=303)