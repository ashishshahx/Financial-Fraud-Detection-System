# Streamlit Frontend Implementation Plan

## AI-Based Financial Fraud Detection System

**Document type:** Execution plan for the coding agent\
**Design reference:** https://filee.sh/\
**Platform:** Existing Streamlit application\
**Status:** To be updated during implementation

------------------------------------------------------------------------

## 1. Mission

Implement the Streamlit frontend redesign described in
`STREAMLIT_FRONTEND_DEVELOPMENT.md` directly in the existing AI-Based
Financial Fraud Detection System repository.

Use the visual language of `filee.sh` as inspiration: near-black
surfaces, restrained violet accents, clean typography, subtle borders,
balanced spacing, and smooth interactions. Adapt the design to a
financial fraud detection product.

This is an implementation task, not a request to create a static mockup
or a separate demo application.

**Primary rule:** Preserve the existing application architecture,
features, prediction pipeline, preprocessing, model behavior, APIs,
authentication, and data handling. Do not change backend behavior merely
to achieve a visual effect.

------------------------------------------------------------------------

## 2. Source-of-Truth Documents

Before implementation, read these files if they exist:

1.  `AGENT.md` --- repository-wide coding and agent rules.
2.  `STREAMLIT_FRONTEND_DEVELOPMENT.md` --- UI design and technical
    requirements.
3.  `DEVELOPMENT_CHECKLIST.md` --- current implementation status.
4.  `FEATURE_CONTRACT.md` and other feature specifications --- existing
    functional contracts.
5.  `requirements.txt`, `pyproject.toml`, or the project's actual
    dependency manifest.
6.  Existing README and setup instructions.

If a file is missing, record that fact. Do not invent its contents or
silently create a replacement for an existing source-of-truth document.

When documents disagree, preserve explicit feature contracts and
existing working behavior. Record the conflict and explain the proposed
resolution before making a potentially breaking change.

------------------------------------------------------------------------

## 3. Non-Negotiable Implementation Rules

The coding agent:

-   MUST inspect the repository before editing.
-   MUST identify the actual Streamlit entry point and all existing
    pages.
-   MUST preserve all existing working features.
-   MUST reuse the existing model and preprocessing interfaces.
-   MUST use real application data for metrics, charts, and predictions.
-   MUST keep UI code separate from business logic where the current
    architecture permits.
-   MUST use centralized design tokens rather than scattered style
    values.
-   MUST test each meaningful implementation phase.
-   MUST update `DEVELOPMENT_CHECKLIST.md` with verified progress.
-   MUST report blockers and incomplete work honestly.

The coding agent MUST NOT:

-   Replace the project with a new sample application.
-   Remove features to simplify the redesign.
-   hardcode fabricated transaction counts, fraud rates, prediction
    outputs, or chart data.
-   duplicate or alter feature engineering, encoding, scaling, or model
    inference in the UI.
-   break existing API contracts, file formats, routes, or
    authentication.
-   add dependencies without checking compatibility and necessity.
-   inject JavaScript or manipulate Streamlit's internal DOM.
-   use brittle CSS selectors tied to generated Streamlit class names.
-   claim that a task is complete without running the relevant
    verification.

------------------------------------------------------------------------

## 4. Phase 0 --- Repository Audit and Baseline

**Objective:** Understand the current implementation and establish a
baseline before changing code.

### Tasks

-   [ ] Inspect the complete repository tree.
-   [ ] Read `AGENT.md` and the relevant project documentation.
-   [ ] Read `STREAMLIT_FRONTEND_DEVELOPMENT.md`.
-   [ ] Read `DEVELOPMENT_CHECKLIST.md`.
-   [ ] Locate the Streamlit entry point.
-   [ ] Identify every page and navigation path.
-   [ ] Identify reusable UI components and style files.
-   [ ] Identify the Python and Streamlit versions.
-   [ ] Inspect installed dependencies and dependency manifests.
-   [ ] Identify how the UI invokes model prediction.
-   [ ] Trace preprocessing, feature ordering, encoding, scaling, and
    validation contracts.
-   [ ] Trace CSV upload and bulk-processing behavior.
-   [ ] Identify analytics, charts, tables, exports, and data sources.
-   [ ] Inspect session-state usage and caching.
-   [ ] Identify authentication, authorization, and secret-management
    behavior, if present.
-   [ ] Run the current application using the documented command, if
    possible.
-   [ ] Record existing startup errors, runtime errors, and known UI
    issues.
-   [ ] Create a page/feature inventory.
-   [ ] Write a concise implementation plan based on the actual
    repository.

### Required audit output

