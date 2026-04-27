# Authentication

This tool requires an authenticated TryHackMe session to access room data.

## First-time setup
Run:  
`thm2org login`

**This will:**
* Open a visible browser window
* Navigate to the TryHackMe login page
* Let you log in manually
* Save your session to: `storage_state.json`

## How it works
* The session is reused automatically on future runs
* No need to log in every time
* The session is loaded silently in the background

## Session expiration
If your session expires, you will see:  
`Authentication failed. Please run thm2org login.`

To fix it, simply run:  
`thm2org login`

## Security note
* Your session is stored locally in `storage_state.json`
* **Do not share this file**
* Treat it like a password

## Troubleshooting
* **Problem:** Authentication error
* **Solution:** `thm2org login`
