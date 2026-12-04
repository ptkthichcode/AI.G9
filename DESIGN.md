---
name: Adaptive Study Flow
description: Vietnamese-first campus study workspace organized by a clear semester grid.
colors:
  ink-navy: "#13233F"
  focused-cobalt: "#3157D5"
  focused-cobalt-deep: "#2447B6"
  campus-canvas: "#F7F8FC"
  paper-surface: "#FFFFFF"
  blue-grey-wash: "#EEF2F8"
  muted-panel: "#F2F5FA"
  structural-rule: "#CFD8E7"
  structural-rule-strong: "#AEBBD0"
  supporting-ink: "#43536B"
  muted-ink: "#52627A"
  disabled-light-surface: "#DFE6F1"
  disabled-light-ink: "#52627A"
  restrained-amber: "#7A5815"
  progress-green: "#13715B"
  deadline-red: "#A93647"
  night-campus: "#0D1628"
  night-surface: "#14223A"
  night-ink: "#F2F6FC"
  night-cobalt: "#6D8FFF"
  disabled-night-surface: "#263752"
  disabled-night-ink: "#B8C4D6"
typography:
  display:
    fontFamily: '"Be Vietnam Pro", system-ui, -apple-system, "Segoe UI", sans-serif'
    fontSize: "clamp(2.25rem, 4.7vw, 3.8rem)"
    fontWeight: 800
    lineHeight: 1.04
    letterSpacing: "-0.04em"
  headline:
    fontFamily: '"Be Vietnam Pro", system-ui, -apple-system, "Segoe UI", sans-serif'
    fontSize: "clamp(1.25rem, 2vw, 1.55rem)"
    fontWeight: 800
    lineHeight: 1.25
    letterSpacing: "-0.035em"
  title:
    fontFamily: '"Be Vietnam Pro", system-ui, -apple-system, "Segoe UI", sans-serif'
    fontSize: "1rem"
    fontWeight: 700
    lineHeight: 1.25
    letterSpacing: "-0.015em"
  body:
    fontFamily: '"Be Vietnam Pro", system-ui, -apple-system, "Segoe UI", sans-serif'
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: '"Be Vietnam Pro", system-ui, -apple-system, "Segoe UI", sans-serif'
    fontSize: "0.69rem"
    fontWeight: 600
    lineHeight: 1.35
    letterSpacing: "0.055em"
  navigation:
    fontFamily: '"Be Vietnam Pro", system-ui, -apple-system, "Segoe UI", sans-serif'
    fontSize: "0.78rem"
    fontWeight: 600
    lineHeight: 1.35
    letterSpacing: "-0.01em"
  mono:
    fontFamily: '"IBM Plex Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace'
    fontSize: "34px"
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: "-1px"
rounded:
  progress: "2px"
  code: "5px"
  navigation: "7px"
  control: "8px"
  panel: "10px"
  pill: "999px"
spacing:
  2xs: "4px"
  xs: "8px"
  sm: "12px"
  md: "16px"
  lg: "24px"
  xl: "32px"
  2xl: "44px"
components:
  button-primary:
    backgroundColor: "{colors.focused-cobalt}"
    textColor: "{colors.paper-surface}"
    rounded: "{rounded.control}"
    padding: "10px 16px"
    height: "42px"
  button-primary-hover:
    backgroundColor: "{colors.focused-cobalt-deep}"
    textColor: "{colors.paper-surface}"
  button-secondary:
    backgroundColor: "{colors.paper-surface}"
    textColor: "{colors.ink-navy}"
    rounded: "{rounded.control}"
    padding: "10px 16px"
    height: "42px"
  input:
    backgroundColor: "{colors.paper-surface}"
    textColor: "{colors.ink-navy}"
    typography: "{typography.body}"
    rounded: "{rounded.control}"
    padding: "10px 12px"
    height: "42px"
  navigation-active:
    backgroundColor: "{colors.focused-cobalt}"
    textColor: "{colors.paper-surface}"
    typography: "{typography.navigation}"
    rounded: "{rounded.navigation}"
    height: "40px"
  navigation-inactive:
    backgroundColor: "{colors.ink-navy}"
    textColor: "{colors.structural-rule-strong}"
    typography: "{typography.navigation}"
    rounded: "{rounded.navigation}"
    height: "40px"
  workspace-panel:
    backgroundColor: "{colors.paper-surface}"
    textColor: "{colors.ink-navy}"
    rounded: "{rounded.panel}"
    padding: "18px 24px"
  active-task:
    backgroundColor: "{colors.blue-grey-wash}"
    textColor: "{colors.ink-navy}"
    rounded: "{rounded.control}"
    padding: "17px 18px"
  status-code:
    backgroundColor: "{colors.paper-surface}"
    textColor: "{colors.muted-ink}"
    typography: "{typography.label}"
    rounded: "{rounded.code}"
    padding: "7px 10px"
