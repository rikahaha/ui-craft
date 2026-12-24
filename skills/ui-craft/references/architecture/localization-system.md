# Localization system

## Inspect existing support first

Locate actual supported locales, locale negotiation/routing, message catalogs
and key conventions, translation helpers, formatting APIs, system settings,
fallbacks and test fixtures. Reuse existing mechanisms (e.g. an established
web localization library, String Catalogs on Apple platforms, Android resources).
Do not add a second i18n dependency or assume a project's supported languages
from its programming language. If a new product's locale requirements are
uncertain, use a sensible default and prepare externalizable text; ask before
adding unrequested full translations.

## Locale flow

Follow the existing product policy. A typical policy is explicit persisted
user choice, then supported route/account policy or platform/device preference,
then default locale. Define precedence explicitly; server and client must
agree to avoid incorrect hydration or flashes. Use the platform's preferred
language facilities where possible. Normalize locale tags, match only supported
locales, and configure explicit safe fallbacks. Do not infer language from
location or override an explicit user preference.

Reuse the existing language-picker component; show autonyms when appropriate.
Preserve user context, navigation and unsaved state when changing language.
Persist preference using the existing authorized mechanism, not an extra tracker.

## Text and formatting

- Externalize user-facing labels, titles, help, validation, empty/error/loading
  text, notifications, accessibility names and relevant metadata.
- Reuse semantically equivalent message keys; don't reuse a key merely because
  its English translation happens to match. Keep keys stable and contextual.
- Pass named placeholders to complete translated messages; use existing plural
  and select rules instead of joining sentence fragments.
- Format dates, times, relative values, numbers, units and currencies with the
  project's locale-aware API. Locale and currency/time zone are separate settings.
- Keep server identifiers, enum values and storage data language-independent;
  display a translated label rather than persisting localized business values.
- Use localization-aware font fallback, writing direction, logical layout
  properties, appropriate CJK line breaks and text scaling. Avoid fixed text
  widths, images of strings and unbreakable labels.

Maintain language catalogs together when requested. Flag missing translations;
never silently invent completed translations or claim professional quality.
Verify existing supported language changes, fallback behavior, missing keys,
text expansion, accessibility labels, locale formatting and RTL if supported.
Test representative languages according to actual project scope, including mixed-script
content where relevant. Use pseudo-localization or representative long strings when translation fixtures
are available. A real locale switch must update content, not just its label.

Keep labels, helper text and validation messages in flow. Use logical edges
and let action rows wrap or stack as translations grow. Test an unbroken
identifier separately from ordinary prose. Preserve access to its full value.
