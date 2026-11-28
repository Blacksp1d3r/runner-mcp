# KOP | Eigenaar: Blacksp1d3r | Project: Runner-MCP | Programma: F35 | Aangemaakt in versie: 0.1.210 | Datum: 2026-11-28 | Doel: exact primitive phase boundaries
"""Local private phase boundary, not a remote exploit or live authority."""
from dataclasses import replace

import pytest

from test_bounded_maintenance_promotion import (
    BINDING,
    CANDIDATE,
    HELD,
    LINEAGE,
    OLD,
    ORIGINAL,
    Authority,
    Host,
    execute,
    obs,
)

from runner_mcp.bounded_maintenance_executor import (
    BoundedMaintenanceExecutor,
    Outcome,
    Phase,
    Request,
)


class EqualityAlias(str):
    def __eq__(self, other):
        return True

    def __ne__(self, other):
        return False


class EqualityObject:
    def __eq__(self, other):
        return True

    def __ne__(self, other):
        return False


def alias_digest():
    return EqualityAlias("e" * 64)


@pytest.mark.parametrize("field", ["operation", "owner", "topology_revision", "target", "manager", "plan_digest", "receipt_digest", "candidate_readiness", "original_release", "candidate_release", "ready_release", "ready_receipt", "original_generation"])
def test_request_binding_alias_cannot_match_canonical_owner(field):
    host = Host(obs(ORIGINAL, OLD))
    authority = Authority([Phase.STOP_ORIGINAL])
    if field.endswith("_release"):
        if field == "original_release":
            altered = replace(BINDING, original=replace(BINDING.original, artifact_digest=alias_digest()))
        elif field == "candidate_release":
            altered = replace(BINDING, candidate=replace(BINDING.candidate, artifact_digest=alias_digest()))
        else:
            altered = replace(BINDING, promotion=replace(BINDING.promotion, ready=replace(BINDING.promotion.ready, artifact_digest=alias_digest())))
    elif field == "ready_receipt":
        altered = replace(BINDING, promotion=replace(BINDING.promotion, receipt_digest=alias_digest()))
    elif field == "original_generation":
        altered = replace(BINDING, original_generation=replace(OLD, boot=EqualityAlias("foreign")))
    else:
        value = alias_digest() if field.endswith("digest") else EqualityAlias("foreign")
        altered = replace(BINDING, **{field: value})
    executor = BoundedMaintenanceExecutor(binding=BINDING, host=host, authority=authority)
    result = executor.execute(Request(altered, Phase.STOP_ORIGINAL, host.state, OLD))
    assert result.state == "BLOCKED" and not host.calls and not authority.used and host.reads == 0


@pytest.mark.parametrize("field", ["owner", "plan_digest", "candidate_readiness"])
def test_constructor_requires_exact_binding_primitives(field):
    host = Host(obs(ORIGINAL, OLD))
    val = alias_digest() if field == "plan_digest" else EqualityAlias("foreign")
    with pytest.raises(ValueError, match="invalid private maintenance binding"):
        BoundedMaintenanceExecutor(binding=replace(BINDING, **{field: val}), host=host)


def corrupted(observation, field):
    if field == "generation":
        return replace(observation, generation=replace(observation.generation, boot=EqualityAlias("foreign")))
    if field == "custody":
        return replace(observation, custody=replace(observation.custody, receipt_digest=alias_digest()))
    if field in ("selector_digest", "artifact_digest"):
        return replace(observation, **{field: alias_digest()})
    if field == "nonstring":
        return replace(observation, readiness=EqualityObject())
    return replace(observation, **{field: EqualityAlias("foreign")})


ACTIVE_FIELDS = ["target", "manager", "boot", "selector_digest", "artifact_digest", "generation", "custody", "listener", "state", "readiness", "nonstring"]
STOP_FIELDS = ["target", "manager", "boot", "selector_digest", "custody", "listener", "state", "readiness", "nonstring"]


