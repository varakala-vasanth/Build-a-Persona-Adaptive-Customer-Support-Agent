"""
Script to generate the password_reset_guide.pdf knowledge base document.
Run once: python generate_pdf.py
"""
from fpdf import FPDF


class SupportPDF(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 13)
        self.set_fill_color(30, 90, 180)
        self.set_text_color(255, 255, 255)
        self.set_xy(10, 8)
        self.cell(190, 10, "Example Platform - Support Documentation", fill=True)
        self.set_text_color(0, 0, 0)
        self.ln(18)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(130, 130, 130)
        self.cell(0, 10, f"Page {self.page_no()} | Example Platform Support Docs", align="C")

    def h1(self, title):
        self.set_font("Helvetica", "B", 18)
        self.set_text_color(20, 60, 150)
        self.cell(0, 12, title, align="C")
        self.ln(14)
        self.set_text_color(0, 0, 0)

    def h2(self, title):
        self.ln(2)
        self.set_font("Helvetica", "B", 12)
        self.set_fill_color(235, 241, 255)
        self.set_text_color(20, 60, 150)
        self.set_x(10)
        self.cell(190, 9, "  " + title, fill=True)
        self.ln(12)
        self.set_text_color(0, 0, 0)

    def h3(self, title):
        self.ln(1)
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(40, 40, 40)
        self.set_x(10)
        self.cell(190, 7, title)
        self.ln(8)
        self.set_text_color(0, 0, 0)

    def para(self, text):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(60, 60, 60)
        self.set_x(10)
        self.multi_cell(190, 6, text)
        self.ln(3)
        self.set_text_color(0, 0, 0)

    def step(self, n, text):
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(30, 90, 180)
        self.set_x(10)
        self.cell(12, 6, f"{n}.")
        self.set_font("Helvetica", "", 10)
        self.set_text_color(60, 60, 60)
        self.set_x(22)
        self.multi_cell(178, 6, text)
        self.set_text_color(0, 0, 0)

    def bullet(self, text):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(60, 60, 60)
        self.set_x(14)
        self.cell(8, 6, "-")
        self.set_x(22)
        self.multi_cell(178, 6, text)
        self.set_text_color(0, 0, 0)

    def note(self, text):
        self.ln(2)
        self.set_fill_color(255, 248, 220)
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(140, 90, 0)
        self.set_x(10)
        self.multi_cell(190, 6, "NOTE: " + text, fill=True)
        self.ln(4)
        self.set_text_color(0, 0, 0)