Record:

  Area            What to document
  --------------- --------------------------------------------------------
  Entry point     Actual file and run command
  Pages           Existing page names and file paths
  Navigation      Current navigation implementation
  Prediction      Existing function/service and input contract
  Preprocessing   Existing transformation pipeline
  Upload          Accepted files, schema, validation and processing flow
  Analytics       Existing metrics, charts and data sources
  State           Session-state keys and caching behavior
  Dependencies    Relevant installed package versions
  Risks           Potential regressions and unresolved questions

### Acceptance criteria

-   [ ] Existing pages and features are inventoried.
-   [ ] Prediction and preprocessing call paths are understood.
-   [ ] Current run command is confirmed or its absence is documented.
-   [ ] Baseline errors are recorded separately from new errors.
-   [ ] No application code has been changed during the audit phase.

**Gate:** Do not begin broad refactoring until the audit and
implementation plan are complete.

------------------------------------------------------------------------

## 5. Phase 1 --- Design Tokens and Global Theme

**Objective:** Establish the visual foundation once and reuse it
throughout the application.

### 5.1 Create or update the theme module

Follow the existing project structure. If no suitable location exists,
use a centralized module such as `styles/theme.py` or the closest
equivalent.

Suggested semantic tokens:

  Token              Initial value   Purpose
  ------------------ --------------- ------------------------------
  `APP_BG`           `#08080D`       Main background
  `SURFACE`          `#14131C`       Sidebar, cards and panels
  `SURFACE_RAISED`   `#1B1925`       Elevated surfaces
  `ACCENT`           `#8177E8`       Primary accent
  `ACCENT_HOVER`     `#958CF2`       Hover accent
  `ACCENT_SOFT`      `#C9C4FF`       Secondary accent
  `TEXT_PRIMARY`     `#F2F1F7`       Main text
  `TEXT_SECONDARY`   `#B8B5C5`       Supporting text
  `TEXT_MUTED`       `#8F8B9D`       Non-essential metadata
  `BORDER`           `#302D3B`       Subtle borders
  `SUCCESS`          `#36B37E`       Successful/legitimate status
  `WARNING`          `#E5A84B`       Warning/review status
  `DANGER`           `#E36B75`       Fraud/critical status
  `INFO`             `#6FA8E8`       Informational status

These are starting values, not a substitute for contrast testing. Adjust
them if necessary to meet readability requirements.

### Tasks

-   [ ] Create a centralized theme/style module compatible with the
    current project.
-   [ ] Define semantic color tokens.
-   [ ] Define typography and font fallbacks.
-   [ ] Define consistent spacing and radius values.
-   [ ] Define subtle border and shadow treatments.
-   [ ] Add a reusable theme/style application function if appropriate.
-   [ ] Apply global page background and content styling.
-   [ ] Style native Streamlit elements without hiding accessibility
    controls.
-   [ ] Check CSS selectors against the installed Streamlit version.
-   [ ] Verify the theme on a representative page before migrating all
    pages.

### Acceptance criteria

-   [ ] Theme values are centralized.
-   [ ] No unnecessary duplicate color definitions remain.
-   [ ] Text and controls are readable against their surfaces.
-   [ ] Streamlit's required controls and focus behavior remain visible.
-   [ ] No layout breakage is introduced by global CSS.

**Gate:** Verify the global theme in the running application before
proceeding.

------------------------------------------------------------------------

## 6. Phase 2 --- Shared UI Components

**Objective:** Build reusable components required by multiple pages.

Implement only components that fit the actual application.

### Candidate components

-   [ ] Application navigation.
-   [ ] Page header.
-   [ ] Metric/statistic display.
-   [ ] Status badge for legitimate, review, and fraud classifications.
-   [ ] Section heading.
-   [ ] Consistent information panel/card.
-   [ ] Feedback helpers for success, warning, information, and errors.
-   [ ] Loading/progress helper.
-   [ ] Empty-state helper.
-   [ ] Data table formatting helpers.
-   [ ] Chart styling helpers.

### Component requirements

Every interactive component must define the applicable states:

-   Default
-   Hover
-   Focus-visible
-   Active/selected
-   Disabled
-   Loading
-   Error

Also define:

-   Keyboard interaction.
-   Pointer interaction.
-   Touch behavior.
-   Responsive behavior.
-   Long-content handling.
-   Overflow behavior.
-   Empty-state behavior.

Use native Streamlit widgets by default. Add custom components only
where a genuine requirement cannot be met reliably with Streamlit's
native features.

### Acceptance criteria

