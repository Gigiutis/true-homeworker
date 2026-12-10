# True Homeworker

True Homeworker is a Codex plugin for homework and classwork. It helps with essays, research, math, quizzes, and worksheets while matching the language of the assignment.

## What it does

| Task | How it helps |
| --- | --- |
| Written work | Drafts essays, reports, and short answers and uses verifiable sources for research. |
| Math | Solves exercises and shows the steps needed to follow the answer. |
| Quizzes | Formats multiple-choice and true/false answers for quick review. |
| Worksheets | Adds red answers and circles multiple-choice selections. The bundled scripts support Word worksheets and overlays for flat PDFs and images. |
| Resource-only | Uses only the material you provide, such as textbook pages or class notes. |

## Example prompts

- “Fill in this Word worksheet in red and circle the multiple-choice answers.”
- “Solve these math exercises and show your work.”
- “Answer these questions using only the textbook pages I attached.”

## Repository layout

- [Plugin manifest](.codex-plugin/plugin.json) defines the plugin and points Codex to its skills.
- [Skill instructions](skills/true-homeworker/SKILL.md) describe the workflows and output formats.
- [Scripts](skills/true-homeworker/scripts/) handle worksheet filling, PDF and image overlays, Word export, and style checks.

## Running the scripts locally

From the repository root, install the dependencies with Python 3.9 or later.

```sh
python -m pip install -r skills/true-homeworker/scripts/requirements.txt
```

LibreOffice and Poppler are used to render documents for visual review.
