# Private server client builds

`.github/workflows/private-client-build.yml` builds a Windows installer and an unsigned iPhone IPA from the same checkout. It uses `NANOMUSE_PRIVATE_RELAY`, a repository Actions variable, as the default HTTPS relay. It never embeds account passwords or provider keys.

Set the variable to an origin such as `https://relay.example.com`. The preparation script rejects HTTP, credentials, paths and query strings. It checks the expected source locations before making build-only replacements and writes the source commit and changed-file hashes into each artifact's manifest.

The workflow checks the original plugin and desktop shell before applying the relay setting, then rebuilds the configured plugin and packages the Windows runtime and installer. Official Windows automatic updates are disabled in this private build so an official update cannot replace the configured installation.

The iOS job compiles native dependencies on macOS, builds the device app with signing disabled, and packages `Payload/Minis.app` as an IPA. That IPA requires the installer's own signing procedure before it can run on an iPhone. This workflow does not publish to TestFlight and does not include Apple signing credentials.

Pushes to the private build branch build Windows. Run the workflow manually with `platform=all` or `platform=ios` when an iOS build is needed; this keeps a Windows retry from repeating the native iOS dependency build.

Artifacts are retained for 14 days. The existing app permission gates remain enabled. The private build changes the default relay, not the system's permission model.
