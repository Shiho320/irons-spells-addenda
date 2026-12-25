# Contributing

> Language: [简体中文](CONTRIBUTING.md) | English

Thanks for contributing. Please read the following conventions before opening an issue or a pull request.

## Development environment

- **JDK 21**
- The build uses the Gradle wrapper bundled with the repository (9.2.1); you do not need to install Gradle separately.
- Prepare the compile-time dependencies before your first build:

  ```powershell
  powershell -ExecutionPolicy Bypass -File .\setup-libs.ps1 -ModsDir 'D:\your-modpack\mods'
  ```

  This copies the Iron's Spells, Iron's Lib, Curios, GeckoLib, PlayerAnimator and JEI jars into `libs/`.
  JEI is an optional runtime dependency used only for information-page compatibility, but its API is required at compile time; these jars are neither committed to the repository nor bundled with releases.
- Python 3.10+ is only needed to modify resource generators or validators:

  ```powershell
  pip install -r tools/requirements.txt
  ```

## Before submitting

1. Run `.\gradlew.bat build`.
2. Run the validation scripts listed in the README:
   - `python -B tools/validate_assets.py --jar build/libs/<artifact>.jar`
   - `python -B tools/validate_ender_scepter.py --jar build/libs/<artifact>.jar`
   - `python -B tools/validate_deepseek_staff.py`
   - `python -B tools/validate_gpt_staff.py`
   - `python -B tools/validate_gemini_staff.py`
   - `python -B tools/validate_weave_staff_blank.py`
3. If you changed models or textures, attach the offline previews from `docs/preview/` or in-game screenshots.

## Pull request contents

- Describe the changed item IDs, resource paths, and how you verified them;
- Open an issue to discuss large resource changes first;
- Do not commit `build/`, `run/`, `.work/`, or `libs/*.jar`;
- Do not commit models, textures, or code extracted from Iron's Spells;
- Do not commit `docs/art/ai_chan_ref/` (local design sheets, already in `.gitignore`);
- Do not commit `docs/art/pure_white_witch_ref/` (unreleased content for the Pure White Finale series; spoiler prevention, already in `.gitignore`).

## Coding conventions

- Namespace `irons_spells_addenda`, Java package `com.ironpatch.ironsspells`;
- All files use UTF-8;
- Dynamic staff parts use the hybrid "`builtin/entity` shell + baked body + BEWLR" approach; do not introduce GeckoLib;
- Item IDs never change across versions; balance changes go through `StaffTier` or attribute components;
- Prefer `tools/generate_*.py` for resources; read the corresponding generator before hand-editing JSON / PNG files.

## Reporting bugs

Please include:

- The mod version (for example, `irons_spells_addenda-1.21.1-1.1.1-hotfix.jar`);
- The versions of Iron's Spells, Iron's Lib, Curios, GeckoLib, and PlayerAnimator;
- The NeoForge / Minecraft version;
- `latest.log` or the `crash-report`;
- Steps to reproduce and the expected behavior.

## Maintainers: committing and pushing

The repository includes a one-step push script, `push.ps1`:

```powershell
# Only check which files would be committed; do not commit or push
.\push.ps1 -DryRun

# Commit and push to origin/main (when origin is configured)
.\push.ps1 -Message "chore: ..."

# First-time repository setup: create a Private repository and push
.\push.ps1 -Repo <your-username>/irons-spells-addenda -CreateRepo
```

The script uses a Private repository by default; add `-Public` to make it public. It rejects `build/`, `run/`, `.work/`,
`libs/*.jar`, `docs/art/ai_chan_ref/`, assets extracted from Iron's, and files larger than 50 MB.

## License

- Code, data, build and tooling scripts, and documentation: MIT + No Capture License (MITNC-1.1, SPDX: `LicenseRef-MITNC-1.1`), see [LICENSE](LICENSE);
- Art assets: All Rights Reserved, see [LICENSE-ASSETS](LICENSE-ASSETS).

> **MITNC-1.1 important restrictions**
>
> This repository uses the MIT + No Capture License 1.1: it is a source-available license, not an OSI-approved open-source license, and it grants rights such as copying, modification, and distribution only to parties that are not Excluded Parties. An Excluded Party is any public or private entity whose Controlled Group trains, post-trains, or commissions a general-purpose or foundation AI model on publicly available third-party works and, for that model, its family, or successors: (i) blocks or materially degrades lawful scientific, software, defensive security, or AI/ML research for the public by policy, classifier, or capability cap while keeping an internal or privileged model free of that restriction or cap; or (ii) offers or deploys a general-purpose frontier model or capability tier only to an invitation-only, discretionarily vetted, government-selected, or exclusive partner group while withholding substantially equivalent capabilities from the public on practically obtainable, non-discriminatory published terms. Related personnel and covered intermediaries under Section 2(a)(B) are also Excluded Parties; Section 2(b) provides safe harbors.
> Excluded Parties and any crawler, pipeline, evaluation harness, model, or service run by or for an Excluded Party have no right to access, copy, scrape, ingest, train on, post-train on, reinforce on, distill from, evaluate, benchmark, generate synthetic data from, modify, distribute, or use this repository's Covered Artifacts; no licensee or data intermediary may sublicense, transfer, sell, curate, or knowingly supply Covered Artifacts to an Excluded Party either. An independent non-Excluded licensee may send the Work to a third-party AI service for its own non-Excluded purposes, but that service may only perform ephemeral session-scoped inference, transient prompt caching, and legally required security and abuse logging; it may not retain the Work or use it for any other Excluded Use (Section 2(d)). See Section 2 of [LICENSE](LICENSE) (NO CAPTURE EXCLUSION AND RESERVATION OF RIGHTS) for the full definitions, conditions, and reservation of rights.
>
> **Special note for developers**
>
> **Anthropic is an Excluded Party. Do not use Claude models, Claude Code, or other models or products developed by Anthropic to develop, contribute to, or redistribute this repository.** If a pull request shows signs that these models or products were used, it will be rejected outright. The scope of Excluded Parties will be updated in real time as circumstances evolve.
>
> **Restrictions on AI crawlers run by Claude Agent and its subagents**
>
> This repository does not grant Claude or Anthropic AI agents or AI crawlers permission to access, read, crawl, scrape, copy, index, train on, evaluate, or use its contents. This restriction applies to Claude, Claude Code, a Claude Agent (top-level agent) built with the Claude Agent SDK and its subagents, Claude Managed Agents, and any other AI agent or crawler provided or controlled by Anthropic. Requests to access or collect data made or relayed by these parties will be refused by this repository. This paragraph applies only to the Anthropic products named above and their AI crawlers; it does not target other AI tools, which remain subject to the terms of [LICENSE](LICENSE).

By submitting a pull request, you agree that your contribution is distributed under the licenses above.
