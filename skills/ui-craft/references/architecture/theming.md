# Theming and token reuse

Find the established theme provider, token files, CSS variables, native styles
and component variants before choosing colors, type or spacing. Reuse semantic
roles such as surface, foreground, border, focus, action and status. Distinguish
primitive palette values, semantic roles and component-specific aliases.

Do not hardcode a new value just to match one screenshot if an existing role
serves it. When a new role is genuinely needed, extend the established token
architecture and validate affected themes and components. Do not edit shared
tokens globally for a single local exception. Preserve native system roles and
accessibility settings where applicable.

Use the existing theme policy: explicit choice or system preference, with a
documented fallback. Persist only through existing authorized settings. Avoid
server/client theme mismatch and update native appearance consistently. Do not
add dark mode as a product feature without scope; when supported, test light,
dark and system modes, all meaningful interaction states and contrast pairs.
Never rely on color alone. Prefer semantic component variants over independent
copies of styling rules.
