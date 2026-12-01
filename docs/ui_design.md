# AEROGUARD Dashboard UI Design

## Visual direction

The dashboard uses the supplied image only as a broad style reference: a calm dark operations workspace, soft surface layering, rounded panels, muted secondary text and restrained lilac/cyan accents. The example's trading data, brand, labels and layout content are not reused.

## UI changes in the final release

- Dark navy theme with lilac and cyan accents, warm amber for caveats, red/pink for high-severity states and green for system readiness.
- A wide hero panel establishes the product identity, simulation state and key technical capabilities.
- Metric cards, section surfaces and alert cards use large radii, subtle borders and layered gradients rather than sharp rectangular edges.
- The visual evidence gallery is shown as a responsive three-column card grid with frame ID, zone, time, description and observed labels.
- The frame index adds object/description search, zone, type and date filters with a selected-frame preview.
- The analyst response is retained in session state so the answer does not disappear on the next widget rerun.
- A report download button is included in the documentation panel.

## Motion and pointer behavior

- Native CSS transitions provide a small lift and border glow on hover, giving responsive cursor feedback without a custom pointer that can obstruct content.
- On browsers supporting CSS scroll-driven animations, major sections progressively fade and rise into view as the viewer scrolls.
- Browsers without scroll-driven animation retain the hover feedback and standard page rendering.
- `prefers-reduced-motion: reduce` disables the transitions and animations for users who request reduced motion.

## Accessibility and maintainability

- The top content has additional safe-area spacing below Streamlit Community Cloud's floating toolbar, and surfaces use border-box sizing, width constraints and visible overflow to avoid clipped panel edges.
- The technical report opens with an absolute `st.link_button` URL rather than a relative Markdown link, preventing the Community Cloud internal route prefix from corrupting the public PDF URL.
- The implementation keeps Streamlit's native widgets for controls, filters, tables, charts and downloads.
- CSS targets stable keyed container classes for major surfaces and avoids manipulating the DOM with custom JavaScript.
- Status is expressed using text labels as well as color.
- Synthetic display imagery is labelled clearly, and the page footer repeats the prototype, identity-grouping and human-review limitations.
