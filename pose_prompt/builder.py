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


MAX_PEOPLE = 4

POSITIONS = {
    "left": "On the left of the frame",
    "center": "In the center of the frame",
    "right": "On the right of the frame",
    "foreground": "In the foreground",
    "background": "In the background",
}

_COUNT_WORDS = {2: "Two", 3: "Three", 4: "Four"}


def describe_hair(v: dict, seed: int = 0) -> str:
    """ "with long wavy black hair tied in a ponytail". Empty if nothing chosen."""
    length = _pick(options.HAIR_LENGTHS, v.get("hair_length"), seed, "hair_length")
    style = _pick(options.HAIR_STYLES, v.get("hair_style"), seed, "hair_style")
    color = _pick(options.HAIR_COLORS, v.get("hair_color"), seed, "hair_color")
    if not (length or style or color):
        return ""
    words = [length]
    after = None
    if style and style[0] == "adj":
        words.append(style[1])
    elif style:
        after = style[1]
    words += [color, "hair"]
    text = "with " + " ".join(w for w in words if w)
    return f"{text} {after}" if after else text


def describe_outfit(v: dict, seed: int = 0, outfits: dict = options.OUTFITS) -> str:
    """ "wearing ..." from outfit_text, or outfit + outfit_color. Empty if none."""
    text = (v.get("outfit_text") or "").strip().rstrip(".,")
    if text:
        return text if text.lower().startswith("wearing ") else f"wearing {text}"
    outfit = _pick(outfits, v.get("outfit"), seed, "outfit")
    if not outfit:
        return ""
    color = _pick(options.OUTFIT_COLORS, v.get("outfit_color"), seed, "outfit_color")
    return f"wearing {outfit} in {color}" if color else f"wearing {outfit}"


def _article(n: int) -> str:
    """'an' for numbers read with a vowel sound: 8, 11, 18, 80-89."""
    return "an" if n in (8, 11, 18) or 80 <= n <= 89 else "a"


def _age_years(value) -> int:
    """age_value from the node: 0 = not used; otherwise 18 to 100."""
    try:
        n = int(value)
    except (TypeError, ValueError):
        return 0
    if n <= 0:
        return 0
    return max(18, min(100, n))


