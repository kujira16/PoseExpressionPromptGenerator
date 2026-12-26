"""ComfyUI node: pick pose, expression, directions, camera and lighting from
dropdowns and get a natural English prompt string."""

from .pose_prompt import options
from .pose_prompt.builder import (
    MAX_EXPRESSIONS,
    MAX_LIGHTS,
    MAX_PEOPLE,
    MAX_POSES,
    NONE,
    POSITIONS,
    build_instruction,
    build_multi_prompt,
    build_person,
    describe_outfit,
    build_prompt,
    choices,
    edit_area,
)

PERSON_TYPE = "POSE_PERSON"

NO_CHANGE_MESSAGE = (
    "Edit Instruction で変更する内容が選ばれていません。1つ以上選ぶか、instruction に英語で書いてください。\n"
    "Nothing to change is chosen in Edit Instruction. Pick at least one item or write an instruction."
)


def _combo(category: dict, tooltip: str = ""):
    return (choices(category), {"default": NONE, "tooltip": tooltip})


def _count(maximum: int, label: str):
    return ("INT", {
        "default": 1, "min": 1, "max": maximum, "step": 1,
        "tooltip": f"How many {label} slots are used. The + / - buttons change this.",
    })


def _person_inputs(req: dict) -> None:
    req["gender"] = (list(options.GENDERS.keys()), {"default": "woman"})
    req["subject"] = ("STRING", {
        "default": "", "multiline": False,
        "tooltip": "Optional. Replaces 'a woman' etc. Example: a young woman with long black hair",
    })
    req["pose_count"] = _count(MAX_POSES, "pose")
    for i in range(1, MAX_POSES + 1):
        req[f"pose_{i}"] = _combo(options.POSES)
    req["expression_count"] = _count(MAX_EXPRESSIONS, "expression")
    for i in range(1, MAX_EXPRESSIONS + 1):
        req[f"expression_{i}"] = _combo(options.EXPRESSIONS)
    req["face_direction"] = _combo(options.FACE_DIRECTIONS, "Left/right as seen on screen.")
    req["body_direction"] = _combo(options.BODY_DIRECTIONS, "Left/right as seen on screen.")


def _scene_inputs(req: dict) -> None:
    req["shot"] = _combo(options.SHOTS)
    req["angle"] = _combo(options.ANGLES)
    req["light_count"] = _count(MAX_LIGHTS, "light")
    for i in range(1, MAX_LIGHTS + 1):
        req[f"light_{i}_position"] = _combo(options.LIGHT_POSITIONS, "Left/right as seen on screen.")
        req[f"light_{i}_quality"] = _combo(options.LIGHT_QUALITIES)
    req["extra"] = ("STRING", {
        "default": "", "multiline": True,
        "tooltip": "Optional free text added at the end (background, style, ...).",
    })


def _seed_input(req: dict) -> None:
    req["seed"] = ("INT", {
        "default": 0, "min": 0, "max": 0xFFFFFFFF,
        "tooltip": "Decides what 'random' picks. Same seed = same result.",
    })


def _outfit_inputs(req: dict) -> None:
    # Added after seed so workflows saved before this keep their values.
    req["outfit"] = _combo(options.OUTFITS)
    req["outfit_color"] = _combo(options.OUTFIT_COLORS)
    req["outfit_text"] = ("STRING", {
        "default": "", "multiline": False,
        "tooltip": "Optional. Overrides the outfit dropdowns. Example: a red plaid shirt and denim shorts",
    })


def _hair_inputs(req: dict) -> None:
    # Added at the end so workflows saved before this keep their values.
    req["hair_length"] = _combo(options.HAIR_LENGTHS)
    req["hair_style"] = _combo(options.HAIR_STYLES)
    req["hair_color"] = _combo(options.HAIR_COLORS)
    req["makeup"] = _combo(options.MAKEUP)
    req["glasses"] = _combo(options.GLASSES)
    req["age"] = _combo(options.AGES)
    req["tan"] = _combo(options.TANS)
    req["age_value"] = ("INT", {
        "default": 0, "min": 0, "max": 100, "step": 1,
        "tooltip": "Exact age in years. 0 = not used (the age dropdown is used). "
                   "Overrides the age dropdown. Values under 18 become 18.",
    })
    # Takes the place of the removed nose_piercing so later widgets keep their slots.
    req["eye_color"] = _combo(options.EYE_COLORS)
    req["ethnicity"] = _combo(options.ETHNICITIES)


def _background_input(req):
    # Added at the end so workflows saved before this keep their values.
    req["background"] = _combo(options.BACKGROUNDS)
    req["quality"] = _combo(options.QUALITIES)


def _skin_input(req):
    # Added at the end so workflows saved before this keep their values.
    req["skin_texture"] = _combo(options.SKIN_TEXTURES)
    req["skin_color"] = _combo(options.SKIN_COLORS)


class PoseExpressionPrompt:
    """One person: pose, expression, face/body direction, camera, lighting."""

    CATEGORY = "prompt/pose & expression"
    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("prompt",)
    FUNCTION = "build"
    DESCRIPTION = (
        "Builds a natural English prompt from dropdowns. "
        "Connect the output to the text input of CLIP Text Encode."
    )

    @classmethod
    def INPUT_TYPES(cls):
        req = {}
        _person_inputs(req)
        _scene_inputs(req)
        _seed_input(req)
        _outfit_inputs(req)
        _hair_inputs(req)
        _background_input(req)
        _skin_input(req)
        return {"required": req}

    def build(self, seed=0, **kwargs):
        return (build_prompt(kwargs, seed),)


