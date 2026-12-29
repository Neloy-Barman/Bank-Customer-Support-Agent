# Project Instructions

## Sources of truth
- Read `PRD.md` before planning or implementing a feature. Treat it as the primary source of product requirements.
- Read relevant approved OpenSpec specifications and `FEATURE_MAP.md` before changing existing functionality.
- If these sources conflict or leave an important gap, explain the issue and ask the user before making a consequential decision.

## Direct implementation mode
- When the developer gives concrete steps or a clear implementation request and asks you to start working, implement it directly. Do not force a planning, discovery or OpenSpec proposal cycle first.
- Check the request against `PRD.md`, relevant approved specifications, existing architecture and the current code. If there is no material conflict or blocking ambiguity, proceed with the smallest reasonable change.
- Do not expand the scope, perform broad refactoring or optimize unrelated code. The developer may choose to optimize later.
- If you find a material conflict, explain it briefly, recommend a resolution and ask the developer how to proceed. Do not silently choose between conflicting requirements. Continue with independent, non-conflicting work when it can safely be separated.
- Use OpenSpec planning when the developer asks for it, or suggest it when the work is broad, cross-cutting or difficult to implement safely as a direct change. Do not switch workflows without the developer's agreement.
- Record direct implementation work in the root `dev-implementation.md`. Keep the record concise and factual: request or outcome, important files or areas changed, tests actually run and their results, and any remaining manual checks. Update the relevant existing entry instead of duplicating it. This file is a development record, not a second PRD or a substitute for the non-technical changelog.

## Writing and documentation
- Write Markdown in plain English. Keep it short, direct and free of repeated or unnecessary detail.
- Prioritize functional requirements and observable behavior over cosmetic or low-value details.
- Create and maintain a root-level `FEATURE_MAP.md`, derived from `PRD.md`. Give each feature a short description; do not put implementation steps or task checklists in it.
- If a feature is too large to deliver as one demonstrable outcome, suggest smaller demoable phases. Discuss them with the developer and get approval before changing the feature map.
- Create and maintain a root-level `USER_INSTRUCTIONS.md`. After implementing a feature, add concise, practical steps for the user to test the new or changed functionality, including expected results.
- Always create and maintain a root-level `USER_GUIDE.md`. Keep it short and concise with start-to-finish run commands and checks so the user can test each implementation, including expected results.
- Do not add docstrings (`""" """`) until explicitly asked for. Keep code minimal and focused on functionality.
- Create and maintain a root-level `CHANGELOG.md` with short, non-technical descriptions of completed changes.
- Create and maintain a root-level `dev-implementation.md` for concise records of work performed directly without an OpenSpec change.
- Do not duplicate the PRD or OpenSpec specifications in other documents.

## Requirements and planning
- Do not invent requirements or silently decide important missing details. Ask the developer about gaps, ambiguities and conflicts before proceeding when they affect functionality, architecture, data or dependencies.
- Suggest relevant primary user scenarios and potential edge cases for the developer's review before adding them to specifications.
- Treat suggested scenarios and edge cases as proposals only. Document them only after the developer approves them.
- Keep the feature map at feature level. Put implementation tasks only in the relevant OpenSpec change's `tasks.md`.

## Implementation and dependencies
- Follow approved specifications and task checklists when using OpenSpec. Keep tasks small enough to implement and verify, but avoid trivial task fragmentation.
- Add each new dependency to the correct manifest (for example, `requirements.txt` or `package.json`) and update the relevant lockfile when the package manager uses one.
- Whenever a dependency manifest changes, rerun the appropriate install or sync command using the project's existing package manager and documented workflow.
- Implement one logical unit at a time and run the relevant functional tests before marking its task complete.
- Do not mark code complete merely because it was generated. Record actual test results and identify any manual checks still required.
- After feature implementation, update `USER_GUIDE.md`, `USER_INSTRUCTIONS.md` and `CHANGELOG.md`. Update `FEATURE_MAP.md` only when an approved scope, phase or dependency change affects it.
- For direct implementation work, also update `dev-implementation.md` as described above.

## Completion
- Prioritize passing functional tests for approved requirements and scenarios.
- Clearly separate automated test results from manual user verification.
- Never claim a feature is tested, verified or complete without supporting evidence.