---

# Design System: Adaptive Study Flow

## Overview

**Creative North Star: "The Campus Grid"**

The Campus Grid treats Adaptive Study Flow as a working academic environment: bright paper-like surfaces sit inside an ink-navy shell, while cobalt marks the one study action that deserves attention now. Its semester-grid logic is structural rather than decorative—rules, aligned lanes, compact codes, tabular figures, and a measured spacing rhythm make a dense planning product feel legible and accountable.

The system is Vietnamese-first, typographic, and intentionally free of institutional logos or photography. A small code-native open-book mark gives the shell an academic cue without pretending to represent a real school. It rejects the generic purple SaaS pattern of giving every fact the same soft card treatment. Hierarchy comes from scale, grid position, tonal contrast, and a precise active-task focus treatment; supporting plans, source material, AI guidance, and administration remain calm and subordinate.

**Key Characteristics:**

- Academic, precise, and workmanlike rather than playful or gamified.
- Ink navy and focused cobalt carry identity; blue-grey structure carries density.
- Square-to-medium corners, thin rules, compact codes, and tabular numerals.
- Light and dark modes preserve semantic roles instead of merely inverting color.
- Provider popovers, segmented controls, and disabled planning fields keep explicit, testable contrast in both themes.
- Motion is short, functional, and always paired with a reduced-motion fallback.

## Colors

The palette reads like a contemporary campus timetable: sober ink, clean paper, quiet blue-grey structure, and small semantic signals reserved for action, time, progress, and risk.

### Primary

- **Focused Cobalt** (`focused-cobalt`): primary actions, active navigation, progress fills, selection, and visible keyboard emphasis.
- **Deep Focus Cobalt** (`focused-cobalt-deep`): hover states and strong linked text where the base cobalt needs additional contrast.
- **Ink Navy** (`ink-navy`): the brand shell, code-like surfaces, and highest-emphasis light-mode text.

### Secondary

- **Restrained Amber** (`restrained-amber`): time-sensitive warnings and feasibility locks; it signals urgency without competing with the primary action.
- **Progress Green** (`progress-green`): completed work, positive checkout states, and established streaks.
- **Deadline Red** (`deadline-red`): overdue, destructive, and failed states only.

### Neutral

- **Campus Canvas** (`campus-canvas`): the light-mode page field.
- **Paper Surface** (`paper-surface`): inputs, panels, cards, and the primary reading surface.
- **Blue-Grey Wash** (`blue-grey-wash`) and **Muted Panel** (`muted-panel`): secondary regions and low-emphasis grouping.
- **Structural Rule** (`structural-rule`) and **Strong Structural Rule** (`structural-rule-strong`): grid lines, borders, dividers, and inactive control edges.
- **Supporting Ink** (`supporting-ink`) and **Muted Ink** (`muted-ink`): supporting copy, metadata, and captions.
- **Night Campus**, **Night Surface**, **Night Ink**, and **Night Cobalt** (`night-campus`, `night-surface`, `night-ink`, `night-cobalt`): the dark-mode semantic counterparts for canvas, surface, text, and focus.
- **Disabled Light Surface / Ink** (`disabled-light-surface`, `disabled-light-ink`) and **Disabled Night Surface / Ink** (`disabled-night-surface`, `disabled-night-ink`): opaque, theme-specific pairs for unavailable buttons, segmented choices, and date/time fields; they preserve a minimum text contrast above 4.5:1 without implying interactivity.

### Named Rules

**The One Active Lane Rule.** Cobalt identifies the current action or selected state; never distribute it across unrelated panels as decoration.

**The Semantic Signal Rule.** Amber means time or feasibility, green means progress or completion, and red means danger or overdue work; do not swap these roles.

**The Theme Parity Rule.** Dark mode preserves hierarchy and semantic meaning rather than applying a mechanical color inversion.

**The Operational Contrast Rule.** Provider popover triggers and bodies, `stButtonGroup` segmented choices, and disabled date/time fields use explicit foreground/background pairs in both themes. Nested labels, icons, and input parts inherit the control foreground; disabled controls stay at full opacity.

