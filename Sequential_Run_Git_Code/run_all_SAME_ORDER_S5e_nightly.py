import os
import subprocess
import sys
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import glob
import argparse

# ==============================
# SMTP CONFIG
# ==============================

SMTP_SERVER = "mail.medtronic.com"   # e.g. "smtp.office365.com" or internal relay
SMTP_PORT = 25                         # 25 (no TLS) or 587 (TLS)
SMTP_USER = None                       # e.g. "svc-systems-testpc@medtronic.com" or None if no auth
SMTP_PASS = None                       # password or None if no auth
SMTP_USE_TLS = False                   # True if your server supports STARTTLS, else False
MAIL_FROM   = "svc-systems-testpc@medtronic.com"   # From address

# ==============================
# ARGUMENT PARSING
# ==============================

parser = argparse.ArgumentParser()
parser.add_argument("--device", required=True)
parser.add_argument("--third_party")
parser.add_argument("--connectivity_device")
parser.add_argument("--report")
parser.add_argument("--tablet")

args = parser.parse_args()

DEVICE = args.device
THIRD_PARTY = args.third_party
CONNECTIVITY = args.connectivity_device
REPORT = args.report
TABLET = args.tablet

print(f"\n===== INPUT PARAMETERS =====")
print(f"Selected device: {DEVICE}")
print(f"Third Party: {THIRD_PARTY}")
print(f"Connectivity: {CONNECTIVITY}")
print(f"Report: {REPORT}")
print(f"Selected Tablet is : {TABLET}")
print(f"============================\n")

# ==============================
# EMAIL FUNCTION
# ==============================
def send_email_with_outlook(subject, body, attachment_path, receiver_email_list):

    try:
        # Clean recipient list: remove empty and whitespace-only entries
        cleaned_recipients = [e.strip() for e in receiver_email_list if e and e.strip()]

        print("Raw receiver_email_list:", receiver_email_list)
        print("Cleaned receiver_email_list:", cleaned_recipients)

        if not cleaned_recipients:
            print("ERROR: No valid recipient email addresses after cleaning.")
            return

        if not SMTP_SERVER:
            print("ERROR: SMTP_SERVER is not configured.")
            return

        # Build email
        msg = MIMEMultipart()
        msg["From"] = MAIL_FROM
        # RFC style: comma-separated, not semicolon
        msg["To"] = ", ".join(cleaned_recipients)
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))

        # Attachment (optional)
        if attachment_path:
            
            # If multiple files
            if isinstance(attachment_path, list):
                for file in attachment_path:
                    if os.path.exists(file):
                        with open(file, "rb") as f:
                            part = MIMEBase("application", "octet-stream")
                            part.set_payload(f.read())

                        encoders.encode_base64(part)
                        part.add_header(
                            "Content-Disposition",
                            f'attachment; filename="{os.path.basename(file)}"',
                        )
                        msg.attach(part)
                    else:
                        print(f"WARNING: attachment not found: {file}")

            # If single file
            else:
                if os.path.exists(attachment_path):
                    with open(attachment_path, "rb") as f:
                        part = MIMEBase("application", "octet-stream")
                        part.set_payload(f.read())

                    encoders.encode_base64(part)
                    part.add_header(
                        "Content-Disposition",
                        f'attachment; filename="{os.path.basename(attachment_path)}"',
                    )
                    msg.attach(part)
                else:
                    print(f"WARNING: attachment not found: {attachment_path}")

        # Connect to SMTP
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.ehlo()

            # STARTTLS only if enabled AND supported by server
            if SMTP_USE_TLS:
                if server.has_extn("starttls"):
                    server.starttls()
                    server.ehlo()
                else:
                    print("WARNING: SMTP_USE_TLS=True but server doesn't support STARTTLS. Continuing without TLS.")

            # Login only if credentials provided
            if SMTP_USER and SMTP_PASS:
                server.login(SMTP_USER, SMTP_PASS)

            # IMPORTANT: pass cleaned_recipients explicitly, don't rely only on headers
            server.send_message(msg, from_addr=MAIL_FROM, to_addrs=cleaned_recipients)

        print(f"Email sent to {', '.join(cleaned_recipients)} with attachment:\n{attachment_path}")

    except Exception as e:
        print(f"Failed to send email via SMTP: {e}")        
        
        

# -------------------------------------------------
# CONFIG
# -------------------------------------------------

REPO_ROOT = os.path.dirname(os.path.abspath(__file__))

print(f"REPO ROOT Path is :{REPO_ROOT}")

# LIST ONLY THE PYTHON FILES TO RUN
THIRD_PARTY_SCRIPTS = [
    "Samsung_S5e_Tablet_Automation/scripts/Playstore/Playstore_Automation.py",
    "Samsung_S5e_Tablet_Automation/scripts/Hub/Hub_Automation.py",
    "Samsung_S5e_Tablet_Automation/scripts/CP_Protocol/Table3_ListofTablets_compatibletherapyapps.py",
    "Samsung_S5e_Tablet_Automation/scripts/CP_Protocol/Table2_TestEquip_Therapyapp.py",
    "Samsung_S5e_Tablet_Automation/scripts/CP_Protocol/Table1_Autofill_App_Versions.py",
    "Samsung_S5e_Tablet_Automation/ThirdPartyAppsOpen_S5e.py"    
]

