import os
import random
from datetime import datetime, timedelta, timezone

from bson import ObjectId
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from passlib.context import CryptContext
from starlette.middleware.sessions import SessionMiddleware

from database import (
    add_employee,
    db,
    get_all_employees,
    get_pending_leaves,
    mark_attendance,
    submit_leave_request,
)
from email_utils import send_otp_email

# Password hashing configuration using bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str):
    return pwd_context.hash(password)


def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)


def get_last_5_days_attendance():
    cutoff = datetime.now() - timedelta(days=5)
    cutoff_date_str = cutoff.strftime("%Y-%m-%d")

    records = list(
        db.attendance.find({
            "$or": [
                {"timestamp": {"$gte": cutoff}},
                {"timestamp": {"$exists": False}, "date": {"$gte": cutoff_date_str}},
            ]
        }).sort("timestamp", -1)
    )
    return records


def get_active_24h_notices():
    now = datetime.now()
    cutoff_24h = now - timedelta(hours=24)

    all_notices = list(db.notices.find().sort("uploaded_at", -1))
    active_notices = []

    for notice in all_notices:
        expires_at = notice.get("expires_at")
        if isinstance(expires_at, datetime):
            if expires_at > now:
                active_notices.append(notice)
            continue

        created_at = notice.get("created_at")
        if isinstance(created_at, datetime):
            if created_at >= cutoff_24h:
                active_notices.append(notice)
            continue

        # Fallback for existing notices that only have string "uploaded_at" ("%Y-%m-%d %H:%M")
        uploaded_at_str = notice.get("uploaded_at")
        if isinstance(uploaded_at_str, str):
            try:
                uploaded_dt = datetime.strptime(uploaded_at_str, "%Y-%m-%d %H:%M")
                if uploaded_dt >= cutoff_24h:
                    active_notices.append(notice)
            except ValueError:
                pass

    return active_notices


app = FastAPI()

# Required so session middleware works properly
app.add_middleware(SessionMiddleware, secret_key="your-super-secret-key-change-me")

# Directory to store uploaded PDF notices
UPLOAD_DIR = "static/notices"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Mount static files and templates directory
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


# ==========================================
# 1. HOME / LOGIN PAGE ROUTE
# ==========================================
@app.get("/", response_class=HTMLResponse)
def login_page():
    return """
    <html>
        <head>
            <title>HRMS Login</title>
            <style>
                body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f4f7f6; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
                .card { background: white; padding: 40px; border-radius: 10px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); width: 350px; }
                h2 { text-align: center; color: #333; margin-bottom: 25px; }
                input { width: 100%; padding: 12px; margin: 10px 0; border: 1px solid #ddd; border-radius: 5px; box-sizing: border-box; }
                button { width: 100%; padding: 12px; background-color: #4f46e5; color: white; border: none; border-radius: 5px; cursor: pointer; font-size: 16px; font-weight: bold; }
                button:hover { background-color: #4338ca; }
            </style>
        </head>
        <body>
            <div class="card">
                <h2>HRMS Login</h2>
                <form action="/login" method="POST">
                    <input type="email" name="email" placeholder="Email Address" required>
                    <input type="password" name="password" placeholder="Password" required>
                    <button type="submit">Sign In</button>
                </form>
            </div>
        </body>
    </html>
    """


# ==========================================
# 2. HANDLE LOGIN SUBMISSION & SEND OTP
# ==========================================
@app.post("/login", response_class=HTMLResponse)
def login_user(request: Request, email: str = Form(...), password: str = Form(...)):
    user = db.employees.find_one({"email": email})

    # Verify user credentials
    if not user or not verify_password(password, user.get("password", "")):
        return """
        <div style="font-family:Arial; padding: 40px; text-align: center;">
            <h2 style="color: #dc2626;">❌ Invalid Email or Password</h2>
            <a href="/" style="color: #2563eb; text-decoration: none;">← Try Again</a>
        </div>
        """

    # Generate a 6-digit OTP and set expiration time (5 minutes)
    otp_code = str(random.randint(100000, 999999))
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=5)

    # Save OTP record in database
    db.otps.update_one(
        {"email": email},
        {"$set": {"otp": otp_code, "expires_at": expires_at}},
        upsert=True,
    )

    # Send OTP email
    send_otp_email(email, otp_code)
    return RedirectResponse(url=f"/verify-otp-page?email={email}", status_code=303)


