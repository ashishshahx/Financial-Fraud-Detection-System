# Streamlit Frontend Development Guide

## AI-Based Financial Fraud Detection System

> Purpose: This document is the implementation guide for developing and
> refining the Streamlit frontend of the existing AI-Based Financial
> Fraud Detection System. It defines the UI direction,
> Streamlit-specific implementation rules, functional expectations,
> accessibility requirements, and verification workflow.

------------------------------------------------------------------------

## 1. Project Objective

Build a polished, responsive, professional financial-security SaaS
interface using **Streamlit**.

Use [filee.sh](https://filee.sh/) as visual inspiration for its dark
visual atmosphere, restrained violet accents, clean surfaces,
typography, spacing, and subtle motion. Adapt these principles to a
financial fraud detection application; do not copy the reference site's
branding or page layout.

The frontend must make the existing fraud-detection functionality easy
to understand and operate. Visual improvements must not break, replace,
or bypass existing backend services, machine-learning models, prediction
logic, API integrations, authentication, or data processing.

### Product experience goals

-   Professional, trustworthy, data-focused interface.
-   Dark-first visual design with near-black surfaces and restrained
    violet accents.
-   Clear hierarchy for fraud risk, transaction information, and model
    outputs.
-   Consistent navigation and reusable UI patterns.
-   Fast interactions and sensible loading feedback.
-   Usable on desktop, tablet, and mobile-sized screens.
-   No generic template appearance or unnecessary decoration.

------------------------------------------------------------------------

## 2. Mandatory Pre-Implementation Audit

Before changing code, inspect the complete existing repository.

1.  Read `AGENT.md` and all relevant project instructions.
2.  Read `DEVELOPMENT_CHECKLIST.md`, feature contracts, requirements,
    and other current project documentation.
3.  Inspect the current Streamlit entry point and every page/module.
4.  Identify the current Python version, dependencies, Streamlit
    version, and run command.
5.  Trace how the frontend currently calls prediction, preprocessing,
    analytics, database, and file-processing code.
6.  Identify existing session-state keys, caching, navigation, and
    component patterns.
7.  Record all existing user-facing features, inputs, outputs,
    validations, and error states.
8.  Run the application before editing, if the environment permits, and
    record existing errors.
9.  Review `https://filee.sh/` for visual inspiration when browser
    access is available. If it is unavailable, use the design direction
    in this document and do not claim to have inspected the live site.
10. Prepare a short implementation plan and list any uncertainties
    before making structural changes.

Do not assume that a page or feature exists merely because it is listed
in this guide. Confirm it in the repository and preserve the actual
implemented feature set.

------------------------------------------------------------------------

## 3. Design Foundations

### 3.1 Visual direction

Use a premium dark SaaS visual language:

-   Near-black application background.
-   Dark charcoal and subtle purple-tinted surfaces.
-   Violet or purple as the primary accent.
-   Soft lavender for secondary emphasis.
-   Off-white primary text and muted grey secondary text.
-   Thin, low-contrast borders.
-   Restrained shadows and glow.
-   Consistent corner radii.
-   Comfortable whitespace without wasting space.
-   Clear tables and data visualizations.

Avoid strong neon effects, excessive gradients, oversized headings,
decorative clutter, and excessive nested cards.

### 3.2 Suggested semantic color tokens

Centralize these values in one theme/style module. Treat the values
below as starting points and adjust them after checking contrast in the
running application.

  -----------------------------------------------------------------------
  Token                   Suggested value         Usage
  ----------------------- ----------------------- -----------------------
  `APP_BG`                `#08080D`               Main application
                                                  background

  `SURFACE`               `#14131C`               Cards, sidebar, panels

  `SURFACE_RAISED`        `#1B1925`               Dialog-like or elevated
                                                  surfaces

  `ACCENT`                `#8177E8`               Primary actions and
                                                  selected states

  `ACCENT_HOVER`          `#958CF2`               Hover and emphasis

  `ACCENT_SOFT`           `#C9C4FF`               Secondary accent text

  `TEXT_PRIMARY`          `#F2F1F7`               Main text

  `TEXT_SECONDARY`        `#B8B5C5`               Supporting text

  `TEXT_MUTED`            `#8F8B9D`               Metadata; never use for
                                                  essential low-contrast
                                                  text

  `BORDER`                `#302D3B`               Subtle separators

  `SUCCESS`               `#36B37E`               Successful/legitimate
                                                  status

  `WARNING`               `#E5A84B`               Warning or review
                                                  status

  `DANGER`                `#E36B75`               Fraud/critical status

  `INFO`                  `#6FA8E8`               Informational status
  -----------------------------------------------------------------------

Do not communicate fraud risk using color alone. Always pair color with
a text label, icon, or other clear indicator.

### 3.3 Typography

-   Prefer Inter where it is available and can be bundled or loaded
    reliably.
-   Provide a sensible system-font fallback.
-   Use a consistent type scale for page titles, section headings, body
    text, labels, captions, and table content.
-   Keep dense transaction data readable.
-   Avoid using tiny text for important values or status labels.
-   Use tabular numerals for financial amounts and metrics where
    supported.

### 3.4 Shape, spacing, and motion

-   Use a consistent radius scale, approximately 8--22px.
-   Use a small, repeatable spacing scale rather than arbitrary margins.
-   Prefer subtle borders over heavy shadows.
-   Keep transitions around 200--350ms for ordinary interactions.
-   Use longer motion only for deliberate page-level or background
    effects.
-   Respect reduced-motion preferences where the implementation
    mechanism supports it.

------------------------------------------------------------------------

## 4. Streamlit Application Architecture

Follow the architecture already present in the repository. Do not
reorganize the project merely to match this example. If a restructuring
is genuinely needed, explain the reason and migrate incrementally.

A possible structure, only if compatible with the existing codebase:

``` text
project/
├── app.py
├── pages/
│   ├── dashboard.py
│   ├── transactions.py
│   ├── prediction.py
│   ├── bulk_upload.py
│   ├── analytics.py
│   └── settings.py
├── components/
│   ├── navigation.py
│   ├── metric_cards.py
│   ├── charts.py
│   ├── tables.py
│   ├── status_badges.py
│   └── feedback.py
├── services/
│   └── existing_service_adapters.py
├── utils/
│   ├── session_state.py
│   ├── formatting.py
│   └── validation.py
├── styles/
│   └── theme.py
├── assets/
├── tests/
└── requirements.txt
```

### Architecture rules

-   Keep UI rendering separate from business logic and model inference.
-   Reuse existing service functions rather than duplicating prediction
    or preprocessing logic.
-   Keep formatting, validation, navigation, and reusable UI components
    in appropriate modules.
-   Avoid one enormous `app.py`.
-   Avoid circular imports.
-   Keep dependencies explicit and documented.
-   Do not create a second implementation of an existing backend
    capability.

### Streamlit-specific rules

-   Use supported Streamlit APIs for the installed version.
-   Prefer Streamlit's native layout, forms, widgets, navigation, and
    status elements where practical.
-   Use custom CSS only for visual styling that Streamlit's native
    options cannot achieve.
-   Scope CSS selectors carefully. Avoid brittle selectors based on
    generated class names or DOM structure that can change between
    Streamlit releases.
-   Do not hide Streamlit branding, controls, errors, or accessibility
    elements through broad CSS selectors.
-   Avoid injecting JavaScript or manipulating Streamlit's internal DOM.
-   Use custom components only when a real interaction or visual
    requirement cannot be met reliably with native Streamlit components.
-   Confirm compatibility before adding or upgrading packages.

------------------------------------------------------------------------

## 5. Global Application Shell

### 5.1 Navigation

Create a consistent navigation experience using the navigation approach
supported by the installed Streamlit version.

Navigation should:

-   Show clear page names and recognizable icons.
-   Indicate the active page.
-   Keep related features grouped logically.
-   Avoid ambiguous labels.
-   Preserve direct navigation to every existing page.
-   Work at narrow viewport widths.
-   Avoid duplicating navigation controls across pages.

Suggested sections, subject to the actual existing routes:

-   Overview
-   Transactions
-   Fraud Prediction
-   Bulk Analysis / CSV Upload
-   Analytics & Reports
-   Settings

Do not add non-functional navigation items.

### 5.2 Page header

Each page should have:

-   A concise title.
-   A short explanation where it helps users understand the page.
-   Relevant page-level actions.
-   Consistent alignment and spacing.

Avoid repeating the same explanatory paragraph on every page.

### 5.3 Main content

-   Use columns only when they improve information grouping.
-   Avoid excessive card nesting.
-   Align related metrics and charts consistently.
-   Allow tables and charts to use available width.
-   Prevent horizontal overflow on smaller screens.
-   Keep the most important information near the top.

------------------------------------------------------------------------

## 6. Page-Level UI Requirements

Implement only the pages and features that exist in the current project.
Preserve their current behavior.

### 6.1 Dashboard

Where supported by the existing application, present:

-   Total transaction count.
-   Fraudulent transaction count.
-   Legitimate transaction count.
-   Fraud rate.
-   Recent transaction activity.
-   Relevant model or processing indicators.
-   Existing trend charts or summaries.

Requirements:

-   Metrics must come from real application data.
-   Do not invent values or hardcode demo statistics.
-   Clearly label the time period and data scope.
-   Handle zero records and unavailable data.
-   Use restrained chart colors and readable axes.
-   Do not imply that a model is live or healthy unless the application
    verifies it.

### 6.2 Transaction Management

Where available, provide:

-   Search and supported filters.
-   Readable transaction table.
-   Clear fraud/legitimate/review status.
-   Consistent amount and date formatting.
-   Pagination or a suitable data-display strategy for large datasets.
-   Transaction detail view if supported.

Requirements:

-   Preserve the original transaction identifiers and values.
-   Do not silently drop rows or alter source data.
-   Handle missing values explicitly.
-   Keep table columns understandable.
-   Provide a useful empty state when no records match the filters.

### 6.3 Single Transaction Prediction

Where available, provide:

-   Clearly labeled inputs.
-   Input constraints and validation.
-   Helpful descriptions for technical fields.
-   A clear prediction action.
-   Loading/progress feedback.
-   Result classification.
-   Fraud probability or score only if the backend actually returns it.
-   Explanation or contributing factors only if supported by the
    model/service.

Requirements:

-   Preserve the existing feature names, order, encoding, scaling, and
    preprocessing contract.
-   Never reimplement model preprocessing in the UI.
-   Do not invent a probability or confidence score.
-   Clearly distinguish model output from explanatory UI text.
-   Keep the entered values available after a rerun when appropriate.

### 6.4 CSV / Bulk Upload

Where available, provide:

-   File uploader with accepted file types and size constraints.
-   Expected schema or downloadable sample only if the project supports
    it.
-   File name and basic file information.
-   Validation feedback.
-   Processing progress.
-   Summary of processed, rejected, and failed records.
-   Results preview and existing export options.

Requirements:

-   Validate file type, size, required columns, and data types.
-   Do not trust uploaded filenames or file contents.
-   Do not execute uploaded content.
-   Do not silently modify the uploaded data.
-   Handle empty files, malformed files, duplicate records, and
    unsupported schemas.
-   Do not claim that processing is complete before it succeeds.

### 6.5 Analytics and Reports

Where available, provide:

-   Consistent chart styling.
-   Clear titles, units, legends, and date ranges.
-   Filters that reflect the actual dataset.
-   Summary metrics that reconcile with displayed data.
-   Existing report/export capabilities.

Do not add charts that imply unsupported model performance or business
conclusions.

### 6.6 Authentication, Settings, and Other Pages

If these pages exist:

-   Preserve authentication and authorization behavior.
-   Do not expose secrets or internal configuration.
-   Use clear form labels and validation.
-   Confirm destructive actions before execution.
-   Keep settings changes explicit and provide feedback only after
    success.

------------------------------------------------------------------------

## 7. Streamlit State, Caching, and Performance

### 7.1 Session state

Use `st.session_state` deliberately.

-   Define and document stable session-state keys.
-   Initialize state safely.
-   Avoid resetting user input on every rerun.
-   Avoid storing large datasets or sensitive information unnecessarily.
-   Clear only the state related to an action when appropriate.
-   Prevent widget key collisions across pages and repeated components.

### 7.2 Caching

Use Streamlit caching only where its behavior is appropriate.

-   Use `st.cache_data` for repeatable data operations where cached
    results are safe.
-   Use `st.cache_resource` for reusable resources such as model objects
    or database connections when appropriate.
-   Set cache invalidation/TTL intentionally for changing data.
-   Do not cache user-specific or sensitive data in a way that could
    leak it between sessions.
-   Do not cache mutable objects without understanding mutation
    behavior.
-   Do not cache prediction outputs if doing so could return results for
    the wrong input or user context.

### 7.3 Performance

-   Avoid unnecessary repeated model loading.
-   Avoid recomputing expensive transformations on every rerun.
-   Use pagination, sampling, or aggregation for large visualizations
    where appropriate.
-   Keep charts responsive.
-   Avoid loading unused assets and libraries.
-   Measure performance before introducing complex optimizations.

------------------------------------------------------------------------

## 8. Interaction and Component States

Every interactive component must have intentional behavior for the
states that apply to it:

  -----------------------------------------------------------------------
  State                               Expected behavior
  ----------------------------------- -----------------------------------
  Default                             Clear label, value, and visual
                                      hierarchy

  Hover                               Subtle pointer feedback where
                                      supported

  Focus                               Visible keyboard focus

  Active                              Clear selected/pressed state

  Disabled                            Visually distinct and
                                      non-interactive

  Loading                             Progress feedback; prevent
                                      accidental duplicate submission
                                      where appropriate

  Error                               Clear, actionable message

  Empty                               Explain what is missing and what
                                      the user can do next

  Success                             Confirm only after the operation
                                      succeeds
  -----------------------------------------------------------------------

### Forms and buttons

-   Use `st.form` for groups of inputs that should submit together.
-   Use descriptive action labels such as "Run prediction" or "Process
    CSV".
-   Avoid vague labels such as "Go" or "Click".
-   Prevent duplicate expensive actions where appropriate.
-   Preserve validation feedback after submission.
-   Use confirmation for destructive or irreversible actions.

### Loading and feedback

Use Streamlit status/progress APIs where appropriate.

-   Show progress for long-running tasks when measurable progress
    exists.
-   Use a spinner when progress cannot be measured.
-   Show success only after successful completion.
-   Show errors in user-friendly language.
-   Keep technical details in logs rather than exposing secrets or stack
    traces in the UI.

------------------------------------------------------------------------

## 9. Charts and Data Visualization

Use the charting library already present in the project unless a change
is justified.

-   Use chart types that fit the data.
-   Label axes and units.
-   Use readable legends and tooltips.
-   Keep color meanings consistent across pages.
-   Use the danger color for fraud-related critical information, but
    pair it with labels.
-   Avoid 3D charts and decorative visualizations.
-   Handle missing, empty, and highly skewed data.
-   Ensure displayed totals match the underlying filtered dataset.
-   Do not imply causation from correlation or unsupported conclusions.

------------------------------------------------------------------------

## 10. Responsive Design

Streamlit layouts should adapt to available width.

### Desktop

-   Use a balanced content width.
-   Keep navigation easy to scan.
-   Use columns for related metrics and panels.
-   Avoid excessive whitespace and oversized cards.

### Tablet

-   Reduce the number of side-by-side columns.
-   Allow metric groups to wrap.
-   Keep controls and labels readable.
-   Ensure charts and tables remain usable.

### Mobile

-   Stack content vertically.
-   Avoid relying on wide multi-column layouts.
-   Keep buttons and inputs touch-friendly.
-   Avoid clipped labels and horizontal page overflow.
-   Ensure navigation remains accessible.
-   Allow tables to use a deliberate compact or scrollable presentation.

Test the actual rendered application at representative viewport sizes.
Do not assume that Streamlit's responsive behavior alone solves every
layout issue.

------------------------------------------------------------------------

## 11. Accessibility and Usability

Target WCAG 2.2 AA principles to the extent supported by the
application.

-   Maintain sufficient text and UI contrast.
-   Use visible focus indicators.
-   Ensure keyboard navigation for interactive controls.
-   Use meaningful labels and help text.
-   Do not rely on color alone for risk or status.
-   Use descriptive chart titles and summaries.
-   Provide useful error messages.
-   Preserve logical reading and tab order.
-   Use icons with text labels where icon meaning may be unclear.
-   Avoid rapid, distracting animations.
-   Respect reduced-motion preferences where feasible.

Verify accessibility in the rendered application; do not assume that
native components automatically make the whole page accessible.

------------------------------------------------------------------------

## 12. Security and Data Handling

This application processes financial transaction data. UI work must not
weaken existing security controls.

-   Never expose API keys, passwords, tokens, database credentials, or
    environment variables.
-   Never print secrets into the UI or logs.
-   Keep secrets in the project's established secure configuration
    mechanism.
-   Validate uploaded files and user inputs.
-   Enforce existing authorization checks.
-   Avoid placing sensitive transaction data in URLs.
-   Do not store sensitive values in session state longer than
    necessary.
-   Do not send financial data to external services unless the existing
    product explicitly requires and authorizes it.
-   Use safe error messages that do not reveal internal paths, SQL,
    stack traces, or credentials.
-   Preserve existing data-retention and privacy behavior.

------------------------------------------------------------------------

## 13. Content and Tone

Use concise, neutral, professional language.

Prefer: - "Run prediction" - "Upload transaction file" - "Fraud
detected" - "No transactions found" - "Unable to process file. Check the
required columns and try again." - "Prediction completed"

Avoid: - Vague button labels. - Unexplained technical jargon. - Overly
promotional copy. - Claims such as "100% accurate" unless independently
established and approved. - Unsupported statements about model
confidence or fraud certainty.

Use "predicted as fraudulent" when describing a model classification
rather than presenting the model result as a confirmed real-world fraud
event.

------------------------------------------------------------------------

## 14. Prohibited Implementations

Do not:

-   Replace the existing application with a static mockup.
-   Remove existing pages or features to simplify the redesign.
-   Hardcode dashboard statistics or prediction results.
-   Duplicate model preprocessing or business logic in the UI.
-   Break existing API contracts.
-   Add fake loading progress or fake success messages.
-   Add navigation links that lead nowhere.
-   Use excessive CSS overrides or brittle DOM selectors.
-   Inject arbitrary JavaScript into Streamlit's internal page
    structure.
-   Add dependencies without checking compatibility and necessity.
-   expose secrets, raw stack traces, or sensitive financial
    information.
-   Mark unverified work as complete.
-   Claim responsive or accessibility compliance without testing.

------------------------------------------------------------------------

## 15. Testing and Verification

After implementation, run the project using its documented command and
verify the following.

### Functional checks

-   [ ] Application starts without errors.
-   [ ] All existing pages are reachable.
-   [ ] Navigation works.
-   [ ] Existing prediction flow works with valid input.
-   [ ] Invalid input produces useful validation feedback.
-   [ ] Existing CSV upload flow works.
-   [ ] Invalid and malformed files are handled safely.
-   [ ] Existing filters and search work.
-   [ ] Existing exports work, if present.
-   [ ] Session state behaves correctly across reruns.
-   [ ] Backend and model integrations remain intact.

### Visual checks

-   [ ] Dark theme is consistent across pages.
-   [ ] Typography hierarchy is consistent.
-   [ ] Accent colors are restrained and consistent.
-   [ ] Cards, buttons, inputs, and tables use consistent styling.
-   [ ] No clipped text or overlapping components.
-   [ ] No unnecessary horizontal overflow.
-   [ ] Empty, loading, success, and error states are styled.
-   [ ] Desktop, tablet, and mobile layouts are checked.

### Quality checks

-   [ ] No new console or runtime errors.
-   [ ] No broken imports.
-   [ ] No unnecessary dependencies.
-   [ ] No secrets in source code or logs.
-   [ ] Accessibility checks are performed.
-   [ ] Existing tests pass.
-   [ ] New UI logic has appropriate tests where practical.
-   [ ] Documentation and dependency files are updated if needed.

------------------------------------------------------------------------

## 16. Development Checklist Updates

Update the existing `DEVELOPMENT_CHECKLIST.md` as work progresses.

Record:

-   Audit completed.
-   Existing pages and functionality identified.
-   Design tokens and theme implemented.
-   Shared components implemented.
-   Each page redesigned.
-   Streamlit state and caching reviewed.
-   Responsive behavior verified.
-   Accessibility checks performed.
-   Existing prediction and upload flows retested.
-   Bugs found and fixed.
-   Remaining issues and blockers.

Use the checklist's existing format. Do not replace unrelated project
history or mark tasks complete without verification.

------------------------------------------------------------------------

## 17. Required Implementation Workflow

Follow this sequence:

### Phase 1 --- Audit

Inspect the repository, documentation, existing Streamlit pages,
services, dependencies, and current behavior. Prepare an implementation
plan.

### Phase 2 --- Theme and Foundations

Create centralized design tokens and establish the global dark theme.
Verify contrast and basic rendering before migrating pages.

### Phase 3 --- Shared Components

Build reusable navigation, page headers, metric displays, status
indicators, feedback patterns, and other components required by the
actual application.

### Phase 4 --- Page-by-Page Redesign

Migrate existing pages incrementally. After each page, verify its
functionality and visual consistency.

### Phase 5 --- Responsive and Accessibility Refinement

Test multiple viewport sizes, keyboard behavior, focus visibility,
contrast, and content overflow.

### Phase 6 --- Regression Testing

Run the complete application and retest prediction, upload, filtering,
analytics, authentication, and other existing workflows.

### Phase 7 --- Documentation

Update `DEVELOPMENT_CHECKLIST.md` and any relevant setup or
implementation documentation.

------------------------------------------------------------------------

## 18. Final Definition of Done

The Streamlit frontend redesign is complete only when:

1.  All applicable existing pages use a consistent design system.
2.  The visual direction is recognizably inspired by filee.sh without
    copying its identity.
3.  Existing application features and backend integrations remain
    functional.
4.  Real data is used; no fake metrics or prediction outputs are
    introduced.
5.  Loading, empty, error, disabled, and success states are handled
    appropriately.
6.  Desktop, tablet, and mobile layouts have been checked.
7.  Accessibility and security requirements have been reviewed.
8.  The application runs without new errors.
9.  The development checklist accurately reflects completed and pending
    work.

**Final instruction to the coding agent:** Work directly in the existing
repository. Audit first, plan the changes, and then implement them
incrementally. Prioritize functional correctness, visual consistency,
maintainability, accessibility, and performance. Do not stop at a
dashboard mockup; complete and verify the applicable existing Streamlit
frontend.
