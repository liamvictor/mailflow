# Email Flows & Types

A practical collection of plain-English guides, copywriting frameworks, AI prompts, a print-ready PDF handbook, and an interactive browser companion for planning email flows and writing clearer business emails.

## Print-Ready PDF Guide

* **[`email-flows-and-types-guide-v4.pdf`](email-flows-and-types-guide-v4.pdf)**
  A standalone, print-ready 14-page A4 guide written for non-marketing colleagues. It explains why a short sequence of emails often works better than a single pitch, walks through five example email flows (including standalone one-shot emails), and breaks down five classic email structures (**AIDA, PAS, BAB, FAB, and 4 Ps**) with worked examples.
* **[`generate-email-guide-pdf-v4.py`](generate-email-guide-pdf-v4.py)**
  The Python script (using Cairo and Pango with the bundled IBM Plex fonts in [`fonts/`](fonts/)) used to build the PDF guide. Run `python3 generate-email-guide-pdf-v4.py` to regenerate the PDF, or pass a second directory argument to also export page PNG previews.

## Markdown Guides & AI Prompts

| File | Purpose |
| :--- | :--- |
| **[`flows.md`](flows.md)** | Core principles of email flows and all five illustrative sequences: **New Enquiry & Download**, **Partner Introduction**, **Demo & Preview Follow-Up**, **Quiet Prospect Re-Engagement**, and **The One-Shot Email** (with standalone content examples). |
| **[`emails.md`](emails.md)** | Reference guide to the five email copywriting frameworks (**AIDA**, **PAS**, **BAB**, **FAB**, and **4 Ps**), including a quick comparison table, stage goals, length guardrails, decision prompts, and worked examples. |
| **[`email-copywriting-prompt.md`](email-copywriting-prompt.md)** | Full copy-and-paste AI prompt for drafting marketing emails using the five frameworks. Supports both pasting a rough draft/brief to rework and a guided step-by-step interview using numbered options, asking only one question at a time. |
| **[`email-copywriting-prompt-compact.md`](email-copywriting-prompt-compact.md)** | Compact version of the AI copywriting prompt kept under 4,000 characters for tools with strict prompt length limits (such as GroupAI), preserving numbered responses, one-question-at-a-time interaction, and all five frameworks. |

## Interactive Web Companion (MailFlow)

The repository also includes a lightweight three-page static web app for exploring the flows, comparing email types, and drafting emails interactively in the browser:

* **[`index.html`](index.html)**: Overview of email flows and core principles.
* **[`email-types.html`](email-types.html)**: Side-by-side comparison and worked examples of the five email types.
* **[`flowchart.html`](flowchart.html)**: Interactive step-by-step email generator and draft builder.
