# Sitcom Vault Daily — OAuth Token Expiration Diagnostic & Resolution Report

**Date:** November 14, 2026  
**Channel:** Sitcom Vault Daily (`@sitcomvaultdaily`)  
**Target Clip:** `[Part 2/4] Leonard discovers the owner is dead 😭`  
**Issue:** `invalid_grant: Token has been expired or revoked.` (Failed in GitHub Actions scheduled cron on 2026-11-14 02:26 AM IST)  
**Root Cause:** Google Cloud OAuth 7-day token expiration policy in "Testing" mode  

---

## 1. Problem Diagnosis

On November 14, 2026 at 02:26 AM IST, the automated GitHub Actions workflow (`daily_youtube_sitcom_vault.yml`) triggered to publish the next scheduled sitcom short (`Leonard discovers the owner is dead 😭`).

The job failed with:
```
google.auth.exceptions.RefreshError: ('invalid_grant: Token has been expired or revoked.', {'error': 'invalid_grant', 'error_description': 'Token has been expired or revoked.'})
```

### Why Did This Happen?
1. The OAuth refresh token for Sitcom Vault Daily (`token_sitcom.json`) was generated on **November 6, 2026**.
2. When a Google Cloud project's OAuth Consent Screen is configured in **"Testing"** mode, Google strictly enforces a **7-day lifetime (168 hours)** on all refresh tokens.
3. On November 13–14 (exactly 7 days later), Google automatically invalidated the refresh token grant.

---

## 2. Immediate Resolution (1-Command Fix)

A turnkey re-authorization script is prepared at `scripts/robust_auth_sitcom.py`.

### How to Run:
In your terminal, run:
```powershell
cd D:\Projects\MSP\movie-shorts-pipeline
python scripts/robust_auth_sitcom.py
```

### What This Script Does Automatically:
1. Opens your web browser to Google OAuth consent for `@sitcomvaultdaily`.
2. Captures the authorization code and exchanges it for a fresh token pair.
3. Saves the updated credentials to `config/token_sitcom.json`.
4. Automatically updates the GitHub secret (`YOUTUBE_TOKEN_SITCOM_VAULT`) via GitHub CLI (`gh secret set`).
5. Immediately uploads the pending short (*Leonard discovers the owner is dead 😭*).
6. Records the published short, updates the queue, and commits/pushes changes to GitHub.

---

## 3. Permanent Fix: Prevent Tokens from Expiring Every 7 Days

To stop Google from revoking refresh tokens every 7 days, switch your Google Cloud app status from **Testing** to **Production**:

1. Go to the [Google Cloud Console — OAuth Consent Screen](https://console.cloud.google.com/apis/credentials/consent).
2. Look at the section **Publishing status** (it currently says **Testing**).
3. Click the button **PUBLISH APP**.
4. Confirm when prompted. (Verification is **not** required for personal internal use as long as you don't exceed 100 sensitive scope users).
5. Once in **In production**, your Google OAuth refresh tokens **will never expire again**.
