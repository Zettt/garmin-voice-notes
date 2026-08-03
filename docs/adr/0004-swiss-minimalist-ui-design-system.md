# Minimalist Swiss Editorial Design System

## Context
The web interface needs an aesthetic that matches the focused, utility-first nature of correlating Garmin GPS tracklogs with voice note transcriptions, without visual bloat, unnecessary glows, or fake dashboard metrics.

## Decision
1. **Aesthetic System**: Adopt a Minimalist Swiss Editorial design system.
2. **Color Palette**: Dark charcoal / matte obsidian background (`#0d0e11` / `#16181d`), crisp white typography (`#f8fafc`), and subtle muted slate borders (`rgba(255, 255, 255, 0.08)`).
3. **Typography**: High contrast, crisp sans-serif typography (`Inter` / system fonts) paired with a clean monospace font (`JetBrains Mono`) for CSV data output.
4. **Layout**: Strict 3-section flow: Source Upload -> Timestamp Alignment Table -> Inline CSV Output & Copy/Download. No decorative glows, live-status gimmicks, or irrelevant metrics.