class PoseExpressionPerson:
    """One person for a multi-person picture. Connect to Multi-Person Prompt."""

    CATEGORY = "prompt/pose & expression"
    RETURN_TYPES = (PERSON_TYPE, "STRING")
    RETURN_NAMES = ("person", "text")
    FUNCTION = "build"
    DESCRIPTION = "Describes one person. Connect 'person' to Multi-Person Prompt."

    @classmethod
    def INPUT_TYPES(cls):
        req = {}
        _person_inputs(req)
        _seed_input(req)
        _outfit_inputs(req)
        _hair_inputs(req)
        _skin_input(req)
        return {"required": req}

    def build(self, seed=0, **kwargs):
        text = build_person(kwargs, seed)
        has_outfit = bool(describe_outfit(kwargs, seed))
        return ({"text": text, "has_outfit": has_outfit}, text)


class MultiPersonPrompt:
    """Combines up to 4 people with positions, plus camera and lighting."""

    CATEGORY = "prompt/pose & expression"
    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("prompt",)
    FUNCTION = "build"
    DESCRIPTION = (
        "Combines Person nodes into one prompt. Camera and lighting are shared "
        "by the whole picture."
    )

    @classmethod
    def INPUT_TYPES(cls):
        req = {"person_1": (PERSON_TYPE,)}
        opt = {f"person_{i}": (PERSON_TYPE,) for i in range(2, MAX_PEOPLE + 1)}
        defaults = ["left", "right", "center", "background"]
        for i in range(1, MAX_PEOPLE + 1):
            req[f"position_{i}"] = ([NONE, *POSITIONS.keys()], {
                "default": defaults[i - 1],
                "tooltip": f"Where person_{i} is in the picture (as seen on screen).",
            })
        _scene_inputs(req)
        _seed_input(req)
        _background_input(req)
        return {"required": req, "optional": opt}

    def build(self, seed=0, **kwargs):
        people = []
        outfits = 0
        for i in range(1, MAX_PEOPLE + 1):
            person = kwargs.get(f"person_{i}")
            if person:
                people.append((person["text"], kwargs.get(f"position_{i}", NONE)))
                outfits += 1 if person.get("has_outfit") else 0
        return (build_multi_prompt(people, kwargs, seed, distinct_outfits=outfits >= 2),)


class EditInstruction:
    """What to change in a loaded picture, for instruction-based edit models."""

    CATEGORY = "prompt/pose & expression"
    RETURN_TYPES = ("STRING", "STRING")
    RETURN_NAMES = ("instruction", "area")
    FUNCTION = "build"
    DESCRIPTION = (
        "Turns dropdowns into an edit instruction such as 'Give the woman long black hair.' "
        "For the Krea 2 Identity Edit LoRAs: connect it to 'prompt' of Krea2EditGroundedEncode. "
        "'area' names the part that changes (face, hair, ...) so SAM3 Detect can find it."
    )

    @classmethod
    def INPUT_TYPES(cls):
        req = {
            "instruction": ("STRING", {
                "default": "", "multiline": True,
                "placeholder": "Free instruction in English (optional), e.g. Remove the cup from the table.",
                "tooltip": "Your own instruction in English. Goes first.",
            }),
            "gender": (["woman", "man", "person"], {"default": "woman"}),
            "subject": ("STRING", {
                "default": "",
                "tooltip": "Who to change when several people are visible, e.g. 'the woman on the left'. "
                           "Empty = 'the woman' etc.",
            }),
            "expression": _combo(options.EXPRESSIONS),
            "pose": _combo(options.POSES),
            "face_direction": _combo(options.FACE_DIRECTIONS),
            "body_direction": _combo(options.BODY_DIRECTIONS),
            "hair_length": _combo(options.HAIR_LENGTHS),
            "hair_style": _combo(options.HAIR_STYLES),
            "hair_color": _combo(options.HAIR_COLORS),
            "outfit": _combo(options.EDIT_OUTFITS),
            "outfit_color": _combo(options.OUTFIT_COLORS, "Used together with outfit."),
            "outfit_text": ("STRING", {
                "default": "", "tooltip": "Your own outfit in English. Replaces the dropdowns.",
            }),
            "makeup": _combo(options.MAKEUP),
            "glasses": _combo(options.EDIT_GLASSES),
            "eye_color": _combo(options.EYE_COLORS),
            "tan": _combo(options.TANS),
            "skin_texture": _combo(options.SKIN_TEXTURES),
            "background": _combo(options.BACKGROUNDS),
            "light_position": _combo(options.LIGHT_POSITIONS),
            "light_quality": _combo(options.LIGHT_QUALITIES),
            "keep_rest": ("BOOLEAN", {
                "default": True, "tooltip": "Adds 'Keep everything else exactly the same.'",
            }),
        }
        _seed_input(req)
        # Added at the end so workflows saved before this keep their values.
        req["area"] = ("STRING", {
            "default": "",
            "tooltip": "What to look for in the picture, in English, e.g. 'cup' or 'face, hair'. "
                       "Empty = decided from the items chosen above.",
        })
        return {"required": req}

    def build(self, seed=0, **kwargs):
        text = build_instruction(kwargs, seed)
        if not text:
            raise ValueError(NO_CHANGE_MESSAGE)
        return (text, edit_area(kwargs))


NODE_CLASS_MAPPINGS = {
    "PoseExpressionPrompt": PoseExpressionPrompt,
    "PoseExpressionPerson": PoseExpressionPerson,
    "MultiPersonPrompt": MultiPersonPrompt,
    "EditInstruction": EditInstruction,
}
NODE_DISPLAY_NAME_MAPPINGS = {
    "PoseExpressionPrompt": "Pose & Expression Prompt",
    "PoseExpressionPerson": "Pose & Expression Person",
    "MultiPersonPrompt": "Multi-Person Prompt",
    "EditInstruction": "Edit Instruction",
}
