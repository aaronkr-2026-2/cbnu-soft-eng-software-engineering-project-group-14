# human_resource_management_system# Human Resource Management System (HRMS)

## What It Is
A role-based Human Resource Management System (HRMS) web application built with **FastAPI**, **Jinja2**, and **MongoDB Atlas**. It streamlines day-to-day HR workflows with dedicated portals for employees and administrators:

- **Employee Portal:** Daily attendance clock-in, leave request submission with live status badges (`Pending`, `Approved`, `Rejected`), and a 24-hour filtered notice board.
- **Admin Control Panel:** Employee onboarding, monthly salary calculation (`YYYY-MM`), 5-day attendance log tracking, leave approval/rejection, and PDF notice uploads.
- **Audit-Safe Notices:** Expired notices are hidden via timestamp filtering rather than permanently deleted, preserving historical records in MongoDB.
- **Tech Stack:** Python, FastAPI, Uvicorn, Jinja2, MongoDB Atlas, `smtplib` (OTP email delivery), `pytest`, and GitHub Actions CI.

## Live Link
- **Production (Render):** [https://human-resource-management-system-7mxg.onrender.com](https://human-resource-management-system-7mxg.onrender.com)
- **Repository:** [https://github.com/aaronkr-2026-2/cbnu-soft-eng-software-engineering-project-group-14](https://github.com/aaronkr-2026-2/cbnu-soft-eng-software-engineering-project-group-14)
- **Active Branch:** [fix/issue-3-attendance-and-notice-board](https://github.com/aaronkr-2026-2/cbnu-soft-eng-software-engineering-project-group-14/tree/fix/issue-3-attendance-and-notice-board)

> *Note:* Because the app runs on Render's free tier, the first load may take a moment to wake up. Outbound SMTP ports may also be restricted on Render's free tier, so migrating OTP delivery from `smtplib` to an HTTPS email API is tracked as a next step.

## How to Run (Local)

> **Quick Guide:** **Steps 1–3 are one-time setup** (do not repeat them unless `requirements.txt` changes or you are setting up a fresh machine). **Steps 4–5 are recurring commands** you run whenever starting the server or verifying changes.

### 1. Clone the Repository *(One-time)*
```bash
git clone https://github.com/aaronkr-2026-2/cbnu-soft-eng-software-engineering-project-group-14.git
cd cbnu-soft-eng-software-engineering-project-group-14
```

### 2. Set Up Virtual Environment & Install Dependencies *(One-time; re-run `pip install` only if `requirements.txt` updates)*
**Windows (`cmd.exe`):**
```cmd
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure Environment Variables *(One-time; do not commit `.env` to Git)*
Create a `.env` file in the project root:
```env
MONGODB_URI=your_mongodb_atlas_connection_string
# Add the SMTP / email variables used by email_utils.py
```

### 4. Start the Application *(Every session — activate `venv` first)*
```bash
uvicorn app:app --reload
```
Open `http://127.0.0.1:8000` in your browser.

### 5. Run Automated Tests *(Before pushing / whenever verifying changes — activate `venv` first)*
```bash
python -m pytest -v
```

## Team
This project was designed, developed, tested, and documented as a **solo project**:
This project was developed by Atikuzzaman Md.

Github: https://github.com/atikuzzamanemon
Email: atikuzzmanemon4@gmail.com

## License
This project is licensed under the **MIT License**. See the [`LICENSE`](LICENSE) file for full details.

## AI Use
AI assistance was used transparently throughout development for brainstorming architecture decisions, drafting documentation templates, writing smoke tests, debugging environment/deployment issues, and structuring presentation materials. Every significant milestone and AI collaboration is recorded in [`AI_LOG.md`](AI_LOG.md). All code, configurations, and final outputs were reviewed, tested, and verified by the author.