def build_person(v: dict, seed: int = 0) -> str:
    """Describe one person, without a final period.

    Uses gender, subject, pose_count, pose_1..N, expression_count,
    expression_1..N, face_direction, body_direction.
    """
    noun, pronoun = options.GENDERS.get(v.get("gender", "woman"), options.GENDERS["woman"])

    age = _pick(options.AGES, v.get("age"), seed, "age")
    age_years = _age_years(v.get("age_value"))
    ethnicity = _pick(options.ETHNICITIES, v.get("ethnicity"), seed, "ethnicity")
    subject = (v.get("subject") or "").strip().rstrip(".,")
    if not subject:
        if age or age_years:
            # Every age here is an adult, so girl/boy become woman/man.
            noun = {"girl": "woman", "boy": "man"}.get(noun, noun)
        if ethnicity:
            noun = f"{ethnicity} {noun}"
        if age_years:
            subject = f"{_article(age_years)} {age_years}-year-old {noun}"
        else:
            subject = f"{'an' if noun[0].lower() in 'aeiou' else 'a'} {noun}"
    elif ethnicity:
        subject = f"{ethnicity} {subject}"
    elif age_years:
        subject = f"{subject} aged {age_years}"
    if age and not age_years:
        subject = f"{subject} {re.sub(r'\bher\b', pronoun, age)}"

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
    back_view = body == options.BODY_DIRECTIONS["back"]
    away = face == options.FACE_DIRECTIONS["facing away"]

    def fix(p: str) -> str:
        # Only the built-in phrases use "her"; the user's subject text is left as typed.
        return re.sub(r"\bher\b", pronoun, p)

    # The model weights early words more. Facial expressions come right after
    # the subject, before hair and clothes, so they are not drowned out.
    if expressions and not (back_view or away):
        subject = f"{subject}, {fix(_join_and(expressions))},"

    hair = describe_hair(v, seed)
    if hair:
        subject = f"{subject} {hair}"
    skin_color = _pick(options.SKIN_COLORS, v.get("skin_color"), seed, "skin_color")
    if skin_color:
        subject = f"{subject}, {skin_color}" if hair else f"{subject} {skin_color}"
        hair = hair or skin_color  # later parts join with a comma from here on
    tan = _pick(options.TANS, v.get("tan"), seed, "tan")
    if tan:
        subject = f"{subject}, {tan}" if hair else f"{subject} {tan}"
        hair = hair or tan  # later parts join with a comma from here on
    eyes = _pick(options.EYE_COLORS, v.get("eye_color"), seed, "eye_color")
    if eyes:
        subject = f"{subject}, {eyes}" if hair else f"{subject} {eyes}"
        hair = hair or eyes
    outfit = describe_outfit(v, seed)
    if outfit:
        subject = f"{subject}, {outfit}" if hair else f"{subject} {outfit}"
    makeup = _pick(options.MAKEUP, v.get("makeup"), seed, "makeup")
    if makeup:
        subject = f"{subject}, {fix(makeup)}" if (hair or outfit) else f"{subject} {fix(makeup)}"
    glasses = _pick(options.GLASSES, v.get("glasses"), seed, "glasses")
    if glasses:
        subject = f"{subject}, {fix(glasses)}" if (hair or outfit or makeup) else f"{subject} {fix(glasses)}"
    skin = _pick(options.SKIN_TEXTURES, v.get("skin_texture"), seed, "skin_texture")
    if skin:
        joined = hair or outfit or makeup or glasses
        subject = f"{subject}, {fix(skin)}" if joined else f"{subject} {fix(skin)}"
    subject = subject.rstrip(",")

    rest = []
    if back_view or away:
        # Poses like kneeling or raising arms tend to pull the face into
        # profile. Say the back view first so it wins.
        if back_view:
            subject = f"rear view of {subject}"
        rest += [p for p in (body, face) if p]
    if poses:
        rest.append(_join_and(poses))
    if expressions and (back_view or away):
        rest.append(_join_and(expressions))
    if not (back_view or away):
        rest += [p for p in (face, body) if p]
    rest = [fix(p) for p in rest]
    if ethnicity and not (back_view or away):
        # Repeat it at the end: long details such as outfits or makeup
        # can otherwise pull the face toward another look.
        rest.append(f"with distinctly {ethnicity} facial features")
    return ", ".join([subject, *rest])


def _full_length_shot(v: dict, seed: int) -> str:
    """The shot phrase if it shows the whole body, else empty."""
    shot = _pick(options.SHOTS, v.get("shot"), seed, "shot")
    return shot if shot in options.FULL_LENGTH_SHOTS else ""


def build_scene(v: dict, seed: int = 0) -> list[str]:
    """Camera, lighting and extra text as sentences.

    Full-length shots are not named here: they open the prompt instead (see
    build_prompt), and only a reminder follows the people.

    Uses shot, angle, light_count, light_1_position, light_1_quality, ...,
    extra.
    """
    sentences = []
    background = _pick(options.BACKGROUNDS, v.get("background"), seed, "background")
    if background:
        sentences.append(_sentence(f"Set {background}"))
    shot = _pick(options.SHOTS, v.get("shot"), seed, "shot")
    angle = _pick(options.ANGLES, v.get("angle"), seed, "angle")
    if _full_length_shot(v, seed):
        sentences.append(_sentence(options.FULL_LENGTH_REMINDER))
        shot = None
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
    quality = _pick(options.QUALITIES, v.get("quality"), seed, "quality")
    if quality:
        sentences.append(_sentence(quality))
    return sentences


def build_prompt(v: dict, seed: int = 0) -> str:
    """One person plus camera, lighting and extra text."""
    sentences = [_full_length_shot(v, seed), build_person(v, seed), *build_scene(v, seed)]
    return " ".join(_sentence(s) for s in sentences if s)


def build_multi_prompt(
    people: list[tuple[str, str]], v: dict, seed: int = 0, distinct_outfits: bool = False
) -> str:
    """Several people, each with a position, plus camera, lighting and extra.

    `people` is a list of (person_text, position_label). position_label is a
    key of POSITIONS or "none".
    """
    sentences = []
    shot = _full_length_shot(v, seed)
    if shot:
        if len(people) >= 2:
            shot = shot.replace("the whole body", "every person's whole body")
        sentences.append(_sentence(shot))
    if len(people) >= 2:
        sentences.append(f"{_COUNT_WORDS.get(len(people), str(len(people)))} people in the frame.")
        if distinct_outfits:
            sentences.append("Each person wears a different outfit.")
    for text, position in people:
        lead = POSITIONS.get(position)
        if lead:
            sentences.append(_sentence(f"{lead}, {text}"))
        else:
            sentences.append(_sentence(text))
    return " ".join([*sentences, *build_scene(v, seed)])


