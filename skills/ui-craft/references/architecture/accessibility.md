# Accessibility architecture

For relevant web interfaces target WCAG 2.2 AA and verify applicable criteria;
native apps use platform accessibility equivalents. Reuse semantic controls and
existing accessibility APIs, not a parallel accessibility layer.

- Semantics: meaningful names, roles, values and states, landmarks, headings,
  reading order and error/status announcements; avoid redundant announcements.
- Input: keyboard/touch/pointer and assistive technology; visible unobscured
  focus, logical traversal, appropriate targets, equivalent alternatives to
  gesture-only or hover-only actions. Preserve platform Back and keyboard behavior.
- Focus ownership: restore focus after temporary overlays, route changes or
  removal to a valid logical target; do not trap focus outside modal semantics.
  See references/architecture/overlay-architecture.md.
- Adaptation: text scaling, zoom, contrast, non-color status indicators,
  reduced motion, direction and long labels; avoid clipping essential controls.
- Media: useful alternatives for meaningful imagery and appropriate captions
  or transcripts for relevant media; decorative content stays nonessential.

Verify representative flows with actual keyboard or assistive technology when
possible, not screenshots alone. Automated checks cannot establish compliance.
Use references/verification/component-testing.md for test evidence and report
unavailable manual checks.
