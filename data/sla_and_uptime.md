# Service Level Agreement (SLA) and Uptime Guarantee

## Overview

This document outlines Example Platform's service level commitments, uptime guarantees, incident response procedures, and escalation processes for all subscription tiers.

---

## Uptime SLA by Plan

| Plan | Monthly Uptime SLA | Downtime Allowance/Month |
|------|-------------------|--------------------------|
| Free | No SLA (best effort) | N/A |
| Pro | 99.5% | ~3.6 hours |
| Enterprise | 99.9% | ~43 minutes |
| Enterprise+ | 99.95% | ~21 minutes |

**Uptime calculation:**
```
Uptime % = ((Total Minutes - Downtime Minutes) / Total Minutes) × 100
```

Scheduled maintenance windows are excluded from downtime calculations and are announced at least 72 hours in advance.

---

## Incident Response SLA

### Severity Levels

**SEV-1 (Critical)** — Platform is completely down or core functionality is unavailable for all users
- Detection to acknowledgment: **15 minutes**
- First update to customers: **30 minutes**
- Target resolution: **4 hours**
- Notification channel: Status page, email, Slack (Enterprise)

**SEV-2 (High)** — Significant degradation affecting majority of users, workaround unavailable
- Detection to acknowledgment: **30 minutes**
- First update: **1 hour**
- Target resolution: **8 hours**
- Notification channel: Status page, email

**SEV-3 (Medium)** — Partial degradation, some users affected, workaround available
- Detection to acknowledgment: **2 hours**
- First update: **4 hours**
- Target resolution: **24 hours**
- Notification channel: Status page

**SEV-4 (Low)** — Minor issues, cosmetic bugs, non-critical features affected
- Detection to acknowledgment: **1 business day**
- Target resolution: **5 business days**
- Notification channel: Status page update

---

## Service Credits

If we fail to meet SLA commitments, eligible customers receive service credits:

| Uptime Achieved | Credit (% of Monthly Fee) |
|----------------|--------------------------|
| 99.0% – 99.49% | 10% |
| 95.0% – 98.99% | 25% |
| < 95.0% | 50% |

**Claiming Credits:**
1. Submit a credit request within 30 days of the incident
2. Email sla-credits@example.com with your account email and incident dates
3. Credits are reviewed and applied within 10 business days
4. Credits appear as a deduction on the following month's invoice
5. Credits cannot exceed 50% of monthly fees and cannot be converted to cash

**Exclusions** (downtime not eligible for credits):
- Scheduled maintenance (announced 72+ hours in advance)
- Force majeure events (natural disasters, government actions)
- Issues caused by customer's own infrastructure or network
- Third-party provider outages beyond our control
- Free plan usage

---

## Monitoring and Alerting

### Status Page

Real-time platform status is available at: **https://status.example.com**

Subscribe to status updates to receive:
- Incident notifications via email or Slack
- Maintenance window announcements
- Post-incident report publications

### What We Monitor

- API availability and response times (checked every 60 seconds)
- Database read/write performance
- Authentication service (login, SSO, token validation)
- Data processing pipelines
- CDN and web application delivery
- Third-party integrations (Stripe, SendGrid, etc.)

### Our Infrastructure

Our platform runs on a multi-region, multi-cloud architecture:
- Primary: AWS us-east-1 with automatic failover to us-west-2
- EU region: AWS eu-west-1 (GDPR-compliant data residency)
- APAC region: AWS ap-southeast-1

All regions operate independently with cross-region data replication for Enterprise customers.

---

## Billing Dispute Resolution Timelines

When billing disputes arise due to service outages or SLA violations:

1. **Submit dispute**: Within 60 days of the disputed invoice date via billing@example.com
2. **Acknowledgment**: Within 2 business days
3. **Investigation**: 5–7 business days
4. **Resolution**: Credit issued or invoice adjusted within 10 business days

For Enterprise customers with active incidents affecting billing:
- Emergency billing review: Available during active SEV-1 incidents
- Dedicated account manager handles all billing escalations
- Average resolution time: 3 business days

---

## Planned Maintenance

### Maintenance Windows

Standard maintenance windows (all times UTC):
- **Weekly**: Sunday 02:00–04:00 UTC (low-traffic window)
- **Monthly patches**: First Sunday of each month, 01:00–05:00 UTC

### Advance Notice Requirements

| Change Type | Notice Period |
|-------------|---------------|
| Routine maintenance | 72 hours |
| Emergency security patches | ASAP (with immediate status page update) |
| Major infrastructure changes | 14 days |
| Deprecation of API versions | 90 days |

---

## Escalation Contacts

| Tier | Contact | Channel |
|------|---------|---------|
| All users | Status page | status.example.com |
| Pro | support@example.com | Email |
| Enterprise | Dedicated account manager | Email + Phone |
| Enterprise+ | 24/7 hotline: +1-800-555-0199 | Phone |

For active SEV-1 incidents affecting Enterprise accounts, your account manager will proactively reach out within 15 minutes of incident detection.

---

## Historical Uptime

| Month | Uptime | Incidents |
|-------|--------|-----------|
| Dec 2024 | 99.97% | 1 (SEV-3) |
| Nov 2024 | 99.95% | 0 |
| Oct 2024 | 99.91% | 1 (SEV-2) |
| Sep 2024 | 99.99% | 0 |

Full uptime history is published on our status page.