-   [ ] Shared components are reusable.
-   [ ] Components follow the centralized theme.
-   [ ] No duplicate component implementations are introduced.
-   [ ] Interactive components provide clear labels and feedback.
-   [ ] Existing application behavior remains unchanged.

------------------------------------------------------------------------

## 7. Phase 3 --- Global Application Shell and Navigation

**Objective:** Apply a consistent application structure across all
existing pages.

### Tasks

-   [ ] Implement or refine the sidebar/navigation using APIs supported
    by the installed Streamlit version.
-   [ ] Show the active page clearly.
-   [ ] Use descriptive page labels and appropriate icons.
-   [ ] Preserve all existing navigation destinations.
-   [ ] Remove only genuinely duplicated navigation controls.
-   [ ] Create a consistent page-header pattern.
-   [ ] Establish predictable content spacing and width.
-   [ ] Verify narrow-width navigation behavior.
-   [ ] Confirm that no navigation item points to a missing page.

Suggested labels, only when matching existing functionality:

-   Overview
-   Transactions
-   Fraud Prediction
-   Bulk Analysis
-   Analytics & Reports
-   Settings

### Acceptance criteria

-   [ ] Every existing page is reachable.
-   [ ] Active navigation state is clear.
-   [ ] No dead navigation items exist.
-   [ ] Page headers and content alignment are consistent.
-   [ ] Navigation works after Streamlit reruns.

------------------------------------------------------------------------

## 8. Phase 4 --- Page-by-Page Implementation

**Important:** First compare this list with the Phase 0 inventory. Do
not create pages just because they appear below. Mark absent features as
`Not present in current project`, not as completed.

### 8.1 Dashboard

-   [ ] Redesign the existing dashboard layout.
-   [ ] Connect metric displays to existing data sources.
-   [ ] Display transaction totals only when supported by real data.
-   [ ] Display fraud and legitimate counts only when supported.
-   [ ] Display fraud rate only when its denominator and scope are
    clear.
-   [ ] Style existing charts consistently.
-   [ ] Improve recent-activity presentation if present.
-   [ ] Add clear empty and unavailable-data states.
-   [ ] Check that displayed metrics reconcile with their source data.

**Acceptance criteria**

-   No fabricated metrics.
-   Metric labels and time ranges are clear.
-   Empty datasets do not crash the page.
-   Existing dashboard interactions continue to work.

### 8.2 Transaction Management

-   [ ] Redesign the existing transaction table.
-   [ ] Preserve transaction identifiers and original values.
-   [ ] Improve column labels and formatting.
-   [ ] Preserve existing search and filter behavior.
-   [ ] Preserve pagination or implement a suitable strategy if already
    required.
-   [ ] Add readable status labels.
-   [ ] Handle missing values explicitly.
-   [ ] Add a clear no-results state.
-   [ ] Verify large-table behavior.

**Acceptance criteria**

-   Filters and search return correct records.
-   No source rows are silently modified or discarded.
-   Status is not communicated by color alone.
-   Table remains usable at supported viewport sizes.

### 8.3 Single Transaction Prediction

-   [ ] Redesign the existing prediction form.
-   [ ] Preserve the exact input contract expected by the backend.
-   [ ] Preserve existing feature names and required input ordering.
-   [ ] Preserve preprocessing, encoding, scaling, and validation
    behavior.
-   [ ] Add clear labels and useful field help where appropriate.
-   [ ] Use a form submission pattern when suitable.
-   [ ] Show loading feedback during inference.
-   [ ] Display the actual prediction returned by the existing service.
-   [ ] Display a probability/score only if the backend returns it.
-   [ ] Display explanations only if the existing model/service supports
    them.
-   [ ] Handle invalid input and prediction failures.

**Acceptance criteria**

-   Existing valid prediction cases still work.
-   Invalid values are rejected safely.
-   UI does not duplicate model preprocessing.
-   No fabricated confidence or probability is shown.
-   Prediction result wording distinguishes model classification from
    confirmed fraud.

### 8.4 CSV / Bulk Upload

-   [ ] Redesign the existing upload interface.
-   [ ] Preserve accepted file formats and schema contracts.
-   [ ] Display clear file constraints.
-   [ ] Validate file type, size, required columns, and data types.
-   [ ] Preserve existing preprocessing and bulk prediction flow.
-   [ ] Show file information and processing feedback.
-   [ ] Show actual processed/rejected/failed counts when available.
-   [ ] Display a results preview where supported.
-   [ ] Preserve existing export behavior.
-   [ ] Handle empty, malformed, duplicate, and unsupported files.
-   [ ] Prevent accidental repeated processing where appropriate.

**Acceptance criteria**

