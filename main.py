"""
FastAPI 后端服务
"""
import os
import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Optional

from fastapi import FastAPI, Request, Depends, HTTPException, status
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from dotenv import load_dotenv

from scorer import ScriptScorer
from analyzer import DeepSeekAnalyzer
from database import HistoryManager

load_dotenv()

app = FastAPI(title="短视频文案分析助手")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

history_manager = HistoryManager()

API_KEY = os.getenv("DEEPSEEK_API_KEY", "")

USERS = {
    "admin": {
        "password_hash": hashlib.sha256("admin123".encode()).hexdigest(),
        "created_at": datetime.now().isoformat()
    }
}

SESSION_TOKEN_EXPIRE = timedelta(hours=24)
sessions = {}


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(password: str, password_hash: str) -> bool:
    return hash_password(password) == password_hash


def create_session_token() -> str:
    return secrets.token_urlsafe(32)


def get_current_user(request: Request):
    token = request.cookies.get("session_token")
    if not token or token not in sessions:
        return None
    session = sessions[token]
    if datetime.now() > session["expire_at"]:
        del sessions[token]
        return None
    return session["username"]


class LoginRequest(BaseModel):
    username: str
    password: str


class ScriptAnalyzeRequest(BaseModel):
    script: str


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    return templates.TemplateResponse("index.html", {"request": request, "user": user})


@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    user = get_current_user(request)
    if user:
        return RedirectResponse(url="/", status_code=302)
    return templates.TemplateResponse("login.html", {"request": request})


@app.post("/api/login")
async def login(login_req: LoginRequest, response: JSONResponse):
    username = login_req.username.strip()
    password = login_req.password
    
    if username not in USERS:
        return JSONResponse(
            status_code=401,
            content={"success": False, "error": "用户名或密码错误"}
        )
    
    if not verify_password(password, USERS[username]["password_hash"]):
        return JSONResponse(
            status_code=401,
            content={"success": False, "error": "用户名或密码错误"}
        )
    
    token = create_session_token()
    sessions[token] = {
        "username": username,
        "expire_at": datetime.now() + SESSION_TOKEN_EXPIRE
    }
    
    response = JSONResponse(content={"success": True, "redirect": "/"})
    response.set_cookie(
        key="session_token",
        value=token,
        httponly=True,
        max_age=int(SESSION_TOKEN_EXPIRE.total_seconds()),
        samesite="lax"
    )
    return response


@app.post("/api/logout")
async def logout(request: Request, response: JSONResponse):
    token = request.cookies.get("session_token")
    if token and token in sessions:
        del sessions[token]
    
    response = JSONResponse(content={"success": True})
    response.delete_cookie("session_token")
    return response


@app.post("/api/analyze")
async def analyze_script(
    analyze_req: ScriptAnalyzeRequest,
    request: Request
):
    user = get_current_user(request)
    if not user:
        return JSONResponse(
            status_code=401,
            content={"success": False, "error": "请先登录"}
        )
    
    script = analyze_req.script.strip()
    if not script:
        return JSONResponse(
            status_code=400,
            content={"success": False, "error": "文案不能为空"}
        )
    
    scorer = ScriptScorer(script)
    scoring_result = scorer.analyze()
    
    ai_result = None
    analyzer = DeepSeekAnalyzer()
    
    if analyzer.is_configured():
        ai_result = analyzer.analyze_script(script, scoring_result)
    
    record_id = history_manager.save_record(
        script,
        scoring_result,
        ai_result
    )
    
    return JSONResponse(content={
        "success": True,
        "record_id": record_id,
        "scoring": scoring_result,
        "ai_analysis": ai_result
    })


@app.get("/api/history")
async def get_history(request: Request, limit: int = 20):
    user = get_current_user(request)
    if not user:
        return JSONResponse(
            status_code=401,
            content={"success": False, "error": "请先登录"}
        )
    
    history = history_manager.get_history(limit=limit)
    return JSONResponse(content={"success": True, "history": history})


@app.get("/api/history/{record_id}")
async def get_record(record_id: int, request: Request):
    user = get_current_user(request)
    if not user:
        return JSONResponse(
            status_code=401,
            content={"success": False, "error": "请先登录"}
        )
    
    record = history_manager.get_record(record_id)
    if not record:
        return JSONResponse(
            status_code=404,
            content={"success": False, "error": "记录不存在"}
        )
    
    return JSONResponse(content={"success": True, "record": record})


@app.get("/api/config/status")
async def config_status(request: Request):
    user = get_current_user(request)
    if not user:
        return JSONResponse(
            status_code=401,
            content={"success": False, "error": "请先登录"}
        )
    
    analyzer = DeepSeekAnalyzer()
    return JSONResponse(content={
        "success": True,
        "ai_enabled": analyzer.is_configured()
    })


@app.get("/api/user/info")
async def user_info(request: Request):
    user = get_current_user(request)
    if not user:
        return JSONResponse(
            status_code=401,
            content={"success": False, "error": "未登录"}
        )
    
    return JSONResponse(content={
        "success": True,
        "username": user
    })


@app.get("/favicon.svg")
async def favicon():
    from fastapi.responses import FileResponse
    return FileResponse("static/favicon.svg", media_type="image/svg+xml")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
