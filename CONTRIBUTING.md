# Contribution guide

Write public-facing documentation, source comments, commit messages, and examples
in English. Add design knowledge that is transferable rather than prescribing a
single aesthetic. Each rule should describe the problem, a practical alternative,
and how to verify the result.

Use original or appropriately licensed assets. Never include private reference
files, paths, credentials, or identifying metadata. Only synthetic vaults belong
in this repository. Preserve existing platform conventions and project scope.

Run `python -m unittest discover -s tests -v` and add tests for resolver changes.
For visual claims, provide actual screen/state/viewport evidence and explain what
was not verified. Do not assert accessibility compliance from automated tests alone.

Use the existing Architecture, Design, or Verification reference for a topic
before adding another document. Keep the skill entry point short and route
new references explicitly. Treat skill assets as read-only templates.
