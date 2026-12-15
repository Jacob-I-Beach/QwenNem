---
name: scoped-file-work
description: Locate and verify a requested project change when files have similar names, multiple versions, or a specific output requirement.
---

Resolve the current project, relative path and requested end state. Inspect nearby candidates if the name alone is ambiguous. For edits, read the original, make the smallest change that fulfills the request, then verify the requested postcondition on disk. A text match can check a label. An exact file digest can establish equality. A behavioral change usually needs an executable test as well. If a check fails, inspect what changed before claiming success.
