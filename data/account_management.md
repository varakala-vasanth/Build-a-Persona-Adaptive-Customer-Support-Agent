# Account Management Guide

## Overview

This guide covers all account-level management features including profile settings, team management, two-factor authentication, Single Sign-On (SSO), and organizational controls.

---

## Profile Settings

### Updating Your Profile

To update your personal information:
1. Click your avatar in the top-right corner of the dashboard
2. Select **Profile Settings**
3. Edit your display name, job title, or timezone
4. Click **Save Changes**

### Changing Your Email Address

Changing your primary account email requires verification:
1. Go to **Profile Settings > Email**
2. Enter your new email address and click **Send Verification**
3. Check your new email inbox for a verification link (valid for 24 hours)
4. Click the link to confirm the change
5. Your old email will receive a security notification

**Note**: If you use Google or GitHub SSO, your email is managed by your SSO provider and cannot be changed directly in our platform.

---

## Team Management

### Inviting Team Members

**Admin or Owner role required.**

1. Navigate to **Settings > Team Members**
2. Click **Invite Member**
3. Enter the email address and select a role:
   - **Owner**: Full access, can delete organization
   - **Admin**: Manage members, billing, and settings
   - **Developer**: Full API and data access, no billing access
   - **Viewer**: Read-only access to dashboards and reports
4. Click **Send Invitation**
5. The invitation expires after 72 hours. Resend if needed.

### Removing Team Members

1. Go to **Settings > Team Members**
2. Find the member and click the **⋮** menu
3. Select **Remove Member**
4. Confirm the removal
5. The member's access is revoked immediately. Their data contributions remain.

### Transferring Ownership

Only the current Owner can transfer ownership:
1. Go to **Settings > Team Members**
2. Find the target member and select **Transfer Ownership**
3. Confirm by entering your password
4. The previous Owner becomes an Admin automatically

---

## Two-Factor Authentication (2FA)

### Enabling 2FA

We strongly recommend enabling 2FA to protect your account:
1. Go to **Profile Settings > Security**
2. Click **Enable Two-Factor Authentication**
3. Choose your 2FA method:
   - **Authenticator App** (recommended): Google Authenticator, Authy, 1Password
   - **SMS**: Text message to your verified phone number
4. For Authenticator App: Scan the QR code, then enter the 6-digit code to confirm
5. Save your **backup codes** in a secure location — these are one-time codes for account recovery if you lose your device

### Disabling 2FA

1. Go to **Profile Settings > Security**
2. Click **Disable 2FA**
3. Enter your current 2FA code to confirm

**Security Note**: Enterprise organizations can enforce mandatory 2FA for all members via **Settings > Organization > Security Policies**.

### Lost 2FA Device

If you've lost access to your 2FA device:
1. On the login screen, click **"Use a backup code"**
2. Enter one of your saved backup codes
3. After logging in, immediately reset your 2FA with a new device

If you have no backup codes, contact support@example.com with:
- Account email
- Last 4 digits of the billing card on file
- Government-issued ID for enterprise accounts

---

## Single Sign-On (SSO)

*Available on Enterprise plans only.*

### Supported SSO Providers
- Okta
- Azure Active Directory (Microsoft Entra ID)
- Google Workspace
- OneLogin
- Custom SAML 2.0 providers

### Setting Up SAML SSO

1. Go to **Settings > Organization > Single Sign-On**
2. Click **Configure SSO**
3. Download the **Service Provider Metadata XML** and upload it to your identity provider
4. Copy the **Identity Provider SSO URL**, **Entity ID**, and **X.509 Certificate** from your IdP
5. Paste them into the corresponding fields in our SSO configuration form
6. Test the connection using **"Test SSO Login"**
7. Enable **Enforce SSO** to require all organization members to authenticate via SSO

### SCIM Provisioning

Enable SCIM 2.0 to automatically sync users from your identity provider:
1. Go to **Settings > Organization > SCIM Provisioning**
2. Generate a SCIM API token
3. Configure your IdP with:
   - SCIM Base URL: `https://api.example.com/scim/v2`
   - Authentication Token: (your generated token)
4. Test sync and verify users appear in your organization

---

## Organization Settings

### Workspace Management

- **Rename Workspace**: Settings > Organization > Workspace Name
- **Custom Domain**: Enterprise plan — set a branded login URL (e.g., `company.example.com`)
- **Logo & Branding**: Upload your company logo (PNG, max 2MB) for the dashboard header

### Audit Logs

*Enterprise plan only.*

Audit logs track all security-relevant actions:
- Member additions and removals
- Permission changes
- SSO configuration changes
- API key creation and revocation
- Billing changes

Access at **Settings > Organization > Audit Logs**. Export as CSV for compliance reviews.

### Data Residency

Enterprise customers can select their preferred data residency region:
- **United States** (default): `us-east-1`
- **European Union**: `eu-west-1`
- **Asia Pacific**: `ap-southeast-1`

Data residency is configured during initial Enterprise onboarding and cannot be changed post-setup without data migration assistance.

---

## Deleting Your Account

**Warning: Account deletion is permanent and cannot be undone.**

Individual accounts (no active subscription):
1. Go to **Profile Settings > Danger Zone**
2. Click **Delete Account**
3. Type your email address to confirm
4. All your data is permanently deleted within 30 days

Organization accounts:
1. Cancel your subscription first (Settings > Billing > Cancel)
2. Wait for the billing period to end
3. Then proceed with deletion under **Settings > Organization > Danger Zone**

To request expedited data deletion for GDPR compliance, email privacy@example.com.