SCRIPTS_REQUIRING_DEVICE = [
    "Connectivity test/main.py"
]

CONNECTIVITY_SCRIPTS = [
    "Connectivity test/main.py"
]

REPORT_SCRIPTS = [
    "TestAutomationReporting/generate_report.py"
]

# ==============================
# BUILD EXECUTION LIST
# ==============================

PYTHON_FILES_TO_RUN = []

if THIRD_PARTY == "VersionPull":
    print("Running THIRD PARTY APPS...")
    PYTHON_FILES_TO_RUN.extend(THIRD_PARTY_SCRIPTS)

if CONNECTIVITY and CONNECTIVITY != "None":
    print("Running CONNECTIVITY TEST...")
    PYTHON_FILES_TO_RUN.extend(CONNECTIVITY_SCRIPTS)

if REPORT == "YES":
    print("Running REPORT GENERATION...")
    PYTHON_FILES_TO_RUN.extend(REPORT_SCRIPTS)
    
# Remove duplicates (important)
PYTHON_FILES_TO_RUN = list(dict.fromkeys(PYTHON_FILES_TO_RUN))

if not PYTHON_FILES_TO_RUN:
    print("No scripts selected. Exiting.")
    sys.exit(0)


receiver_email_list = ["tirumala.manda@medtronic.com","rajesh.janga@medtronic.com","venkatesh.kadiri@medtronic.com","venkata.siva.prasad.bhagavatula@medtronic.com","irfan.mohammed2@medtronic.com","aryan.n@medtronic.com"]

# -------------------------------------------------
# EXECUTION
# -------------------------------------------------

REPO_ROOT = os.path.dirname(os.path.abspath(__file__))

passed = []
failed = []
skipped = []

print("\n===== EXECUTION START =====")

for rel_path in PYTHON_FILES_TO_RUN:
    script_path = os.path.join(REPO_ROOT, rel_path)

    print("\n==============================")
    print(f"Running: {rel_path}")
    print("==============================")

    if not os.path.exists(script_path):
        print(f" FILE NOT FOUND: {script_path}")
        failed.append(f"{rel_path} (NOT FOUND)")
        continue

    try:
        cmd = [sys.executable, "-u", script_path]
        if rel_path in SCRIPTS_REQUIRING_DEVICE:
           print(f"Passing device: {DEVICE}")           
           cmd.extend(["--device", DEVICE]) 
           print(f"Passing tablet: {TABLET}")           
           cmd.extend(["--tablet", TABLET])             
           
        subprocess.run(cmd, check=True)     
        passed.append(rel_path)

    except subprocess.CalledProcessError as e:
        if e.returncode == 2:
            print(f"SKIPPED: {rel_path} (No connectivity)")
            skipped.append(rel_path)
        else:
            print(f"FAILED: {rel_path}")
            failed.append(rel_path)
# -------------------------------------------------
# SUMMARY EMAIL
# -------------------------------------------------

status = "SUCCESS" 

if failed:
    status = "FAILED"
elif skipped and passed:
    status = "SUCCESS (WITH SKIPS)"
elif skipped and not passed:
    status = "SKIPPED"

subject = f"BUILD {status} – NMPH OS Patch Automation Nightly Build Summary for S5e"

body = f"""Hello,

Please find the release notes of Nightly Build of NMPH OS PATCH Automation for S5e.

Build Status: {status}

Total Scripts Configured : {len(PYTHON_FILES_TO_RUN)}
Passed                  : {len(passed)}
Failed                  : {len(failed)}
Skipped                 : {len(skipped)}

Passed Scripts:
{chr(10).join(passed) if passed else "None"}

Failed Scripts:
{chr(10).join(failed) if failed else "None"}

Skipped Scripts:
{chr(10).join(skipped) if skipped else "None"}


Best regards,
NMPH Build Team"""


print(body)

# Send email using your existing SMTP helper
# send_email_with_outlook(
    # subject=subject,
    # body=body,
    # attachment_path="C:/Users/SVC-Systems-TestPC/ThirdPartyHTMLReport/",
    # receiver_email_list=receiver_email_list
# )


# -----------------------------------------------------------------------
# Sending Report ZIP FILE from the path and protocol document from path
# -----------------------------------------------------------------------

folder_path = r"C:\Users\SVC-Systems-TestPC\ThirdPartyHTMLReport"
protocol_file = r"C:\Users\SVC-Systems-TestPC\OneDrive - Medtronic PLC\Protocol\NDHF1500-221664_CP_Latest_Protocol.docx"

zip_files = glob.glob(os.path.join(folder_path, "*.zip"))
latest_zip = max(zip_files, key=os.path.getctime) if zip_files else None

attachments = []

if latest_zip:
    attachments.append(latest_zip)
    
if os.path.exists(protocol_file):
    attachments.append(protocol_file)

send_email_with_outlook(
        subject=subject,
        body=body,
        attachment_path=attachments,
        receiver_email_list=receiver_email_list)

# -------------------------------------------------
# CI RESULT
# -------------------------------------------------

if failed:
    print("\n BUILD FAILED")
    sys.exit(1)
else:    
    print("\n BUILD SUCCESS")
    sys.exit(0)
