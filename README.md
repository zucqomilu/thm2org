# thm2org

Convert TryHackMe rooms into structured Org-mode notes.

`thm2org` extracts room content from TryHackMe using Playwright, parses room data, downloads room assets, and generates clean Org-mode files for note-taking, knowledge management, and article writing.

---

## Features

* Extract room metadata
  * Room name
  * Summary
  * Difficulty
  * Topic
* Extract tasks and questions
* Extract question answers and hints
* Download room assets
  * Hero image
  * Room icon
  * Task images
* Generate clean Org-mode output
* Preserve task structure
* Format answers as code blocks
* Store authenticated Playwright sessions independently of the working directory
* Generate Markdown from Org-mode notes for further processing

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

Install the project:

```bash
pip install -e .
```

Install the Playwright Chrome browser:

```bash
playwright install chrome
```

---

## Authentication

Before extracting private or subscriber-only rooms, you need to authenticate with TryHackMe.

Run:

```bash
thm2org login
```

A Chrome browser will open and allow you to log in manually.

After pressing Enter in the terminal, the authenticated Playwright session is saved automatically.

The session is stored in:

```text
~/.config/thm2org/storage_state.json
```

The storage state is stored in the user's configuration directory rather than the current working directory. This means `thm2org` can be run from anywhere on the system without creating a new `storage_state.json` in the current directory.

---

## Session expiration

TryHackMe sessions can expire over time.

If extraction fails because the authenticated session has expired, log in again:

```bash
thm2org login
```

This refreshes the stored Playwright session.

Common symptoms include:

* Room extraction fails immediately
* API responses are unauthorized
* `Session expired` appears in the logs

---

## Usage

### Process a room

The `run` command accepts the **TryHackMe room name**, rather than the complete URL.

For example, instead of:

```bash
thm2org run https://tryhackme.com/room/windowsclibasics
```

use:

```bash
thm2org run windowsclibasics
```

The application automatically constructs the TryHackMe room URL.

### Specify an output directory

```bash
thm2org run windowsclibasics --output output/
```

### Run headless

```bash
thm2org run windowsclibasics --headless
```

### Enable debug logging

```bash
thm2org run windowsclibasics --debug
```

### Combine options

```bash
thm2org run windowsclibasics \
    --output output/ \
    --headless \
    --debug
```

---

## Command-line options

### `run`

```text
thm2org run ROOM [OPTIONS]
```

Where `ROOM` is the TryHackMe room name, for example:

```text
windowsclibasics
monikerlink
```

Options:

```text
-o, --output TEXT
--headless
--debug
```

### `login`

```text
thm2org login
```

Opens the TryHackMe login page and saves the authenticated Playwright session.

---

## Example Output

A processed room is written to its own directory:

```text
windows_cli_basics/
├── windows_cli_basics.org
└── assets/
    ├── hero.png
    ├── icon.png
    └── tasks/
        ├── task1_img1.png
        └── task3_img2.png
```

The downloaded task images are kept as local assets for later use, even though they are not automatically inserted into the generated Org-mode article.

---

## Generated Org-mode

A generated file contains the room metadata, introduction, tasks, questions, answers, hints, and room images.

For example:

```org
#+TITLE: Windows CLI Basics

* Task 1: Introduction

Description text here.

** Questions and Answers

> What command shows the current directory?

*Answer:*
#+BEGIN_EXAMPLE
pwd
#+END_EXAMPLE

- Hint   :: Think about your current working directory.
```

Answers are initially represented as code blocks so that they can be processed consistently when converting the finished notes into an article.

---

## Markdown Image Paths

When Markdown files contain images, image paths can be resolved relative to the Markdown file.

For example:

```markdown
![Hero image](assets/hero.png)
```

When the Markdown parser is given the Markdown file's directory as a base directory, the image path is resolved to the corresponding absolute path.

This allows image processing to work regardless of the directory from which the application is run.

---

## Running Tests

Run the complete test suite:

```bash
pytest
```

Run tests with coverage:

```bash
pytest --cov
```

Run only unit tests:

```bash
pytest -m unit
```

Run only integration tests:

```bash
pytest -m integration
```

The project aims to maintain **100% test coverage** across the `src/thm2org` package.

---

## Troubleshooting

### Session expired

If you see:

```text
Session expired
```

re-authenticate:

```bash
thm2org login
```

---

### Playwright browser missing

If Playwright cannot launch Chrome, install the required browser:

```bash
playwright install chrome
```

---

### Images not downloading

Possible causes include:

* Broken TryHackMe image URLs
* Network problems
* Expired authentication
* Images requiring an authenticated session

Check the application logs for details about failed downloads.

---

## Project Structure

```text
thm2org/
├── src/
│   ├── thm2org/
│   │   ├── auth.py
│   │   ├── cli.py
│   │   ├── config.py
│   │   ├── core.py
│   │   ├── extractor.py
│   │   ├── formatter.py
│   │   ├── media.py
│   │   ├── output.py
│   │   ├── parser.py
│   │   ├── task_media.py
│   │   ├── types.py
│   │   └── utils.py
│   └── medium/
│       └── ...
├── tests/
│   ├── unit/
│   └── integration/
├── pyproject.toml
└── README.md
```

---

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
