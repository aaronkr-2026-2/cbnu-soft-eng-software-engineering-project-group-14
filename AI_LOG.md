# AI_LOG.md

Every time you update your project, please make a note of what you did in the `AI_LOG.md` file, according to the following template.

---

## [Milestone name] — [2026-09-17]
**Tool(s) used:** Gemini and ChatGPT
**What I asked for:** Assistance in generating documentation for a project component, specifically drafting clean Markdown formatting and outlining technical steps.
**What I kept as-is:** The initial structural outline and the foundational code snippets provided by the AI, which correctly matched the required syntax and formatting.
**What I changed or rejected, and why:** Refined and edited the generated explanatory text to better reflect the specific project context, and removed redundant wrapper text to keep the documentation concise and readable.
**Something the AI got wrong that I had to catch:** None

---
# AI Collaboration Log (AI_LOG.md) - [2026-10-08]

## 1. Tools and Prompts
* **Tools Used:** Gemini personal AI collaborator.
* **Key Prompts:** 
  * "How can I make initial user passwords default to their joining date in `database.py`?"
  * "How do I structure `SPRINT_01.md` to match my professor's agile homework requirements?"

## 2. What Was Retained or Changed
* **Retained:** The FastAPI routing and the Python logic separating the MongoDB query by email to allow flexible password/joining-date validation.
* **Changed:** Adjusted default role assignments to strictly enforce the Principle of Least Privilege (`role="employee"` by default).

## 3. Errors Caught
* **Issue:** FastAPI form handling threw a 422 error because `python-multipart` was missing when parsing HTML form inputs.
* **Resolution:** Installed `python-multipart` via pip in the terminal.

## 4. One Decision the Team Can Explain Without AI
* **Decision:** Using SHA-256 for password hashing alongside a clear joining-date fallback mechanism. 
* **Explanation:** Storing plain text passwords is a security risk. Hashing provides basic protection, while allowing the joining date as a temporary initial password solves the onboarding problem for brand-new employees before they set their custom passwords.


## HRMS Admin Dashboard & System Architecture — [2026-10-15]
**Tool(s) used:** Gemini
**What I asked for:** Assistance in building the FastAPI Admin Panel (employee registration, attendance-based salary multiplication, and leave request management), integrating Jinja2 templates, updating MongoDB functions, and structuring architecture files (`architecture.md`, `architecture.png`).
**What I kept as-is:** The foundational FastAPI route handlers, PyMongo database integration logic, and the structural layout of the Jinja2 `admin.html` dashboard.
**What I changed or rejected, and why:** Adapted form parameter names and password fallback criteria to align seamlessly with existing database authentication handlers (`verify_login`) and group repository guidelines.
**Something the AI got wrong that I had to catch:** Initially included shell-specific syntax for MongoDB Compass document entries that needed to be formatted into standard JSON for proper insertion.

##HRMS Attendance Filter, Notice Board & Git Branch Stabilization — [2026-12-10]
**Tool(s) used:** Gemini 
**What I asked for:** Assistance stabilizing the `fix/issue-3-attendance-and-notice-board` branch in Git, restoring working-tree files after an interrupted checkout/sync, and preparing the branch for Pull Request and deployment. 
**What I kept as-is:** The Git recovery commands (`git restore .` and `git status` verification) and branch workflow keeping `fix/issue-3-attendance-and-notice-board` aligned with `group/fix/issue-3-attendance-and-notice-board`. 
**What I changed or rejected, and why:** Kept local branch changes isolated on `fix/issue-3-attendance-and-notice-board` rather than performing extra local branch switches before opening the GitHub PR against `main`. 
**Something the AI got wrong that I had to catch:** None

**Render Deployment & OTP Email Delivery Investigation — [2026-12-10]**
**Tool(s) used:** Gemini 
**What I asked for:** Help switching the existing Render web service (`human_resource_management_system`) to `fix/issue-3-attendance-and-notice-board` and diagnosing why login reached the OTP step without delivering OTP emails to Gmail or the spam folder. 
**What I kept as-is:** Updating the Render service source branch to `fix/issue-3-attendance-and-notice-board`, checking MongoDB Atlas and Render logs, and planning a migration from `smtplib` to an HTTPS email API with a local SMTP fallback. 
**What I changed or rejected, and why:*** Rejected temporary demo bypasses as a final solution because the professor will evaluate live email delivery on Render. 
**Something the AI got wrong that I had to catch:** Initially suggested an assistant could directly browse the live `.onrender.com` URL and capture screenshots automatically, which had to be corrected since live app screenshots must be captured manually in the browser.
**5-Day Attendance Log Filter & 24-Hour Notice Board Auto-Expiration — [2026-12-10]**
**Tool(s) used:** Gemini 
**What I asked for:** Assistance implementing a 5-day rolling filter for employee attendance logs on the Admin dashboard and a 24-hour visibility window for uploaded PDF notices on the Employee portal. 
**What I kept as-is:** The Python `datetime` / `timedelta` cutoff logic in `database.py` and the Jinja2 conditional rendering in `employee.html` and `admin.html` so older logs and expired notices stay hidden from active views without deleting historical records. 
**What I changed or rejected, and why:** Rejected permanently deleting expired notices from MongoDB via a background cron job in favor of timestamp-based query filtering so audit records remain intact in the database. 
**Something the AI got wrong that I had to catch:** Initial timestamp comparison mixed naive local `datetime.now()` objects with UTC-formatted date strings, which had to be standardized to consistent date/UTC parsing so newly posted notices did not expire prematurely.
