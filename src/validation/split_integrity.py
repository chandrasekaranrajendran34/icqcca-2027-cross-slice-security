"""Group-level dataset split isolation checks."""

from src.validation.record_integrity import unique_ids


VALID_PARTITIONS = {
    "TRAIN",
    "VALIDATION",
    "TEST",
    "HELD_OUT",
}


def validate_split_integrity(episodes, split_records):
    """Validate episode references and group isolation per split version."""

    if not unique_ids(episodes, "episode_id"):
        return False, "Episode IDs missing or duplicated"

    if not unique_ids(split_records, "split_record_id"):
        return False, "Split record IDs missing or duplicated"

    episode_map = {
        item["episode_id"]: item for item in episodes
    }

    seen_episode_versions = set()
    group_partitions = {}

    for record in split_records:
        episode_id = record.get("episode_id")
        group_id = record.get("group_id")
        partition = record.get("partition")
        version = record.get("split_version")

        if not isinstance(episode_id, str) or not episode_id:
            return False, "Invalid split episode reference"

        if episode_id not in episode_map:
            return False, "Split references unknown episode"

        if not isinstance(group_id, str) or not group_id:
            return False, "Invalid split group ID"

        if not isinstance(version, str) or not version:
            return False, "Invalid split version"

        if not isinstance(partition, str) or partition not in VALID_PARTITIONS:
            return False, "Invalid split partition"

        episode = episode_map[episode_id]

        if episode.get("group_id") != group_id:
            return False, "Split group does not match episode registry"

        episode_version_key = (version, episode_id)

        if episode_version_key in seen_episode_versions:
            return False, "Duplicate episode assignment in split version"

        seen_episode_versions.add(episode_version_key)

        group_version_key = (version, group_id)
        existing_partition = group_partitions.get(group_version_key)

        if existing_partition is not None and existing_partition != partition:
            return False, "Group assigned to multiple partitions"

        group_partitions[group_version_key] = partition

    return True, "Split group isolation valid"
