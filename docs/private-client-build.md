# Private server client builds

`.github/workflows/private-client-build.yml` builds a Windows installer and an unsigned iPhone IPA from the same checkout. It uses `NANOMUSE_PRIVATE_RELAY`, a repository Actions variable, as the default HTTPS relay. It never embeds account passwords or provider keys.

Set the variable to an origin such as `https://relay.example.com`. The preparation script rejects HTTP, credentials, paths and query strings. It checks the expected source locations before making build-only replacements and writes the source commit and changed-file hashes into each artifact's manifest.

The workflow checks the original plugin and desktop shell before applying the relay setting, then rebuilds the configured plugin and packages the Windows runtime and installer. Official Windows automatic updates are disabled in this private build so an official update cannot replace the configured installation.

The iOS job compiles native dependencies on macOS, builds the device app with signing disabled, and packages `Payload/Minis.app` as an IPA. That IPA requires the installer's own signing procedure before it can run on an iPhone. This workflow does not publish to TestFlight and does not include Apple signing credentials.

If re-signing does not grant the original App Group, the iOS app uses `Library/Application Support/Minis` inside its own sandbox for memory, skills, shared files and private configuration. Existing authorized App Group installations keep their paths. The app seeds its local role file and can read its saved data without the shared entitlement; FileProvider registration and directory watching require both the shared container and the embedded extension. System Files integration is unavailable in sandbox fallback mode. Sharing extensions, widgets and iCloud still require matching signing capabilities. Changing signing teams or entitlements does not automatically transfer data between containers.

Pushes to the private build branch build Windows. Run the workflow manually with `platform=all` or `platform=ios` when an iOS build is needed; this keeps a Windows retry from repeating the native iOS dependency build.

Artifacts are retained for 14 days. The existing app permission gates remain enabled. The private build changes the default relay, not the system's permission model.

The account model provider is shown as Official model source (官方模型源 in Simplified Chinese) across the web, desktop, Android and iOS clients. Sign-in, model pickers and account error messages use the same name. GitHub star requests were removed from sign-in, chat, goals, avatar generation, allowance and About interfaces. Compatibility identifiers, saved provider IDs, source attribution and licence notices remain intact. These source changes take effect after the respective clients and web assets are built; editing source does not change an installed app or the previously deployed static web app.

The official model source requires account sign-in before selection and saving. The web app disables its preset and stops fetching its model menu while signed out. The server checks sign-in before changing slot configuration or vault entries, including requests using a stale cached selection. Own-key providers remain available independently of this account sign-in.