def build_instruction(v: dict, seed: int = 0) -> str:
    """Tell an edit model what to change in a loaded picture.

    The other builders describe a whole picture; this one gives orders, one
    sentence per change ("Give the woman long black hair."). Empty if nothing
    is chosen.
    """
    noun, pronoun = options.GENDERS.get(v.get("gender", "woman"), options.GENDERS["woman"])
    who = (v.get("subject") or "").strip().rstrip(".,") or f"the {noun}"

    def pick(category: dict, slot: str) -> str:
        phrase = _pick(category, v.get(slot), seed, slot) or ""
        return re.sub(r"\bher\b", pronoun, phrase)

    def as_detail(phrase: str) -> str:
        # "her face turned left" -> "with her face turned left"
        return f"with {phrase}" if phrase.startswith(f"{pronoun} ") else phrase

    changes = []
    own = (v.get("instruction") or "").strip()
    if own:
        changes.append(own)

    look = [as_detail(p) for p in (
        pick(options.EXPRESSIONS, "expression"),
        pick(options.POSES, "pose"),
        pick(options.FACE_DIRECTIONS, "face_direction"),
        pick(options.BODY_DIRECTIONS, "body_direction"),
    ) if p]
    if look:
        changes.append(f"Show {who} {', '.join(look)}")

    outfit = describe_outfit(v, seed, options.EDIT_OUTFITS)
    if outfit:
        changes.append(f"Change what {who} is wearing to {outfit[len('wearing '):]}")
    glasses = pick(options.EDIT_GLASSES, "glasses")
    if glasses:
        changes.append(f"Show {who} {glasses}")

    for phrase in (
        describe_hair(v, seed),
        pick(options.MAKEUP, "makeup"),
        pick(options.EYE_COLORS, "eye_color"),
        pick(options.TANS, "tan"),
        pick(options.SKIN_TEXTURES, "skin_texture"),
    ):
        if phrase:
            changes.append(f"Give {who} {phrase.removeprefix('with ')}")

    background = pick(options.BACKGROUNDS, "background")
    if background:
        changes.append(f"Change the background so that {who} is {background}")

    quality = pick(options.LIGHT_QUALITIES, "light_quality")
    position = pick(options.LIGHT_POSITIONS, "light_position")
    if quality or position:
        light = quality[:1].lower() + quality[1:] if quality else "light"
        changes.append(f"Change the lighting to {light} {position}")

    if not changes:
        return ""
    if v.get("keep_rest", True):
        changes.append("Keep everything else exactly the same")
    return " ".join(_sentence(c) for c in changes)


# Which part of the picture each edit touches, as search words for SAM 3
# ("clothes:4" = up to four pieces). Edits not listed here (pose, background,
# lighting, free instructions) can affect the whole picture.
_EDIT_AREAS = {
    "expression": ["face"],
    "makeup": ["face"],
    "glasses": ["face"],
    "eye_color": ["face"],
    "skin_texture": ["face"],
    "face_direction": ["face", "hair"],
    "hair_color": ["hair"],
    # New hair can fall over the shoulders, so the old hair is not enough.
    "hair_length": ["person"],
    "hair_style": ["person"],
    "outfit": ["clothes:4", "arm:2", "leg:2"],
    "outfit_text": ["clothes:4", "arm:2", "leg:2"],
    "tan": ["person"],
}
_WHOLE_PICTURE_EDITS = (
    "instruction", "pose", "body_direction", "background", "light_position", "light_quality",
)


def edit_area(v: dict) -> str:
    """Search words for the part build_instruction changes. Empty = whole picture."""
    def chosen(slot: str) -> bool:
        return (v.get(slot) or "").strip() not in ("", NONE)

    own = (v.get("area") or "").strip()
    if own:
        return own
    if any(chosen(slot) for slot in _WHOLE_PICTURE_EDITS):
        return ""
    areas = _unique([a for slot, words in _EDIT_AREAS.items() if chosen(slot) for a in words])
    return "person" if "person" in areas else ", ".join(areas)