@pytest.mark.parametrize("field", ACTIVE_FIELDS)
def test_malformed_expected_observation_rejected_before_authority(field):
    host = Host(obs(ORIGINAL, OLD))
    authority = Authority([Phase.STOP_ORIGINAL])
    result = execute(host, authority, Phase.STOP_ORIGINAL, OLD, lineage=None, before=corrupted(host.state, field))
    assert result.state == "BLOCKED" and not host.calls and not authority.used and host.reads == 0


@pytest.mark.parametrize("field", ACTIVE_FIELDS)
def test_malformed_actual_preimage_cannot_equal_expected(field):
    canonical = obs(ORIGINAL, OLD)
    host = Host(corrupted(canonical, field))
    authority = Authority([Phase.STOP_ORIGINAL])
    result = execute(host, authority, Phase.STOP_ORIGINAL, OLD, lineage=None, before=canonical)
    assert result.state == "BLOCKED" and not host.calls


@pytest.mark.parametrize("field", STOP_FIELDS)
def test_malformed_post_stop_is_hold(field):
    host = Host(obs(ORIGINAL, OLD))
    authority = Authority([Phase.STOP_ORIGINAL])
    original_stop = host.stop

    def stop():
        original_stop()
        host.state = corrupted(host.state, field)

    host.stop = stop
    result = execute(host, authority, Phase.STOP_ORIGINAL, OLD, lineage=None)
    assert result.state == "HOLD" and result.attempted is True and result.after is None
    assert host.calls == ["stop"]


@pytest.mark.parametrize("field", ACTIVE_FIELDS)
def test_malformed_post_start_is_hold(field):
    host = Host(obs(ORIGINAL), absent=(OLD,))
    authority = Authority([Phase.START_CANDIDATE])
    original_start = host.start

    def start():
        original_start()
        host.state = corrupted(host.state, field)

    host.start = start
    result = execute(host, authority, Phase.START_CANDIDATE, OLD, lineage=None)
    assert result.state == "HOLD" and result.attempted is True and result.after is None
    assert host.calls == ["select-held", "reload", "start"]


@pytest.mark.parametrize("field", ["state", "reason", "attempted", "after"])
def test_noncanonical_durable_receipt_cannot_match_local_result(field):
    host = Host(obs(ORIGINAL, OLD))

    class ReturnAlias(Authority):
        def execute_once(self, request, action):
            result = super().execute_once(request, action)
            if field == "after":
                return replace(result, after=corrupted(result.after, "target"))
            val = EqualityObject() if field == "attempted" else EqualityAlias("foreign")
            return replace(result, **{field: val})

    result = execute(host, ReturnAlias([Phase.STOP_ORIGINAL]), Phase.STOP_ORIGINAL, OLD, lineage=None)
    assert result.state == "HOLD" and result.attempted is True and result.after is None
    assert host.calls == ["stop"]


def test_noncanonical_no_callback_denial_reason_is_hold():
    host = Host(obs(ORIGINAL, OLD))

    class NoCallback:
        def execute_once(self, request, action):
            return Outcome("BLOCKED", EqualityAlias("foreign"))

    result = execute(host, NoCallback(), Phase.STOP_ORIGINAL, OLD, lineage=None)
    assert result.state == "HOLD" and result.attempted is True and not host.calls


@pytest.mark.parametrize("field", ["prior_receipt_digest", "held_generation"])
def test_promotion_lineage_alias_rejected_before_authority(field):
    host = Host(obs(CANDIDATE, HELD), absent=(OLD,))
    authority = Authority([Phase.STOP_HELD_FOR_PROMOTION])
    val = alias_digest() if field == "prior_receipt_digest" else replace(HELD, boot=EqualityAlias("foreign"))
    result = execute(host, authority, Phase.STOP_HELD_FOR_PROMOTION, HELD, lineage=replace(LINEAGE, **{field: val}))
    assert result.state == "BLOCKED" and not host.calls and not authority.used
