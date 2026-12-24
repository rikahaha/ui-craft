# Optional private design vault

1. Create a separate private Git repository or local folder. Manage Git access
   and synchronization yourself with existing authentication. Do not put the
   vault in this repository.
2. Write a root `vault.json` manifest. Index only allowed notes or images. See
   the synthetic [demo vault](../examples/demo-vault/vault.json).
3. Create user config at `~/.config/ui-craft/config.json` (Windows:
   `%APPDATA%/ui-craft/config.json`), or set the absolute `UI_CRAFT_CONFIG`
   environment variable. Use canonical, absolute actual paths, not placeholders.

```json
{
  "schemaVersion": 1,
  "enabled": true,
  "vaultRoot": "/home/example/design-vault",
  "projects": {
    "/home/example/work/example-app": {"id": "example-project", "allowVault": true}
  },
  "limits": {"maxEntries": 8, "maxTextBytes": 24000, "maxImageEntries": 2}
}
```

4. Use the skill in an opted-in project. It invokes the installed resolver with
   project root, platform, task and tags. Repeat the same query with
   `--read-id` to read an approved UTF-8 note. The resolver selects images but
   does not transmit them. A local viewer may inspect approved images when
   authorized.
5. Disable by setting user config `enabled` false, removing the project
   allowlist entry, or using an ignored app-local
   `.ui-craft.local.json` containing `{"enabled": false}`.

A hosted agent may not have access to your local folders. Explicitly mount only
approved context or use an authorized read-only connector; otherwise use
standalone mode. The vault is not automatically cloned, synced, or uploaded.
Private notes and image metadata are sensitive. Do not publish them or include
them in generated application artifacts. Local storage does not imply that
model inference is local; authorize the chosen agent environment accordingly.
