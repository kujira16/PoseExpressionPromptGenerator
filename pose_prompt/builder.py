"""Turns the node's dropdown values into one natural English prompt."""

import random
import re

from . import options

NONE = "none"
RANDOM = "random"

# How many slots each "+" group can grow to.
MAX_POSES = 4
MAX_EXPRESSIONS = 3
MAX_LIGHTS = 3


def choices(category: dict) -> list[str]:
    """Dropdown entries for a category: none, random, then the labels."""
    return [NONE, RANDOM, *category.keys()]


def _pick(category: dict, label: str, seed: int, slot: str) -> str | None:
    """Return the phrase for a label, resolving "random" from the seed."""
    if not label or label == NONE:
        return None
    if label == RANDOM:
        rng = random.Random(f"{seed}:{slot}")
        label = rng.choice(list(category.keys()))
    return category.get(label)


def _join_and(phrases: list[str]) -> str:
    """["a"] -> "a", ["a", "b"] -> "a and b", ["a", "b", "c"] -> "a, b and c"."""
    if len(phrases) <= 1:
        return "".join(phrases)
    return ", ".join(phrases[:-1]) + " and " + phrases[-1]


def _capitalize(text: str) -> str:
    return text[:1].upper() + text[1:] if text else text


def _sentence(text: str) -> str:
    text = _capitalize(text.strip())
    if text and text[-1] not in ".!?":
        text += "."
    return text


def _unique(phrases: list[str]) -> list[str]:
    seen = []
    for p in phrases:
        if p not in seen:
            seen.append(p)
    return seen


def _clamp_count(value, maximum: int) -> int:
    try:
        n = int(value)
    except (TypeError, ValueError):
        n = 1
    return max(1, min(maximum, n))


def build_prompt(v: dict, seed: int = 0) -> str:
    """Build the prompt from widget values.

    `v` holds the node's widget values by name: gender, subject, pose_count,
    pose_1..pose_N, expression_count, expression_1..N, face_direction,
    body_direction, shot, angle, light_count, light_1_position,
    light_1_quality, ..., extra.
    """
    noun, pronoun = options.GENDERS.get(v.get("gender", "woman"), options.GENDERS["woman"])

    subject = (v.get("subject") or "").strip().rstrip(".,")
    if not subject:
        subject = f"a {noun}"

    pose_count = _clamp_count(v.get("pose_count", 1), MAX_POSES)
    poses = _unique([
        p for i in range(1, pose_count + 1)
        if (p := _pick(options.POSES, v.get(f"pose_{i}"), seed, f"pose_{i}"))
    ])

    expr_count = _clamp_count(v.get("expression_count", 1), MAX_EXPRESSIONS)
    expressions = _unique([
        p for i in range(1, expr_count + 1)
        if (p := _pick(options.EXPRESSIONS, v.get(f"expression_{i}"), seed, f"expression_{i}"))
    ])

    face = _pick(options.FACE_DIRECTIONS, v.get("face_direction"), seed, "face_direction")
    body = _pick(options.BODY_DIRECTIONS, v.get("body_direction"), seed, "body_direction")

    person_parts = [subject]
    if poses:
        person_parts.append(_join_and(poses))
    if expressions:
        person_parts.append(_join_and(expressions))
    person_parts += [p for p in (face, body) if p]
    # Only the built-in phrases use "her"; the user's subject text is left as typed.
    person = ", ".join(
        [person_parts[0]] + [re.sub(r"\bher\b", pronoun, p) for p in person_parts[1:]]
    )

    sentences = [_sentence(person)]

    shot = _pick(options.SHOTS, v.get("shot"), seed, "shot")
    angle = _pick(options.ANGLES, v.get("angle"), seed, "angle")
    if shot and angle:
        sentences.append(_sentence(f"{shot} {angle}"))
    elif shot:
        sentences.append(_sentence(shot))
    elif angle:
        sentences.append(_sentence(f"Shot {angle}"))

    light_count = _clamp_count(v.get("light_count", 1), MAX_LIGHTS)
    for i in range(1, light_count + 1):
        pos = _pick(options.LIGHT_POSITIONS, v.get(f"light_{i}_position"), seed, f"light_{i}_position")
        qual = _pick(options.LIGHT_QUALITIES, v.get(f"light_{i}_quality"), seed, f"light_{i}_quality")
        if qual and pos:
            sentences.append(_sentence(f"{qual} {pos}"))
        elif qual:
            sentences.append(_sentence(qual))
        elif pos:
            sentences.append(_sentence(f"Light {pos}"))

    extra = (v.get("extra") or "").strip()
    if extra:
        sentences.append(_sentence(extra))

    return " ".join(sentences)
