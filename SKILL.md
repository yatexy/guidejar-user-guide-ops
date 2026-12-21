---
name: guidejar-user-guide-ops
description: >-
  Full-autopilot operator for Guidejar user guides (www.guidejar.com, Workday ESS/MSS,
  Obayashi, Rainbow Centre). Automatically trigger whenever the user mentions Guidejar,
  pastes a guidejar.com URL, or asks in Chinese or English to record a website tutorial,
  create/write a user guide or SOP, redact/blur screenshots, make Stakeholder slides, or
  QA-check/fix a guide (e.g. 录教程, 做指南, 写操作手册, 录一下这个网页, 帮我录个Guidejar,
  质检指南, 检查这个链接, 改文案, 顶部黑条打码, 做Obayashi指南).
---

# Guidejar User Guide Operations

End-to-end automation for creating and auditing compliant user guides directly inside **Guidejar (`www.guidejar.com/app`)**.

## Zero-Friction Auto-Routing

Infer intent automatically from minimal user input—never require the user to name this skill or fill out long forms:
- **Pasted a `guidejar.com` URL** (e.g., `"检查一下 <url>"`, `"帮我修 <url>"`) → Run **Workflow 2 (QA Audit & Auto-Fix)**.
- **Pasted a website URL + feature** (e.g., `"录个指南 <url> 请假流程"`, `"帮我录一下这个网页"`) → Run **Workflow 1 (Full Autopilot)**.
- **Client auto-detection**: Match `Obayashi` → `obayashi`, `RC` / `Rainbow` → `rainbow-centre`, otherwise `default` (only ask if genuinely ambiguous).

## Mandatory 5-Rule Compliance Standard

Full rules in [references/qa-standards.md](references/qa-standards.md); client presets in [references/client-profiles.json](references/client-profiles.json):

1. **Standardised Stakeholder Box**: Generate every role divider slide with `scripts/generate_stakeholder_slide.py` using the client's fixed hex color (e.g., Obayashi `#009933`). Title Case only (`Employee`, `HR Shared Services`) — never ALL CAPS (`EMPLOYEE`).
2. **Full Stop Punctuation**: Every action step must end with `.` (e.g., `Click on the search bar and type "Create Request".`).
3. **Dummy Data & Complete PII Redaction**: Prefer dummy accounts (`Dummy Employee`, `Test Candidate`). Whenever real employee data appears, blur/cover all personal fields **including the top black `On behalf of:` bar**.
4. **No Process Description**: Keep Guidejar's `Description` field blank (`No Description`).
5. **Client-Specific Rules**: For **Obayashi** (`--client obayashi`), remove `🚀` and all emojis (`Done.` instead of `Done 🚀`).

## Workflow 1: Full Autopilot (Target Website → Finished Guidejar Guide)

Use when given a target website URL + feature/process to record + client profile.

```text
Progress Checklist:
- [ ] 1. Preflight: confirm client profile, dummy account, and login state on target site + Guidejar
- [ ] 2. Record target workflow at 1280x800 (before-click PNGs + exact UI labels + xPct/yPct + PII flags)
- [ ] 3. Generate Stakeholder slides & pre-mask any real PII / top black bar locally
- [ ] 4. Draft English copy & pass scripts/qa_audit.py --strict (0 FAIL)
- [ ] 5. Assemble guide in Guidejar (/app/edit/<id>): title, blank description, steps, uploads, hotspots
- [ ] 6. Verify in Walkthrough View & click Finish (/guides/<id>)
```

### 1. Preflight
- Select client profile (`obayashi`, `rainbow-centre`, or `default`) and standard title (`Obayashi ESS – <Process>`).
- If login, SSO, MFA, or CAPTCHA appears on the target site or Guidejar, pause and let the user complete it manually—never bypass auth or bot checks.

### 2. Record Target Workflow
- Keep a fixed `1280x800` desktop viewport (`scrollY = 0` where possible).
- Before every click, capture: clean PNG screenshot, verbatim UI label from DOM, target center percentages (`xPct`, `yPct`), active stakeholder role, and any real PII / `On behalf of:` bar coordinates.

