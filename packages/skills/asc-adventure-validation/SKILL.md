---
name: asc-adventure-validation
description: "Check scoped encounter references, map labels, clues, keys, gates and transitions; report uncertainties and do not silently repair the adventure."
---

# Adventure validation
Inventory scoped encounter IDs and references, required items/clues, gates, transitions and optional branches. Mark each dependency as explicit source fact, inference or proposal. Treat missing descriptions and map-only labels differently from missing rooms. Check endpoints, duplicate IDs, map/text mismatches, prerequisites, mutually exclusive conditions, progression loops and possible softlocks. The support engine checks duplicate IDs, missing map/text IDs and dangling dependency endpoints only; it does not establish reachability or solve adventure state. Model traversable edges, conditions, item consumption and alternate routes before claiming reachability; distinguish map topology from clue relationships. Produce issue severity, source span, evidence, proposed correction and approval status. Preserve contradictions in the source until approved.
