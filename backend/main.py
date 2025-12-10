from fastapi import FastAPI, Request, HTTPException, Response, status, Depends, Cookie
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from models import ContactForm
from utils import sanitize_text, looks_like_spam, RateLimiter, generate_csrf_token
from storage import append_log, persist_message
from typing import Optional
import os

app = FastAPI(title="Local Business API", docs_url="/docs")

# CORS - allow your frontend origin (adjust in production)
FRONTEND_ORIGIN = "https://your-frontend.vercel.app"  # your actual Vercel URL
app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_ORIGIN],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# instantiate limiter (5 requests per 10 minutes)
limiter = RateLimiter(count=5, window=600)

@app.get("/api/csrf-token")
async def csrf_token(response: Response):
    """
    Returns a CSRF token and sets it as a cookie (double-submit cookie).
    The client should read it (JS can) and send it in the X-CSRF-Token header on POST.
    """
    token = generate_csrf_token()
    # cookie attributes: HttpOnly=False so JS can read for double submit; secure=True in prod
    response.set_cookie("csrf_token", token, httponly=False, samesite="lax", secure=False, max_age=3600)
    return {"csrf_token": token}

def get_client_ip(request: Request) -> str:
    # Simple method - in production trust X-Forwarded-For behind a proxy
    xff = request.headers.get("x-forwarded-for")
    if xff:
        return xff.split(",")[0].strip()
    return request.client.host

@app.post("/api/contact")
async def contact(form: ContactForm, request: Request, csrf_cookie: Optional[str] = Cookie(None)):
    ip = get_client_ip(request)

    # rate limiting
    if not limiter.hit(ip):
        raise HTTPException(status_code=429, detail="Too many requests from this IP. Please try later.")

    # CSRF double-submit check: header must match cookie
    header_token = request.headers.get("x-csrf-token")
    if not header_token or not csrf_cookie or header_token != csrf_cookie:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="CSRF token missing or invalid")

    # Sanitization
    name = sanitize_text(form.name)
    phone = sanitize_text(form.phone)
    message = sanitize_text(form.message)

    # Spam filter
    if looks_like_spam(message):
        raise HTTPException(status_code=400, detail="Message appears to be spam or empty")

    # Log and persist
    entry = {"ip": ip, "name": name, "phone": phone, "message": message}
    try:
        append_log(entry)
        persist_message(entry)
    except Exception as e:
        # do not reveal internals; still return success if desired — but here we report failure
        raise HTTPException(status_code=500, detail="Server error saving message")

    return JSONResponse({"ok": True, "message": "Contact received. We'll get back to you."})