### 3. Prepare Standardised Assets
- Stakeholder divider PNGs (one per role change):
  ```bash
  python scripts/generate_stakeholder_slide.py --stakeholder "Employee" --subtitle "Initiates Request" --client obayashi --output ./staging/slide_01_employee.png
  ```
- Pre-mask real PII & top black bar before uploading (when non-dummy data is present):
  ```bash
  python scripts/mask_screenshots.py ./raw_shots/ ./masked_shots/ --blur-workday-topbar --radius 14
  ```

### 4. Write Copy & Pass QA Gate
- Follow [references/copywriting-guide.md](references/copywriting-guide.md) (imperative verbs, `"Exact UI Labels"`, trailing `.`, Title Case stakeholders, `Done.` without `🚀`).
- Validate the step plan JSON until exit code is `0` (`0 FAIL`):
  ```bash
  python scripts/qa_audit.py guide_plan.json --client obayashi --fix-copy --strict
  ```

### 5. Assemble in Guidejar Web App
Follow verified controls in [references/guidejar-ui-playbook.md](references/guidejar-ui-playbook.md):
1. On `https://www.guidejar.com/app`, click **`New Guide` → `Build It Yourself`** to open `/app/edit/<id>`.
2. Click **`Untitled Guide` / `No Description`**, set **`Title`**, leave **`Description` empty**, and click **`Save`**.
3. For each step (add via **`+` → `Step`**):
   - Edit **`Display Text`** → **`Save`**.
   - Click **`Add Media`** (`[data-tip="Add Media"]`) → upload staged PNG via **`Upload Image`** (file input **index `0`**; index `1` is Video).
   - For action steps: click **`Add Hotspot`** (`[data-tip="Add Hotspot"]`) and drag the `.react-draggable` purple dot to `(xPct%, yPct%)`.
4. Open **`Customize guide`**: set **`General` → `Hotspot Type` → `Size`** to **`0.75x`**, set **`Scroll View` → `Initial Zoom`** from `1.5x` to **`1x`** (disables image zoom-in), confirm **`Walkthrough View` → `Zoom Level`** is **`No Zoom`**, and click **`Save customization`**.
5. Verify in **`Walkthrough View`**, then click **`Finish`** (`/guides/<id>?refresh=true`).

## Workflow 2: QA Audit & Auto-Fix Existing Guidejar Guides

Use when given existing Guidejar URLs (`/guides/...`, `/app/edit/...`, `/app/documents`).

1. Open the Directory/collection page (check Rule 4: blank descriptions) and each guide in List/Scroll View. Record step text, stakeholder box hex color/casing, and visual PII exposure (especially the top black `On behalf of:` bar).
2. Run deterministic audit:
   ```bash
   python scripts/qa_audit.py guide_extract.json --client obayashi --fix-copy --format markdown
   ```
3. Report findings with exact step numbers and fixes. When authorized to fix in `/app/edit/<id>`, clear `Description`, apply corrected copy, swap non-standard stakeholder slides, and blur exposed PII in **Image Editor** (`Blur`, `Blur Intensity: 40` → `Save Changes`), then re-run `qa_audit.py --strict`.

## Guardrails

- Never bypass logins, SSO, MFA, or CAPTCHAs.
- Never delete or overwrite live guides without explicit user approval.
- Never echo real sensitive PII (NRIC, passport, DOB) verbatim in reports.

## References & Scripts

- [references/guidejar-ui-playbook.md](references/guidejar-ui-playbook.md) — Verified Guidejar Web App routes, selectors, media upload (input index 0), hotspot dragging, and Image Editor Blur controls.
- [references/qa-standards.md](references/qa-standards.md) — 5-rule QA specification and visual PII checklist.
- [references/copywriting-guide.md](references/copywriting-guide.md) — Workday/enterprise English step templates.
- [references/client-profiles.json](references/client-profiles.json) — Client presets (`obayashi`, `rainbow-centre`, `default`).
- [scripts/generate_stakeholder_slide.py](scripts/generate_stakeholder_slide.py) — Generates standardised Title Case Stakeholder cover PNGs.
- [scripts/mask_screenshots.py](scripts/mask_screenshots.py) — Pre-blurs Workday top black bar and PII regions.
- [scripts/qa_audit.py](scripts/qa_audit.py) — Deterministic 5-rule QA validator and copy auto-fixer.