# 2.1. OTP Verification Page Route
@app.get("/verify-otp-page", response_class=HTMLResponse)
def verify_otp_page(email: str):
    return f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>Verify OTP</title>
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, sans-serif; background-color: #f4f7f6; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }}
            .card {{ background: white; padding: 40px; border-radius: 10px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); width: 350px; text-align: center; }}
            input {{ width: 100%; padding: 12px; margin: 10px 0; border: 1px solid #ddd; border-radius: 5px; box-sizing: border-box; text-align: center; font-size: 18px; letter-spacing: 3px; }}
            button {{ width: 100%; padding: 12px; background-color: #4f46e5; color: white; border: none; border-radius: 5px; cursor: pointer; font-size: 16px; font-weight: bold; }}
            button:hover {{ background-color: #4338ca; }}
        </style>
    </head>
    <body>
        <div class="card">
            <h2>🔐 Enter Security OTP</h2>
            <p style="font-size: 14px; color: #666;">We've sent a 6-digit code to <b>{email}</b></p>
            <form action="/verify-otp-submit" method="POST">
                <input type="hidden" name="email" value="{email}">
                <input type="text" name="otp" placeholder="123456" maxlength="6" required>
                <button type="submit">Verify & Login</button>
            </form>
        </div>
    </body>
    </html>
    """


# 2.2. Verify OTP Submit Handler Route
@app.post("/verify-otp-submit")
def verify_otp_submit(request: Request, email: str = Form(...), otp: str = Form(...)):
    record = db.otps.find_one({"email": email})

    if not record or record.get("otp") != otp:
        return """
        <div style="font-family:Arial; padding: 40px; text-align: center;">
            <h2 style="color: #dc2626;">❌ Invalid or Expired OTP</h2>
            <a href="/" style="color: #2563eb; text-decoration: none;">← Back to Login</a>
        </div>
        """

    expires_at = record.get("expires_at")
    if isinstance(expires_at, str):
        expires_at = datetime.fromisoformat(expires_at)

    if expires_at is None:
        return """
        <div style="font-family:Arial; padding: 40px; text-align: center;">
            <h2 style="color: #dc2626;">❌ Invalid or Expired OTP</h2>
            <a href="/" style="color: #2563eb; text-decoration: none;">← Try Again</a>
        </div>
        """

    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    else:
        expires_at = expires_at.astimezone(timezone.utc)

    if datetime.now(timezone.utc) > expires_at:
        return """
        <div style="font-family:Arial; padding: 40px; text-align: center;">
            <h2 style="color: #dc2626;">❌ OTP has expired (Valid for 5 mins)</h2>
            <a href="/" style="color: #2563eb; text-decoration: none;">← Try Again</a>
        </div>
        """

    # Clear OTP and create user session upon successful verification
    db.otps.delete_one({"email": email})

    user = db.employees.find_one({"email": email})

    if user:
        role = user.get("role", "employee")
        name = f"{user.get('first_name', '')} {user.get('last_name', '')}"

        request.session["user"] = {
            "email": email,
            "name": name,
            "role": role,
            "first_name": user.get("first_name", ""),
            "last_name": user.get("last_name", ""),
        }

        if role == "admin":
            return RedirectResponse(
                url="/admin/dashboard?msg=login_success", status_code=303
            )
        else:
            return RedirectResponse(
                url="/employee/dashboard?msg=login_success", status_code=303
            )

    return RedirectResponse(url="/", status_code=303)


# ==========================================
# 3. LOGOUT ROUTE
# ==========================================
@app.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/", status_code=303)


# ==========================================
# 4. ADMIN DASHBOARD ROUTE
# ==========================================
@app.get("/admin/dashboard", response_class=HTMLResponse)
def admin_dashboard(request: Request):
    user = request.session.get("user")
    if not user or user.get("role") != "admin":
        return RedirectResponse(url="/", status_code=303)

    employees = get_all_employees()
    pending_leaves = get_pending_leaves()
    all_attendance = get_last_5_days_attendance()

    return templates.TemplateResponse(
        request,
        "admin.html",
        {
            "employees": employees,
            "pending_leaves": pending_leaves,
            "all_attendance": all_attendance,
        },
    )


# ==========================================
# 5. ADMIN ACTIONS & HANDLERS
# ==========================================
@app.post("/admin/add-employee", response_class=HTMLResponse)
def handle_add_employee(
    first_name: str = Form(...),
    last_name: str = Form(...),
    email: str = Form(...),
    department: str = Form(...),
    salary: float = Form(...),
):
    add_employee(first_name, last_name, email, department, salary)
    return RedirectResponse(url="/admin/dashboard?msg=employee_added", status_code=303)


@app.post("/admin/calculate-salary", response_class=HTMLResponse)
def handle_calculate_salary(email: str = Form(...), month_year: str = Form(...)):
    employee = db.employees.find_one({"email": email})
    if not employee:
        return """
            <div style="font-family:Arial; padding: 40px; text-align: center;">
                <h2 style="color: #dc2626;">❌ Employee Not Found</h2>
                <a href="/admin/dashboard" style="color: #2563eb; text-decoration: none;">← Back to Admin Dashboard</a>
            </div>
        """

    base_salary = float(employee.get("base_salary", employee.get("salary", 0)))
    attendance_count = db.attendance.count_documents({"email": email})
    total_salary = base_salary * attendance_count

    return f"""
        <div style="font-family:Arial; padding: 40px; text-align: center;">
            <h2 style="color: #16a34a;">💰 Salary Calculated Successfully!</h2>
            <p>Employee: <b>{employee.get("first_name")} {employee.get("last_name")}</b></p>
            <p>Stored Base Salary: <b>${base_salary}</b></p>
            <p>Total Attendance Days: <b>{attendance_count}</b></p>
            <p>Total Net Salary Computed: <b>${total_salary}</b></p>
            <a href="/admin/dashboard" style="color: #2563eb; text-decoration: none;">← Back to Admin Dashboard</a>
        </div>
    """


@app.post("/admin/leave-action", response_class=HTMLResponse)
def handle_leave_action(leave_id: str = Form(...), action: str = Form(...)):
    db.leaves.update_one({"_id": ObjectId(leave_id)}, {"$set": {"status": action}})
    return RedirectResponse(url="/admin/dashboard", status_code=303)


@app.post("/admin/upload-notice")
async def upload_notice(
    request: Request, title: str = Form(...), file: UploadFile = File(...)
):
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        buffer.write(await file.read())

    now = datetime.now()
    db.notices.insert_one(
        {
            "title": title,
            "filename": file.filename,
            "file_path": f"/static/notices/{file.filename}",
            "uploaded_at": now.strftime("%Y-%m-%d %H:%M"),
            "created_at": now,
            "expires_at": now + timedelta(hours=24),
        }
    )
    return RedirectResponse(url="/admin/dashboard?msg=pdf_uploaded", status_code=303)


@app.get("/notices/download/{filename}")
async def download_notice(filename: str):
    file_path = os.path.join(UPLOAD_DIR, filename)
    if os.path.exists(file_path):
        return FileResponse(
            file_path, media_type="application/octet-stream", filename=filename
        )
    raise HTTPException(status_code=404, detail="File not found")


# ==========================================
# 6. EMPLOYEE PORTAL & ACTIONS
# ==========================================
@app.get("/employee/dashboard", response_class=HTMLResponse)
async def employee_dashboard(request: Request):
    user = request.session.get("user")
    if not user:
        return RedirectResponse(url="/", status_code=303)

    user_email = user["email"]
    notices = get_active_24h_notices()
    my_attendance = list(
        db.attendance.find({"email": user_email}).sort("timestamp", -1)
    )
    my_leaves = list(db.leaves.find({"email": user_email}).sort("_id", -1))

    return templates.TemplateResponse(
        request,
        "employee.html",
        {
            "user": user,
            "notices": notices,
            "my_attendance": my_attendance,
            "my_leaves": my_leaves,
        },
    )


@app.post("/employee/clock-in")
async def employee_clock_in(request: Request):
    user = request.session.get("user")
    if not user:
        return RedirectResponse(url="/", status_code=303)

    mark_attendance(db, user["email"])
    return RedirectResponse(url="/employee/dashboard", status_code=303)


@app.post("/employee/request-leave")
async def request_leave(
    request: Request,
    start_date: str = Form(...),
    end_date: str = Form(...),
    reason: str = Form(...),
):
    user = request.session.get("user")
    if not user:
        return RedirectResponse(url="/", status_code=303)

    # Submit leave request with default status 'Pending'
    submit_leave_request(db, user["email"], start_date, end_date, reason)

    # Redirect back with success toast notification query parameter
    return RedirectResponse(url="/employee/dashboard?msg=leave_sent", status_code=303)