def generate_pdf(output_path="data/password_reset_guide.pdf"):
    pdf = SupportPDF()
    pdf.set_margins(10, 25, 10)
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    # ── Title ──────────────────────────────────────────────────────────────────
    pdf.h1("Password Reset and Account Recovery Guide")
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(120, 120, 120)
    pdf.cell(0, 5, "Version 4.1  |  January 2025  |  Example Platform Support", align="C")
    pdf.ln(10)
    pdf.set_text_color(0, 0, 0)

    # ── Section 1 ─────────────────────────────────────────────────────────────
    pdf.h2("1. Overview")
    pdf.para(
        "This guide provides complete step-by-step instructions for resetting your password, "
        "recovering access to a locked account, resetting Two-Factor Authentication (2FA), "
        "and handling SSO-related login failures. Follow the section that matches your situation."
    )

    # ── Section 2 ─────────────────────────────────────────────────────────────
    pdf.h2("2. Standard Password Reset (Email and Password Accounts)")
    pdf.h3("When to use this section:")
    pdf.para(
        "Use this process if you log in using your email address and a password "
        "(not Google, GitHub, or corporate SSO)."
    )
    pdf.h3("Step-by-Step Reset Process:")
    pdf.step(1, "Navigate to https://app.example.com/login in your web browser.")
    pdf.step(2, "Click the 'Forgot Password?' link below the password input field.")
    pdf.step(3, "Enter the email address on your account and click 'Send Reset Link'.")
    pdf.step(4, "Check your inbox for a message from noreply@example.com: 'Reset Your Password'.")
    pdf.step(5, "If not in your inbox, check Spam, Junk, or Promotions. Arrives within 2 minutes.")
    pdf.step(6, "Click the 'Reset Password' button in the email. The link is valid for 60 minutes.")
    pdf.step(7, "Enter your new password meeting these requirements:")
    pdf.bullet("Minimum 12 characters in length")
    pdf.bullet("At least one uppercase letter (A-Z)")
    pdf.bullet("At least one lowercase letter (a-z)")
    pdf.bullet("At least one number (0-9)")
    pdf.bullet("At least one special character (!@#$%^&*)")
    pdf.bullet("Cannot be the same as your last 10 passwords")
    pdf.step(8, "Confirm the new password by entering it again in the confirmation field.")
    pdf.step(9, "Click 'Save New Password'. You will be automatically logged in.")
    pdf.step(10, "All other active sessions are logged out for security. Re-login on other devices.")
    pdf.note("If you do not receive the reset email within 5 minutes, contact support@example.com.")

    # ── Section 3 ─────────────────────────────────────────────────────────────
    pdf.h2("3. Account Locked Due to Failed Login Attempts")
    pdf.para(
        "Accounts are automatically locked after 10 consecutive failed login attempts "
        "as a security measure to prevent brute-force attacks."
    )
    pdf.h3("Automatic Unlock:")
    pdf.para(
        "Locked accounts automatically unlock after 30 minutes. You do not need to contact support "
        "if you can wait. After the lock expires, you may attempt login again."
    )
    pdf.h3("Immediate Unlock (Contact Support):")
    pdf.para("To unlock your account immediately, contact our support team:")
    pdf.bullet("Email: support@example.com - Subject: 'Urgent - Account Locked'")
    pdf.bullet("Include: Your account email address")
    pdf.bullet("Include: The name on the billing card on file (for identity verification)")
    pdf.bullet("Enterprise accounts: Call +1-800-555-0198 for immediate phone support")
    pdf.para("Average response time: 15 minutes (Pro), 5 minutes (Enterprise).")

    # ── Section 4 ─────────────────────────────────────────────────────────────
    pdf.add_page()
    pdf.h2("4. Two-Factor Authentication (2FA) Reset")
    pdf.h3("Scenario A: You have your backup codes")
    pdf.para(
        "When you first set up 2FA, you were provided with 8 one-time backup codes. "
        "If you saved them, use one now:"
    )
    pdf.step(1, "On the 2FA verification screen, click 'Use a backup code'.")
    pdf.step(2, "Enter one of your saved backup codes. Each code can only be used once.")
    pdf.step(3, "You will be logged in. Go immediately to Profile Settings > Security.")
    pdf.step(4, "Disable your current 2FA and re-enroll with your new device.")
    pdf.step(5, "Save the new set of backup codes in a secure location.")
    pdf.ln(4)
    pdf.h3("Scenario B: You do NOT have backup codes")
    pdf.para(
        "If you lost your 2FA device and do not have backup codes, account recovery requires "
        "identity verification by our support team."
    )
    pdf.step(1, "Email security@example.com with subject: '2FA Recovery Request'.")
    pdf.step(2, "In your email, include:")
    pdf.bullet("Your account email address")
    pdf.bullet("Your full name as registered on the account")
    pdf.bullet("The last 4 digits of the credit/debit card on your billing account")
    pdf.bullet("The date you created your account (approximate is fine)")
    pdf.bullet("Your organization name (if on an Enterprise plan)")
    pdf.step(3, "Our security team will verify your identity. Processing time: 1 business day.")
    pdf.step(4, "Once verified, we will disable 2FA on your account and send confirmation.")
    pdf.step(5, "Log in with email and password only, then immediately re-enroll in 2FA.")
    pdf.note("Enterprise customers: Your Admin can disable 2FA for your account from Team Settings.")

    # ── Section 5 ─────────────────────────────────────────────────────────────
    pdf.h2("5. SSO (Single Sign-On) Login Issues")
    pdf.para(
        "If your organization uses SSO (Okta, Azure AD, Google Workspace, etc.), "
        "your password is managed by your identity provider - NOT by Example Platform. "
        "You cannot reset your password through our platform."
    )
    pdf.h3("Error: SAML assertion validation failed")
    pdf.para(
        "This means the SAML certificate or configuration is mismatched. "
        "Contact your IT administrator to verify the SAML metadata is up to date. "
        "They can re-download fresh metadata from Settings > Organization > Single Sign-On."
    )
    pdf.h3("Error: User not found in organization")
    pdf.para(
        "Your SSO email address does not match any account in this organization. "
        "Contact your IT admin or organization Owner to provision your account."
    )
    pdf.h3("Error: SSO session expired, please re-authenticate")
    pdf.para(
        "Close your browser completely and reopen. Navigate to the login page and click "
        "'Sign in with SSO'. If persistent, clear browser cookies for your IdP domain."
    )

    # ── Section 6 ─────────────────────────────────────────────────────────────
    pdf.h2("6. Password Security Best Practices")
    pdf.bullet("Use a unique password that you do not use on any other website.")
    pdf.bullet("Use a password manager (1Password, Bitwarden, Dashlane) for secure storage.")
    pdf.bullet("Enable Two-Factor Authentication (2FA) - the most effective security measure.")
    pdf.bullet("Never share your password with colleagues - use team roles and permissions instead.")
    pdf.bullet("Change your password immediately if you suspect it has been compromised.")
    pdf.bullet("We will NEVER ask for your password via email or phone. Beware of phishing.")
    pdf.bullet("Check haveibeenpwned.com periodically to monitor data breach exposure.")
    pdf.ln(4)

    # ── Section 7 ─────────────────────────────────────────────────────────────
    pdf.h2("7. Contact Support")
    pdf.para(
        "If you are still unable to access your account after following this guide, "
        "our support team is here to help. Please include your account email, organization name, "
        "and a description of the issue in all support requests."
    )
    pdf.h3("Support Contacts:")
    pdf.bullet("General support: support@example.com (Pro: 48h SLA, Enterprise: same-day)")
    pdf.bullet("Security issues (2FA, compromise): security@example.com")
    pdf.bullet("Enterprise emergency hotline: +1-800-555-0198 (24/7)")
    pdf.bullet("Live chat: Available in-app for Pro and Enterprise customers")

    pdf.output(output_path)
    print(f"PDF generated successfully: {output_path}")


if __name__ == "__main__":
    generate_pdf()