-   Valid files follow the existing processing pipeline.
-   Invalid files produce useful errors.
-   No fake progress or success state is displayed.
-   Uploaded content is not executed.
-   Existing output/export formats remain compatible.

### 8.5 Analytics and Reports

-   [ ] Redesign existing analytics pages.
-   [ ] Reuse the current charting library where possible.
-   [ ] Label charts, axes, units, legends, and date ranges.
-   [ ] Preserve existing filters.
-   [ ] Ensure charts use the filtered dataset.
-   [ ] Reconcile chart totals with source data.
-   [ ] Preserve existing report/export features.
-   [ ] Handle empty and missing data.

**Acceptance criteria**

-   Charts represent actual data.
-   Labels and units are understandable.
-   No unsupported model-performance claims are introduced.
-   Filters and exports continue to work.

### 8.6 Authentication, Settings, and Other Existing Pages

-   [ ] Inventory and redesign each additional existing page.
-   [ ] Preserve authentication and authorization.
-   [ ] Preserve settings behavior.
-   [ ] Add clear form validation.
-   [ ] Confirm destructive actions where applicable.
-   [ ] Avoid exposing secrets or internal configuration.
-   [ ] Verify every page after redesign.

**Acceptance criteria**

-   No existing page is unintentionally removed.
-   Existing access controls remain intact.
-   All existing actions behave as before.

------------------------------------------------------------------------

## 9. Phase 5 --- Session State, Caching, and Performance

### Tasks

-   [ ] Audit all current `st.session_state` keys.
-   [ ] Document or standardize keys where needed.
-   [ ] Prevent widget-key collisions.
-   [ ] Preserve relevant inputs across reruns.
-   [ ] Avoid unnecessary clearing of unrelated state.
-   [ ] Review repeated model loading.
-   [ ] Review expensive data transformations.
-   [ ] Use `st.cache_data` only for safe repeatable data operations.
-   [ ] Use `st.cache_resource` only for appropriate reusable resources.
-   [ ] Set cache invalidation/TTL intentionally for changing data.
-   [ ] Ensure cached results cannot leak user-specific or sensitive
    data.
-   [ ] Avoid caching predictions across incompatible inputs or user
    contexts.
-   [ ] Review large table and chart rendering performance.

### Acceptance criteria

-   Session state behaves correctly through normal reruns.
-   Widget keys are unique and stable.
-   Model/resource loading is not repeated unnecessarily.
-   Cached data is safe for its intended scope.
-   No sensitive user data is unintentionally shared through caching.

------------------------------------------------------------------------

## 10. Phase 6 --- Responsive Design and Accessibility

### Responsive tasks

-   [ ] Test desktop layout.
-   [ ] Test tablet layout.
-   [ ] Test mobile/narrow layout.
-   [ ] Stack metric groups when horizontal space is insufficient.
-   [ ] Check navigation at narrow widths.
-   [ ] Check long labels and transaction identifiers.
-   [ ] Check tables and charts for horizontal overflow.
-   [ ] Verify buttons and inputs remain touch-friendly.

### Accessibility tasks

-   [ ] Check text contrast.
-   [ ] Check control contrast.
-   [ ] Verify keyboard navigation.
-   [ ] Verify visible focus indicators.
-   [ ] Verify logical reading and tab order.
-   [ ] Check form labels and help text.
-   [ ] Ensure status is not color-only.
-   [ ] Check chart titles and textual summaries.
-   [ ] Check errors and validation messages.
-   [ ] Respect reduced-motion settings where feasible.

### Acceptance criteria

-   No critical content is clipped at tested viewport sizes.
-   All primary interactions are keyboard-accessible to the extent
    supported by Streamlit.
-   Focus is visible.
-   Essential text meets the intended contrast target.
-   Fraud status remains understandable without color.

------------------------------------------------------------------------

## 11. Phase 7 --- Security and Error Handling Review

### Tasks

-   [ ] Confirm secrets are not hardcoded.
-   [ ] Confirm secrets are not rendered in the UI or logs.
-   [ ] Preserve the project's existing secret-management method.
-   [ ] Validate user inputs and uploaded files.
-   [ ] Preserve existing authorization checks.
-   [ ] Avoid sensitive data in URLs.
-   [ ] Avoid unnecessary storage of sensitive data in session state.
-   [ ] Ensure errors do not reveal credentials, SQL, stack traces, or
    internal paths.
-   [ ] Confirm financial data is not sent to external services unless
    already required and authorized.
-   [ ] Preserve existing data-retention behavior.

### Acceptance criteria

-   No new secret exposure.
-   Upload validation is active.
-   User-facing errors are safe and actionable.
-   Existing access controls and privacy behavior remain intact.

