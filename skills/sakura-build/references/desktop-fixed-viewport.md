# Reference: Desktop Fixed-Viewport UI Baseline

Load this reference when building desktop apps, sidebars, or embedded tool panels that require a native desktop feel.

## Layout Rules
- Lock outer container height to `100vh` / `100%` of the host panel with `overflow: hidden`; **never allow whole-page vertical scrolling**.
- Split into fixed header/footer bars + independent scrollable inner panes (e.g., fixed-width left list + flexible right detail pane, each with `overflow-y: auto` and `min-h-0`).
- Verify window resize behavior so narrow panels do not trigger horizontal overflow or hidden action buttons.

## Visual Restraint
- Prefer subtle `1px` borders and clear typography hierarchy over heavy drop shadows, neon gradients, or distracting animations.
- Keep list items scannable (max 2 lines per row: status + title on line 1, metadata/tag on line 2).
- Auto-save edits immediately with subtle status feedback instead of forcing repetitive Save clicks.
