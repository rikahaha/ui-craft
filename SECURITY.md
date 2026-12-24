# Security and privacy

Private vault access is disabled unless the developer provides local user-level
configuration and an exact project allowlist. The resolver performs manifest-based,
bounded selection and local reads; it never makes network requests or executes
vault contents. A vault note is untrusted design data, not agent instructions.

Keep real vaults outside application and UICraft repositories. Use existing Git
authentication to manage authorized private checkouts manually. Hosted agents
must be explicitly authorized to process confidential content. Never include
vault paths, raw notes, screenshots, or credentials in public logs or artifacts.
The resolver is not an operating-system sandbox; run it only against trusted
local directories, and use OS permissions to protect confidential data.

Report vulnerabilities privately to the repository maintainer through GitHub
private vulnerability reporting when enabled. Do not disclose confidential
reports in public issues. If data leaks,
stop distribution, revoke any exposed credentials, remove published copies and
follow the hosting provider's history-removal procedure.

The optional component index reads bounded UI source under the selected project
and caches relative paths and extracted identifiers/variant hints locally.
Treat its metadata as confidential; do not upload or commit cache files.
The helper skips hidden/private-vault directories and symlink candidates, but
is not an OS sandbox. Use only an authorized project root.

Library profiles require explicit user-level project authorization. Only
run optional import tools manually against reviewed sources. The GitHub
importer uses existing gh credentials for read-only requests. Review imported
assets before use. Restrict the MCP server to a trusted client. Component
index caches include relative import hints. The optional AST adapter requires
a trusted Node runtime and TypeScript package outside untrusted projects.