------------------------------------------------------------------------

## 12. Phase 8 --- Regression Testing and Final Verification

Run the documented application command and the existing test suite. Add
targeted tests for new logic where practical.

### Functional regression checklist

-   [ ] Application starts successfully.
-   [ ] All existing pages load.
-   [ ] Navigation works.
-   [ ] Existing prediction flow works with valid inputs.
-   [ ] Invalid prediction inputs are handled.
-   [ ] Prediction output matches the existing service behavior.
-   [ ] CSV upload works with valid files.
-   [ ] Malformed and unsupported files are rejected safely.
-   [ ] Existing filters and search work.
-   [ ] Existing analytics work.
-   [ ] Existing exports work, if present.
-   [ ] Authentication and authorization still work, if present.
-   [ ] Session state behaves correctly.
-   [ ] No backend or model contract has changed unintentionally.

### Visual regression checklist

-   [ ] Consistent dark theme across all pages.
-   [ ] Consistent typography and spacing.
-   [ ] Consistent buttons, inputs, tables, and status badges.
-   [ ] No unexpected layout shifts or overlapping content.
-   [ ] No clipped text.
-   [ ] No unintended horizontal page overflow.
-   [ ] Empty, loading, success, disabled, and error states are handled.
-   [ ] Desktop, tablet, and mobile views have been checked.

### Code quality checklist

-   [ ] No new runtime errors.
-   [ ] No broken imports.
-   [ ] No unnecessary dependency additions.
-   [ ] No hardcoded secrets.
-   [ ] No fabricated metrics or prediction data.
-   [ ] No duplicate model/business logic.
-   [ ] Existing tests pass.
-   [ ] New relevant tests pass.
-   [ ] Documentation is updated.

------------------------------------------------------------------------

## 13. Development Checklist Maintenance

Update the existing `DEVELOPMENT_CHECKLIST.md` throughout the work.

For each task:

-   Mark it complete only after implementation and verification.
-   Keep incomplete tasks unchecked.
-   Record bugs discovered and fixes applied.
-   Record blockers and external dependencies.
-   Preserve unrelated checklist content and project history.
-   Do not claim a page is complete if only its visual shell has been
    built.

If the existing checklist uses a different structure, preserve its
format and add the UI implementation status in the most appropriate
section.

------------------------------------------------------------------------

## 14. Progress Reporting Format

After each phase, provide a concise report using this structure:

``` text
Phase:
Status: Complete / In Progress / Blocked

Implemented:
- ...

Files changed:
- ...

Verification:
- Commands/tests run:
- Results:

Issues or risks:
- ...

Checklist updated:
- Yes / No

Next phase:
- ...
```

Do not report success for checks that were not run. Clearly separate
pre-existing failures from regressions introduced by the redesign.

------------------------------------------------------------------------

## 15. Final Handover

At the end, provide:

1.  Summary of the implemented redesign.
2.  List of pages/components updated.
3.  List of files created or modified.
4.  Dependencies added or changed, with reasons.
5.  Tests and run commands executed.
6.  Functional regression results.
7.  Responsive and accessibility verification results.
8.  Known limitations and remaining tasks.
9.  Confirmation that `DEVELOPMENT_CHECKLIST.md` reflects the verified
    status.

Do not claim production readiness unless the relevant checks have
actually been completed.

------------------------------------------------------------------------

## 16. Definition of Done

The implementation is complete only when:

-   [ ] The existing Streamlit application has been redesigned, not
    replaced.
-   [ ] Every applicable existing page follows the shared visual system.
-   [ ] The filee.sh-inspired visual direction is adapted appropriately.
-   [ ] Existing model and backend functionality remains intact.
-   [ ] All displayed values come from real application data.
-   [ ] Loading, empty, error, disabled, and success states are handled.
-   [ ] Session state and caching have been reviewed.
-   [ ] Desktop, tablet, and mobile layouts have been tested.
-   [ ] Accessibility and security checks have been performed.
-   [ ] Regression tests have been run and results recorded.
-   [ ] `DEVELOPMENT_CHECKLIST.md` is updated accurately.
-   [ ] Remaining limitations are documented.

------------------------------------------------------------------------

## 17. Start Here --- Agent Execution Instruction

Begin with **Phase 0: Repository Audit and Baseline**.

Do not immediately rewrite the frontend. First inspect the actual
repository and read the source-of-truth documents. Produce the
page/feature inventory and implementation plan. Then proceed phase by
phase, verifying each meaningful change before continuing.

Work in the existing project, preserve all existing functionality, and
update `DEVELOPMENT_CHECKLIST.md` as verified work is completed.
