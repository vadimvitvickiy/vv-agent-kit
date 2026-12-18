# 1. One owner for progression

[Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)
contrasts prescribed workflows with decisions made dynamically. Here the stable
part is authority and the outcome to achieve; the variable part is which
specialist can answer the next question. A dispatcher would duplicate the
host, while a trigger list alone leaves completion ambiguous.

## Decision and audit

The request owns scope. `developing-changes` owns progression during changes.
A specialty can be entered directly: investigation returns a supported cause,
design a recommendation, review findings. None authorizes the next activity.
The caller reconciles evidence and changes only the assumption it contradicts.
A merged result needs separate integration authority. No permanent controller.

Trace: a changed cache contract leads to design, preservation checks and a
correction. When a delayed response still breaks it, return to the failing
boundary, not to onboarding. A reviewer given only staging returns findings
about staging, not every untracked file. For a local change, [Git status](https://git-scm.com/docs/git-status)
can expose new files absent from a diff. The earlier command could therefore
call new work empty. Review now checks the selected scope first, uses optional
read-only delegation and keeps missing independence visible at integration.

This checks who makes each decision. It does not show how often a model obeys it.