## Typography

**Display Font:** Be Vietnam Pro (with system UI fallbacks)

**Body Font:** Be Vietnam Pro (with system UI fallbacks)

**Label/Mono Font:** IBM Plex Mono (with native monospace fallbacks)

**Character:** Be Vietnam Pro keeps Vietnamese interface text compact, open, and authoritative across long planning flows. IBM Plex Mono turns time, dates, metrics, and codes into stable academic instruments with tabular alignment.

### Hierarchy

- **Display** (800, fluid 2.25–3.8rem, 1.04): major step and workspace statements; keep lines short and balanced.
- **Headline** (800, fluid 1.25–1.55rem, 1.25): brand and major region headings.
- **Title** (700, 1rem, 1.25): cards, active tasks, and compact section headings.
- **Body** (400, 1rem, 1.5): instructions, generated study content, form help, and assistant responses.
- **Label** (600, 0.69rem, 0.055em): uppercase table headings and compact state codes.
- **Mono** (700, 34px, 1.2): focus timers and prominent tabular metrics.

### Named Rules

**The Instrumented Number Rule.** Dates, times, durations, progress numbers, and metrics use the mono stack with tabular numerals.

**The Short Display Rule.** Display type announces one decision or priority; it does not carry paragraph-length content.

## Layout

The desktop shell is a centered workspace capped at 1480px, with 2.75rem side padding and a full-bleed navy brand/navigation band. The semester-grid hero uses a 48px modular background and a short cobalt edge marker; below it, the working view places a wider task lane beside a quieter assistant rail. Internal panels follow an 8px-based rhythm, with 18–26px responsive padding for dense operational content.

At 900px, outer padding contracts to 1.2rem, the hero grid tightens to 36px, and large type scales down. At 640px, the subtitle yields, brand controls wrap, navigation becomes a two-column touch grid, interactive controls reach at least 44px, and task metadata stacks instead of compressing. The layout preserves source order and native Streamlit behavior at every width.

**The Priority-First Grid Rule.** The current study task occupies the strongest lane; plans, reading, assistant context, and administration remain visible without matching its visual weight.

**The Full-Bleed Shell Rule.** Brand and navigation span the viewport, while study content returns to the centered workspace grid.

## Elevation & Depth

Depth is a restrained hybrid of tonal layering, thin structural borders, and soft navy-tinted shadows. Most controls and messages stay flat; elevation belongs to the hero, major workspace panels, the selected tier, and the active task. This keeps dense study information grounded while allowing the one current action to lift.

### Shadow Vocabulary

- **Navigation Action** (`0 7px 18px rgba(20, 45, 110, 0.25)`): the active navigation choice inside the navy shell.
- **Panel Low** (`0 10px 30px rgba(24, 45, 85, 0.055)`): ordinary bordered Streamlit containers.
- **Workspace** (`0 16px 42px rgba(24, 45, 85, 0.07)`): the two primary working columns.
- **Hero** (`0 18px 50px rgba(24, 45, 85, 0.09)`): the semester-grid lead region.
- **Interactive Hover** (`0 8px 20px rgba(24, 45, 85, 0.10)`): a short lift on actionable controls.
- **Active Focus** (`0 16px 34px rgba(49, 87, 213, 0.12)`): the current task lane and selected study tier.

### Named Rules

**The Flat Message Rule.** Chat messages, secondary controls, and compact status elements use tone and border rather than shadow.

**The Earned Lift Rule.** A shadow must communicate hierarchy, selection, or interaction; it is never ambient decoration.

## Shapes

The form language is square-to-medium: 8px is the default control and container corner, 10px is reserved for lead panels, 7px keeps navigation compact, and 5px marks codes and status tags. Progress tracks use a precise 2px radius, while fully rounded pills are limited to truly pill-shaped selectors or streak markers. Borders are one pixel by default and become a two-pixel cobalt edge only for selected or active study states.

**The Radius Ceiling Rule.** Operational cards stop at medium corners; large soft bubbles do not belong in the Campus Grid.

## Components

### Buttons

- **Shape:** compact rectangular controls with medium corners (8px) and a 42px minimum height; mobile navigation reaches 44px.
- **Primary:** focused cobalt with white text, bold labeling, and 10px × 16px internal padding.
- **Hover / Focus:** hover shifts to deep cobalt, lifts by 1px, and gains a short shadow; keyboard focus uses a 3px cobalt ring with a 3px offset.
- **Secondary:** paper surface, ink text, and a strong blue-grey border; hover moves to the blue-grey surface tone.
- **Disabled:** remains opaque and readable using the disabled semantic surface and text colors.

