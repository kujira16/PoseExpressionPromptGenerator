"""ComfyUI node: pick pose, expression, directions, camera and lighting from
dropdowns and get a natural English prompt string."""

from .pose_prompt import options
from .pose_prompt.builder import (
    MAX_EXPRESSIONS,
    MAX_LIGHTS,
    MAX_POSES,
    NONE,
    build_prompt,
    choices,
)


def _combo(category: dict, tooltip: str = ""):
    return (choices(category), {"default": NONE, "tooltip": tooltip})


def _count(maximum: int, label: str):
    return ("INT", {
        "default": 1, "min": 1, "max": maximum, "step": 1,
        "tooltip": f"How many {label} slots are used. The + / - buttons change this.",
    })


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
        req["seed"] = ("INT", {
            "default": 0, "min": 0, "max": 0xFFFFFFFF,
            "tooltip": "Decides what 'random' picks. Same seed = same result.",
        })
        return {"required": req}

    def build(self, seed=0, **kwargs):
        return (build_prompt(kwargs, seed),)


NODE_CLASS_MAPPINGS = {"PoseExpressionPrompt": PoseExpressionPrompt}
NODE_DISPLAY_NAME_MAPPINGS = {"PoseExpressionPrompt": "Pose & Expression Prompt"}
