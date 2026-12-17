---
name: vvkit-applying-architecture-principles
description: "Use when a feature changes module boundaries or shared behavior, when deciding whether to refactor, or when reviewing abstraction and dependency trade-offs."
---

# Applying architecture principles

Start with one requirement and a caller that depends on it. Trace the normal
path and one failure path. Identify the rule that must hold, its current owner,
and which other callers would need to change if that rule changed tomorrow.
Respect existing architecture decisions and the scope of the assignment.

## Find the boundary

**Decomposition** divides a problem into responsibilities that can be understood
and tested separately. For a retrying write, distinguish deciding whether to
retry, committing the operation once, and reporting the outcome.

**Modularisation** puts a stable interface around a decision likely to change.
Keep related behavior together and hide details that would couple consumers
to the implementation. A caller can supply an operation ID and receive a
commit result without knowing the storage engine or its uniqueness mechanism.
A helper inside an existing module may be enough.

## Check SOLID against a real caller

| Principle | What to check | Example |
|-|-|-|
| Single responsibility | Which independent changes would force edits to this unit? Keep policy owned by the people who define it. | A log format change should leave retry eligibility untouched. |
| Open/closed | Where variation already exists, can a supported case be added without editing unrelated consumers? | Add a storage adapter behind an existing commit contract. Keep a small closed set of cases explicit. |
| Liskov substitution | Can every implementation accept the same valid inputs and preserve promised results, errors and side effects? | Replay the same operation against each store. A substitute that inserts twice breaks the contract. |
| Interface segregation | Can a consumer depend only on capabilities it uses? | Give a status view read access without making it implement or receive deletion operations. |
| Dependency inversion | Does business policy depend on a capability it needs, with infrastructure supplying the implementation? | Supply a commit function to the retry policy. Keep database construction at the composition boundary. |

These checks apply to functions, protocols and modules as well as classes.
Introduce a new interface only when it protects a concrete contract or isolates
a dependency that matters to the current work.

## Resolve DRY and YAGNI together

**DRY (Don't Repeat Yourself)** gives a fact or rule one authoritative owner.
Ask whether a policy change must update both sites for the same reason.
Interactive saves and background replay must agree on operation identity,
so keep that rule at the write boundary. A preview cache may use similar
keys but expire independently. Combining those policies couples their changes.

**YAGNI (You Aren't Gonna Need It)** defers capabilities without a present
requirement. Fixing duplicate commits today justifies a common write boundary.
A generic registry for hypothetical storage engines adds an untested extension
point. Preserve the existing contract and defer the registry.

## Make a decision

- **Extend** when the current owner can support the change without weakening
  an existing contract. Name the smallest change and the caller check.
- **Refactor first** when adding the feature directly would split an invariant,
  break substitution or create a concrete dependency problem. Capture existing
  behavior with a regression case. Verify the structural change separately,
  then implement and test the new behavior.
- **Defer** unrelated cleanup. Record the observed cost and the condition that
  would justify revisiting it. Avoid adding work for speculative reuse.

For a design, give the boundary, decision, rationale, regression case and
observable evidence. In the retry example, lose an acknowledgment and replay.
Expect two attempts, one committed record and correlated traces without private
payloads. Also test two distinct IDs with identical content to catch overreach.

For a review, cite the affected caller, location, triggering change, consequence
and smallest correction. Keep style preferences separate. A read-only reviewer
reports the evidence and leaves implementation to the assigned writer.

## Further reading

- [Parnas on decomposition and information hiding](https://www.cs.lafayette.edu/~gexia/cs301/resources/parnas.html)
- [University of Toronto course notes on SOLID, section 8](https://www.cs.toronto.edu/~wei/assets/pdf/CSC207.pdf)
- [Microsoft on architectural principles and accidental duplication](https://learn.microsoft.com/en-us/dotnet/architecture/modern-web-apps-azure/architectural-principles)
- [Fowler on YAGNI and the cost of speculative features](https://martinfowler.com/bliki/Yagni.html)
