# Guidejar User Guide QA Standards

Authoritative quality checklist derived from team guidelines for Workday and enterprise Guidejar user guides.

## Rule 1: Stakeholder Box Standardisation

- **Color Standardisation**: All stakeholder divider/title boxes within a client's guides must use the exact same standardised color hex code configured in `references/client-profiles.json` (e.g., Obayashi standard green `#009933` or the client's designated brand hex). Flag any guide where two stakeholder slides use different shades or deviate from the client standard.
- **No ALL CAPS**: Stakeholder names must use Title Case, never ALL CAPS.
  - Pass: `Employee`, `Manager`, `HR Shared Services`, `HR Partner`, `Payroll Admin`
  - Fail: `EMPLOYEE`, `MANAGER`, `HR SHARED SERVICES`
- **Subtitle Style**: Keep the role action subtitle short and Title Case or sentence case (e.g., `Initiates Request`, `Initiates Return from Leave of Absence`, `Completes Update Relevant Information To Do`).

## Rule 2: Punctuation (Full Stop at End of Every Step)

- Every instructional/action step must end with a full stop `.`.
  - Pass: `Click on the search bar and type "Create Request".`
  - Fail: `Click on the search bar and type "Create Request"`
  - Pass: `Click on "Submit".`
  - Fail: `Click on "Submit"`
- Check for common punctuation defects:
  - Missing trailing period `.`
  - Double periods `..`
  - Trailing space after the period or stray punctuation before quotes without a closing full stop.
- Note on Stakeholder Cover Slides: Cover slide titles like `Employee` or `HR Shared Services` are role headings, not sentences, so they do not require a trailing full stop.

## Rule 3: Dummy Data & Employee PII Masking

- **Primary Rule**: Always prefer dummy/sandbox accounts (`Dummy Employee 17`, `Dummy Manager`, `Dummy HR Shared Services`, `Test Candidate`) so no real PII is ever captured.
- **When Real Employee Data Must Be Used**:
  Every occurrence of real employee data in every screenshot must be blurred or covered with a solid box. Check ALL of these locations on every step screenshot:
  1. **Top Black/Dark Proxy Bar**: `On behalf of: FULL NAME (EMPLOYEE_ID)` at the very top of Workday. This is the most frequently missed area—always verify it is masked!
  2. **Homepage Greeting**: `Good Morning / Good Afternoon / Good Evening, On Behalf of: FULL NAME`.
  3. **Profile / Task Headers**: Full name, employee ID, location/country line right under page titles (e.g., `Change My Personal Information` header).
  4. **Personal Form Fields**: Gender, Date of Birth, Age, Marital Status, Nationality, NRIC / Passport / Visa numbers, Personal Email, Phone Number, Home Address, Emergency Contacts, Bank Details, Salary/Compensation, Profile Photo.
  5. **Search Results & Inbox Lists**: Names of other real employees visible in search dropdowns, `My Tasks` list items, or org charts.
- **Guidejar Image Editor Masking Standard**:
  - Open the screenshot in Guidejar **Image Editor**.
  - Select the **Blur** tool (bottom-left toolbar, gradient square icon) or solid rectangle cover tool.
  - Set `Blur Intensity` to **40** (or higher if text remains legible).
  - Drag the box slightly wider than the text bounds so no letter edges remain readable, then click **Save Changes**.

## Rule 4: No Process Descriptions

- In Guidejar collections/folders and guide settings, leave the **Description** field blank.
- Pass: Card displays only `Obayashi ESS – Change My Photo`
- Fail: Card displays `Obayashi ESS – Change My Photo` with subtext `This guide shows how an employee can change their photo`

## Rule 5: Client-Specific Preferences

### Obayashi Guides Only (`--client obayashi`)
- **No Rocket Emoji (`🚀`)**: Remove the default `🚀` from the closing step (e.g., `Done 🚀` must be changed to `Done.` or removed if redundant).
- **Title Prefix**: Typically `Obayashi ESS – <Process Name>` or `Obayashi MSS – <Process Name>` using an en dash `–`.
- **Standard Stakeholder Color**: Consistent client green across all Obayashi guides.

### General / Rainbow Centre (`--client rainbow-centre` or `--client default`)
- Enforce Rules 1–4 strictly.
- Title prefix for Rainbow Centre: `RC ESS – <Process Name>` / `RC MSS – <Process Name>`.

## QA Report Output Format

When reporting QA findings to the user, use this compact structure:

```markdown
# QA Audit Report — <Guide Title>

- **Client Profile**: Obayashi (`obayashi`)
- **Result**: FAIL (3 errors, 1 warning)

## Issues Found

| Step | Rule | Severity | Finding | Recommended Fix |
| :--- | :--- | :--- | :--- | :--- |
| Folder | Rule 4 (Description) | FAIL | Process description is populated | Clear the Description field in Guidejar settings |
| Step 1 | Rule 1 (Stakeholder) | FAIL | Stakeholder is in ALL CAPS (`EMPLOYEE`) | Change to `Employee` |
| Step 2 | Rule 2 (Punctuation) | FAIL | Missing trailing full stop | `Click on the search bar and type "Create Request".` |
| Step 3 | Rule 3 (PII Masking) | FAIL | Top black `On behalf of:` bar & greeting unmasked | Apply Blur box (Intensity 40) over top black bar and greeting |
| Step 43 | Rule 5 (Obayashi Emoji) | FAIL | Rocket emoji `🚀` present in `Done 🚀` | Change to `Done.` |
```
