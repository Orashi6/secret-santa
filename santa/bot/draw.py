from __future__ import annotations

import random
import secrets
from typing import Dict, List, Optional, Sequence

CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def generate_game_code(length: int = 6) -> str:
    """Generate a short, human-friendly invite code without ambiguous characters."""
    return "".join(secrets.choice(CODE_ALPHABET) for _ in range(length))


def generate_assignments(
    user_ids: Sequence[int],
    rng: Optional[random.Random] = None,
) -> Dict[int, int]:
    """
    Create a Secret Santa derangement using Sattolo's algorithm (a single random cycle).

    Properties guaranteed:
    - Every participant gives to exactly one other participant.
    - Every participant receives from exactly one other participant.
    - Nobody is assigned to themselves.
    - For 3 or more participants, no two participants are paired solely with each other.
    """
    unique_ids: List[int] = list(user_ids)
    n = len(unique_ids)
    if n < 2:
        raise ValueError("At least 2 participants are required for a Secret Santa draw.")
    if len(set(unique_ids)) != n:
        raise ValueError("Duplicate participant IDs are not allowed.")

    rand = rng if rng is not None else random.SystemRandom()
    order = unique_ids[:]
    rand.shuffle(order)

    assignments: Dict[int, int] = {}
    for idx in range(n):
        santa_id = order[idx]
        recipient_id = order[(idx + 1) % n]
        assignments[santa_id] = recipient_id

    return assignments
