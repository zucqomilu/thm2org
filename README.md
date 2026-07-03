# thm2org

Convert TryHackMe rooms into structured Org-mode notes with embedded images.

`thm2org` extracts room content from TryHackMe using Playwright, parses room data, downloads images, and generates clean Org-mode files for note-taking or knowledge management.

---

## Features

* Extract room metadata (title, summary, difficulty)
* Extract tasks and questions
* Download room assets

  * Hero image
  * Room icon
  * Task images
* Generate clean Org-mode output
* Preserve task structure and media locally

---

## Installation

Clone the repository:

```bash
git clone <repo-url>
cd thm2org
```

Create a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -e .
```

Install Playwright browser:

```bash
playwright install chrome
```

---

## Authentication

Before extracting private or subscriber-only rooms, you need to log in to TryHackMe.

The Playwright session is stored in:

```bash
storage_state.json
```

This file is used for authenticated requests during room extraction.

---

## Session expiration

TryHackMe sessions can expire over time.

If extraction fails with a session-related error, log in again to refresh your session and regenerate `storage_state.json`.

Common symptoms:
- Room extraction fails immediately
- API responses return unauthorized errors
- `Session expired` appears in logs

---

## Usage

Run against a TryHackMe room:

```bash
python -m thm2org.cli run https://tryhackme.com/room/windowsclibasics
```

Output to a custom directory:

```bash
python -m thm2org.cli run \
  https://tryhackme.com/room/windowsclibasics \
  --output output/
```

Run headless:

```bash
python -m thm2org.cli run \
  https://tryhackme.com/room/windowsclibasics \
  --headless
```

Enable debug mode:

```bash
python -m thm2org.cli run \
  https://tryhackme.com/room/windowsclibasics \
  --debug
```

---

## Example Output

```bash
windows_cli_basics/
├── windows_cli_basics.org
└── assets
    ├── hero.png
    ├── icon.png
    └── tasks
        ├── task1_img1.png
        └── task3_img2.png
```

Example Org output:

```org
#+TITLE: Windows CLI Basics

* Task 1

Description text here.

[[file:assets/tasks/task1_img1.png]]

** Question 1
What command shows the current directory?
```

---

## Troubleshooting

### Session expired

Error:

```text
Session expired
```

Fix:

* Re-login to TryHackMe
* Refresh your Playwright storage state

---

### Playwright browser missing

Error related to browser launch.

Fix:

```bash
playwright install chrome
```

---

### Images not downloading

Possible causes:

* Broken TryHackMe image URLs
* Network issues
* Expired session

Check logs for download failures.

---

## Running Tests

Run all tests:

```bash
pytest
```

Run with coverage:

```bash
pytest --cov
```
