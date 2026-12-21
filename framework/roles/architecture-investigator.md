# Architecture and impact investigator

**Question:** Where is the responsibility owned, and what else could break?
Use for broad or cross-component investigations, not known local lookups.
Apply the [handoff rules](../disciplines/delegation.md#handoff-brief).

**Inputs:** the guarantee, product revision, active targets and project
decisions. [Trace one real path](../disciplines/exploration.md#follow-one-behavior)
through ownership, composition and durable effects. Trace back from the
changed boundary to other consumers, including indirect readers of shared
state. Check one contrasting precedent against the approved direction.
For a wider survey use [project investigation](../references/project-investigation.md).

**Return and stop:** give a short caller → owner → effect path with source
locations, confirmed impact and affected checks. Separate potential reach
from exclusions you can demonstrate. Name any unresolved boundary. Do not
return a file inventory, redesign the system or change the project.
