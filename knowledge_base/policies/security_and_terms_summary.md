---
title: Security Practices & Master Terms Summary
category: policies
source_url: https://www.godaseconsultancy.com/security-policy
verification_status: verified
last_verified: 2026-12-20
---

# Security & Terms Highlights

## Security Practices (`/security-policy`)
- **Transport & Browser Security:** All web and API traffic uses HTTPS (TLS 1.2+), HSTS, and strict Content Security Policy (CSP). Passwords, tokens, and personal details are never placed in URLs.
- **Abuse Protection:** Public forms use Cloudflare Turnstile, honeypot checks, and IP-based rate limiting.
- **Admin Access & Secrets:** Production secrets are managed via secure secret vaults; admin access requires multi-factor authentication (passphrase + OTP/authenticator) and device-bound sessions with automatic 30-minute idle timeout.
- **Vulnerability Disclosure:** Security researchers can report issues to `security@godaseconsultancy.com`. GCS aims to acknowledge reports within **5 business days** under its good-faith safe harbour policy.

## Terms Highlights (`/terms`)
- **Governing Law & Jurisdiction:** Governed by the laws of India (jurisdiction: Pune, Maharashtra, India).
- **IP Sovereignty:** Custom client engagements transfer 100% source code ownership to the client, separate from GCS's proprietary GoOnlineUp™ SaaS platform.
