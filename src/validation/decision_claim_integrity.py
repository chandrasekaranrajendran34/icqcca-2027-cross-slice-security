"""Decision, explanation-claim and evidence-reference integrity checks."""

from src.validation.record_integrity import parse_utc, unique_ids


def validate_decision_claim_integrity(
    episodes, windows, decisions, claims, evidence_ids
):
    if not unique_ids(episodes, "episode_id"):
        return False, "Episode IDs missing or duplicated"

    if not unique_ids(windows, "window_id"):
        return False, "Window IDs missing or duplicated"

    if not unique_ids(decisions, "decision_id"):
        return False, "Decision IDs missing or duplicated"

    if not unique_ids(claims, "claim_id"):
        return False, "Claim IDs missing or duplicated"

    if not isinstance(evidence_ids, (list, tuple, set)):
        return False, "Invalid evidence ID registry"

    evidence_ids = list(evidence_ids)

    if any(not isinstance(x, str) or not x for x in evidence_ids):
        return False, "Invalid evidence ID"

    if len(evidence_ids) != len(set(evidence_ids)):
        return False, "Duplicate evidence ID"

    episode_map = {x["episode_id"]: x for x in episodes}
    window_map = {x["window_id"]: x for x in windows}
    decision_map = {}

    for item in decisions:
        episode_id = item.get("episode_id")

        if not isinstance(episode_id, str) or not episode_id:
            return False, "Invalid decision episode reference"

        if episode_id not in episode_map:
            return False, "Decision references unknown episode"

        if parse_utc(item.get("decision_time_utc")) is None:
            return False, "Invalid decision timestamp"

        window_id = item.get("window_id")

        if window_id is not None and (
            not isinstance(window_id, str) or not window_id
        ):
            return False, "Invalid decision window reference"

        if window_id is not None:
            window = window_map.get(window_id)

            if window is None:
                return False, "Decision references unknown window"

            if window.get("episode_id") != episode_id:
                return False, "Decision window belongs to another episode"

        source = item.get("source_slice_id")
        target = item.get("target_slice_id")

        if source is not None and (
            not isinstance(source, str) or not source
        ):
            return False, "Invalid decision source slice reference"

        if target is not None and (
            not isinstance(target, str) or not target
        ):
            return False, "Invalid decision target slice reference"

        if source is not None and target is not None and source == target:
            return False, "Decision source and target must differ"

        refs = item.get("evidence_refs")

        if not isinstance(refs, list):
            return False, "Decision evidence_refs must be a list"

        for ref in refs:
            if not isinstance(ref, str) or not ref:
                return False, "Invalid decision evidence reference"
            if ref not in evidence_ids:
                return False, "Unknown decision evidence reference"

        decision_map[item["decision_id"]] = item

    for claim in claims:
        claim_decision_id = claim.get("decision_id")

        if not isinstance(claim_decision_id, str) or not claim_decision_id:
            return False, "Invalid claim decision reference"

        decision = decision_map.get(claim_decision_id)

        if decision is None:
            return False, "Claim references unknown decision"

        if claim.get("episode_id") != decision.get("episode_id"):
            return False, "Claim episode does not match decision"

        refs = claim.get("evidence_refs")

        if not isinstance(refs, list):
            return False, "Claim evidence_refs must be a list"

        for ref in refs:
            if not isinstance(ref, str) or not ref:
                return False, "Invalid claim evidence reference"
            if ref not in evidence_ids:
                return False, "Unknown claim evidence reference"

    return True, "Decision, claim and evidence integrity valid"
