# Guidejar Step Copywriting Guide (Workday & Enterprise Portals)

Write clear, scannable, uniform English step instructions that match Guidejar's interactive walkthrough format.

## Core Style Principles

1. **Start with a clear imperative verb**: `Click`, `Select`, `Enter`, `Type`, `Hover over`, `Confirm`, `Review`, `Upload`.
2. **Always end every action step with a full stop `.`**.
3. **Wrap exact UI labels in straight double quotes `"..."`**: Use the exact spelling and capitalization shown on screen (e.g., `"Return Worker From Leave"`, `"First Day Back at Work"`, `"My Tasks"`).
4. **One atomic action per step** (or one tightly coupled pair like typing + clicking when shown on one screen).
5. **No filler or emojis**: Avoid conversational fluff ("Now let's go ahead and...") and never insert emojis (`🚀`, `✅`, `👉`), especially for Obayashi guides.

## Standard Workday Step Templates

### Navigation & Search
- `Click on the search bar and type "Create Request".`
- `Click on the search bar and search for the worker.`
- `On the search bar, search for "Change My Personal Information".`
- `Select the worker from the search results.`
- `Select "Change My Personal Information" from the search results.`

### Menus & Related Actions
- `Click the "Related Actions" icon next to the worker's name.`
- `Hover over "Time and Absence" and click on "Return Worker From Leave".`
- `Click on the "My Tasks" icon.`
- `Select the "Update Relevant Information" To Do task and click on "Submit".`

### Form Inputs & Dropdowns
- `Confirm the worker under "Workers on Leave" and click on "OK".`
- `Enter the "First Day Back at Work" date and confirm the leave record is checked under "Absences Returned From".`
- `Enter the "Actual Last Day of Absence" date.`
- `Click on the "Category" field.`
- `Select "Absence".`
- `Enter a comment in the "Comments" field (if required).`

### Attachments
- `Click on "Select files" under "Attachments" to upload supporting documents (if required).`
- `Verify the file has uploaded successfully and select the document "Category".`

### Submission & Completion
- `Review the entered details and click on "Submit".`
- `Click on "Submit".`
- `Click on "Done".`
- Final step (if using a completion step for Obayashi): `Done.` (NO `🚀`).

## Stakeholder Cover Slide Format

Insert a stakeholder slide at the beginning of the guide and whenever the actor switches:

- **Title (Title Case, never ALL CAPS)**:
  - `Employee`
  - `Manager`
  - `HR Shared Services`
  - `HR Partner`
  - `Approver`
- **Subtitle (short verb phrase)**:
  - `Initiates Request`
  - `Initiates Return from Leave of Absence`
  - `Reviews and Approves Request`
  - `Completes Update Relevant Information To Do`

## Good vs. Bad Rewrite Examples

| Draft (Non-Compliant) | Compliant Rewrite | Why |
| :--- | :--- | :--- |
| `EMPLOYEE` | `Employee` | Rule 1: No ALL CAPS |
| `Click on the search bar and type "Create Request"` | `Click on the search bar and type "Create Request".` | Rule 2: Must end with `.` |
| `On search bar, search Change My Personal Information` | `Click on the search bar and search for "Change My Personal Information".` | Grammar + quoted UI label + `.` |
| `Done 🚀` | `Done.` | Rule 5 (Obayashi): No rocket emoji + `.` |
| Description: `This guide shows how an employee can change their photo` | *(leave blank)* | Rule 4: No process description |
