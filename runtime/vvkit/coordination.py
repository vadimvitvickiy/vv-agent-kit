"""Describe who acts next and which evidence supports a workflow decision."""


def decision(step, *, local):
    """Derive policy from the validated state, never from a worker's proposal."""
    if step == "complete":
        proof = "test-receipt" if local else "fixture-answer"
        return dict(owner=None, kind="complete", evidence=proof)
    if step == "stop":
        return dict(owner=None, kind="stop", evidence=None)
    if step == "reconcile":
        return dict(owner="coordinator", kind="reconcile", evidence="existing-attempt")
    if local:
        owner, kind, evidence = {
            "review": ("reviewer", "propose", "git-changes"),
            "inspect": ("coordinator", "judge", "checked-report"),
            "test": ("verifier", "check", "test-receipt"),
        }[step]
        return dict(owner=owner, kind=kind, evidence=evidence)
    evidence = {"preview": "approved-route", "restore_profile": "original-route",
                "consider_fresh": "failed-fixture"}[step]
    return dict(owner="coordinator", kind="authorize", evidence=evidence)