### Chips

- **Style:** compact status codes use a 5–6px radius, 1px semantic border, uppercase labeling, and tight padding.
- **State:** selection may use cobalt wash and border; success, warning, and danger variants retain their fixed semantic meanings.

### Cards / Containers

- **Corner Style:** 8px for working cards and 9–10px for major panels.
- **Background:** paper surfaces lead; blue-grey washes separate assistant and secondary regions.
- **Shadow Strategy:** flat for ordinary content, low elevation for major panels, and active-focus elevation only for the selected lane.
- **Border:** one-pixel structural rules; active cards use a two-pixel cobalt border.
- **Internal Padding:** compact content uses 14–18px; major workspace panels use a fluid 18–26px range.

### Inputs / Fields

- **Style:** paper input surface, strong structural border, 8px corners, and native Streamlit interaction semantics.
- **Focus:** visible 3px cobalt-border outline with 3px offset; caret and selection use cobalt.
- **Error / Disabled:** semantic text and borders remain readable. Disabled date and time inputs style both the outer field host and nested group, spinbutton, label, icon, and calendar button from the disabled surface/ink pair; `opacity: 1`, inherited `currentColor`, and text-fill parity prevent browser or Streamlit defaults from fading either theme.

### Navigation

Navigation sits inside the ink-navy shell above a 5px cobalt rule. Inactive choices are transparent with cool blue-grey text and borders; the active choice fills with cobalt and white text. Buttons wrap into a two-column touch grid below 640px.

### Brand Header

The brand header uses a true full-bleed navy field while keeping its content aligned to the centered workspace grid. A 50px cobalt open-book mark, a faint timetable grid, and a compact two-line lockup provide the study cue. The mark is decorative, authored as inline SVG, and scales to 44px on small screens. The shell uses paint overflow rather than viewport-width layout offsets, so it does not clip the title or introduce horizontal scrolling.

### Provider Popover

The provider trigger remains a high-contrast navy-shell control: pale text and icon on a dark blue field, with a lighter border and a distinct hover field. The detached popover body returns to the active theme's surface, text, border, and input tokens; nested text and icons inherit the local foreground so Streamlit's inline colors cannot weaken contrast.

### Segmented Controls

Segmented controls support both Streamlit's legacy `stSegmentedControl` and current `stButtonGroup` rendering. Unselected choices use the theme surface and primary text, selected choices use the accent/on-accent pair, and unavailable unselected choices use the disabled surface/ink pair. Labels inherit `currentColor`, and every state remains fully opaque in light and dark modes.

### Campus Grid Hero

The lead region combines a subtle 48px rule grid, blue-grey/cobalt wash, a thin structural border, one short cobalt edge marker, and a tightly set display statement. It establishes the system's academic character without photography or illustration.

### Active Task Lane

The current task aligns its label, title, goal, progress track, and primary action as one unit. A two-pixel cobalt border, soft cobalt wash, low focus shadow, and 520ms focus sweep distinguish it from preview and completed tasks; reduced-motion mode collapses the animation to an effectively static state.

### AI Study Message

Assistant messages are flat, bordered, and compact on a muted surface. User messages shift to the cobalt wash, while metadata remains quiet and responses preserve a generous reading line-height.

## Do's and Don'ts

### Do:

- **Do** make the next useful study action the strongest visual lane.
- **Do** preserve Vietnamese readability with Be Vietnam Pro and generous body line-height.
- **Do** use IBM Plex Mono for times, dates, durations, metrics, and compact codes.
- **Do** keep semantic state colors stable across light and dark modes.
- **Do** verify provider popovers, segmented controls, and disabled date/time fields against their theme-specific foreground/background pairs, including nested text and icons.
- **Do** preserve visible keyboard focus, native Streamlit semantics, and reduced-motion behavior.

### Don't:

- **Don't** turn every fact into an equally weighted rounded card.
- **Don't** use cobalt as ambient decoration or let multiple actions appear primary at once.
- **Don't** introduce purple SaaS gradients, oversized bubble corners, decorative illustration, or unsupported institutional branding.
- **Don't** use amber, green, or red outside their time, progress, and danger meanings.
- **Don't** hide dense study information behind hover-only or animation-only affordances.
