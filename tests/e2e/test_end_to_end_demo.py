"""
Real end-to-end Playwright browser test using local Google Chrome:
1. Starts live FastAPI backend (port 8000) + Static Demo server (port 4173) + Next.js Admin (port 3000).
2. Opens the Demo Website in real Chrome.
3. Opens Shadow DOM GODASE AI widget, verifies EN/MR/HI welcome messages.
4. Conducts conversational Project Consultation -> reviews 11-section Structured Brief.
5. Grants explicit consent and submits Lead -> verifies DB persistence receipt.
6. Opens Next.js Admin Dashboard, logs in, and inspects the newly submitted Lead & Conversation.
"""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import threading
import time

import httpx
import pytest
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
API_ROOT = ROOT / "apps" / "api"
DEMO_ROOT = ROOT / "apps" / "demo"
WIDGET_JS = ROOT / "apps" / "widget" / "dist" / "widget.js"
ADMIN_ROOT = ROOT / "apps" / "admin"


def _port_open(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(("127.0.0.1", port)) == 0


class DemoHandler(SimpleHTTPRequestHandler):
    def translate_path(self, path: str) -> str:
        clean = path.split("?", 1)[0].split("#", 1)[0]
        if clean in {"/widget.js", "/dist/widget.js"}:
            return str(WIDGET_JS)
        return super().translate_path(path)

    def log_message(self, format, *args):
        pass


@pytest.mark.e2e
def test_full_demo_widget_to_admin_e2e():
    assert WIDGET_JS.exists(), "Build apps/widget before running E2E tests"
    if _port_open(8000) or _port_open(4173) or _port_open(3000):
        pytest.skip("Ports 8000/4173/3000 already in use; stop existing servers before E2E run.")

    e2e_db = API_ROOT / "e2e_suite.db"
    if e2e_db.exists():
        e2e_db.unlink()

    env = os.environ.copy()
    env["DATABASE_URL"] = f"sqlite:///{e2e_db.as_posix()}"
    env["AI_PROVIDER"] = "local_grounded"
    env["CORS_ALLOWED_ORIGINS"] = "http://localhost:4173,http://127.0.0.1:4173,http://localhost:3000,http://127.0.0.1:3000"
    env["SEED_DEMO_RECORDS"] = "true"
    env["BOOTSTRAP_ADMIN_EMAIL"] = "admin@godaseconsultancy.dev"
    env["BOOTSTRAP_ADMIN_PASSWORD"] = "ChangeMe!DevOnly2026"

    # 1. Start FastAPI backend
    uvicorn_exe = API_ROOT / ".venv" / "Scripts" / "uvicorn.exe"
    api_proc = subprocess.Popen(
        [str(uvicorn_exe), "app.main:app", "--app-dir", str(API_ROOT), "--host", "127.0.0.1", "--port", "8000"],
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    # 2. Start Next.js Admin server
    next_cmd = "npm.cmd" if sys.platform.startswith("win") else "npm"
    admin_proc = subprocess.Popen(
        [next_cmd, "--workspace=@godase-ai/admin", "run", "start"],
        cwd=str(ROOT),
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    # 3. Start Static Demo Server on 4173
    handler = partial(DemoHandler, directory=str(DEMO_ROOT))
    httpd = ThreadingHTTPServer(("127.0.0.1", 4173), handler)
    http_thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    http_thread.start()

    try:
        # Wait for backend + admin readiness
        for _ in range(60):
            try:
                if httpx.get("http://127.0.0.1:8000/api/v1/health", timeout=1.0).status_code == 200:
                    if httpx.get("http://127.0.0.1:3000/admin/login", timeout=1.0).status_code == 200:
                        break
            except Exception:
                pass
            time.sleep(0.5)
        else:
            raise RuntimeError("Servers failed to become ready in 30s")

        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True)
            context = browser.new_context(viewport={"width": 1280, "height": 840})
            page = context.new_page()

            # Step 1: Open Demo Website & Launch Shadow DOM Widget
            page.goto("http://localhost:4173/", wait_until="networkidle")
            launcher = page.locator("godase-chat-widget").locator("button[aria-label*='GODASE AI']")
            launcher.wait_for(state="visible", timeout=10000)
            launcher.click()

            dialog = page.locator("godase-chat-widget").locator("section[role='dialog']")
            dialog.wait_for(state="visible", timeout=10000)
            dialog.get_by_text("Hello! Welcome to Godase Consultancy Services").wait_for(timeout=10000)

            # Switch language to Marathi & Hindi then back to English
            dialog.get_by_role("button", name="मराठी", exact=True).click()
            dialog.get_by_text("नमस्कार! Godase Consultancy Services").wait_for(timeout=5000)
            dialog.get_by_role("button", name="हिंदी", exact=True).click()
            dialog.get_by_text("नमस्ते! Godase Consultancy Services").wait_for(timeout=5000)
            dialog.get_by_role("button", name="EN", exact=True).click()

            # Step 2: Ask company/service question -> grounded response
            input_box = dialog.get_by_label("Message GODASE AI")
            input_box.fill("What services does Godase Consultancy offer in Sangola?")
            dialog.get_by_role("button", name="Send message").click()
            dialog.get_by_text("Sangola", exact=False).first.wait_for(timeout=10000)

            # Step 3: Conduct Project Consultation -> Generate Structured Brief
            input_box.fill("I want to develop software for my agricultural business in Sangola.")
            dialog.get_by_role("button", name="Send message").click()
            dialog.get_by_text("project details", exact=False).first.wait_for(timeout=10000)

            input_box.fill(
                "We use paper registers and Excel, causing mistakes. Need grading, packing, GST billing, and WhatsApp alerts for 15 staff within 2 months. Generate brief."
            )
            dialog.get_by_role("button", name="Send message").click()

            # Step 4: Review Structured Project Brief & Submit Consent-Verified Lead
            dialog.get_by_text("Structured Project Brief", exact=True).last.wait_for(timeout=10000)
            dialog.get_by_role("button", name="Confirm Brief & Submit Enquiry").click()

            dialog.get_by_label("Full Name").fill("Anil Deshmukh E2E")
            dialog.get_by_label("Phone Number").fill("+919850011223")
            dialog.get_by_label("Email Address").fill("anil.e2e@example.com")
            dialog.get_by_label("Business Category").fill("Agriculture / Pomegranate Export")
            dialog.get_by_label("Project Description").fill("Grading, packing, GST billing and WhatsApp portal")
            dialog.locator("input[type='checkbox']").check()
            dialog.get_by_role("button", name="Submit Enquiry").click()

            dialog.get_by_text("Enquiry Saved Successfully").wait_for(timeout=10000)

            # Trigger Human Support escalation from widget on Demo site
            dialog.get_by_role("button", name="Human Support").click()
            dialog.get_by_text("Escalation Logged").wait_for(timeout=10000)

            # Step 5: Open Admin Dashboard, Log In, and Inspect Lead + Conversation History
            page.goto("http://localhost:3000/admin/login", wait_until="networkidle")
            page.get_by_label("Admin Email").fill("admin@godaseconsultancy.dev")
            page.get_by_label("Password").fill("ChangeMe!DevOnly2026")
            page.get_by_role("button", name="Sign In to Admin Dashboard").click()

            page.get_by_role("heading", name="Executive Overview").wait_for(timeout=10000)
            page.get_by_role("link", name="Leads").click()
            page.get_by_role("heading", name="Lead Management").wait_for(timeout=10000)

            # Toggle demo filter since demo page sets data-demo="true"
            demo_toggle = page.get_by_label("Include Synthetic Demo Records")
            demo_toggle.check()
            page.get_by_text("Anil Deshmukh E2E").first.wait_for(timeout=10000)
            page.get_by_text("Anil Deshmukh E2E").first.click()
            page.get_by_text("Linked Conversation Transcript").wait_for(timeout=10000)

            # Step 6: Inspect Demo Escalation in Handoffs Queue using one-click Show Synthetic Demo Handoffs
            page.get_by_role("link", name="Handoffs").click()
            page.get_by_role("heading", name="Human Escalation Queue").wait_for(timeout=10000)
            page.get_by_role("button", name="Show Synthetic Demo Handoffs").click()
            page.get_by_text("Visitor requested human consultant follow-up from widget.").first.wait_for(timeout=10000)

            browser.close()
    finally:
        httpd.shutdown()
        for proc in (api_proc, admin_proc):
            if sys.platform.startswith("win"):
                subprocess.run(
                    ["taskkill", "/PID", str(proc.pid), "/T", "/F"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            else:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()
        if e2e_db.exists():
            try:
                e2e_db.unlink()
            except OSError:
                pass
