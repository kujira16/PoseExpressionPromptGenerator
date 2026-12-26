"""ComfyUI nodes for editing part of a loaded picture."""

from .pose_prompt.region import crop_region, paste_region

REGION_TYPE = "EDIT_REGION"

UNPAINTED_ERROR = "show an error"
UNPAINTED_WHOLE = "edit the whole picture"


class CropEditArea:
    """Cuts out the painted area with its surroundings, enlarged for the model."""

    CATEGORY = "image/partial edit"
    RETURN_TYPES = ("IMAGE", "MASK", REGION_TYPE)
    RETURN_NAMES = ("image", "mask", "region")
    FUNCTION = "crop"
    DESCRIPTION = (
        "Cuts out the area painted in Load Image (MaskEditor) with some "
        "surroundings and enlarges it, so small parts are redrawn in detail. "
        "Connect 'region' to Paste Edit Area."
    )

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "image": ("IMAGE",),
            "mask": ("MASK",),
            "grow": ("INT", {
                "default": 16, "min": 0, "max": 256, "step": 1,
                "tooltip": "Widens the painted area by this many pixels of the original picture.",
            }),
            "feather": ("INT", {
                "default": 16, "min": 0, "max": 256, "step": 1,
                "tooltip": "Softens the edge by this many pixels so no seam shows.",
            }),
            "surroundings": ("FLOAT", {
                "default": 2.0, "min": 1.0, "max": 8.0, "step": 0.1,
                "tooltip": "How much around the area the model can see. "
                           "2.0 = twice the width and height of the area. Raise it if the result does not match "
                           "the rest of the picture.",
            }),
            "working_size": ("INT", {
                "default": 1024, "min": 512, "max": 2048, "step": 64,
                "tooltip": "Size the cut-out is redrawn at. 1024 = about 1024 x 1024 pixels. "
                           "Larger is finer, but slower and needs more VRAM.",
            }),
            "if_unpainted": ([UNPAINTED_ERROR, UNPAINTED_WHOLE], {
                "default": UNPAINTED_ERROR,
                "tooltip": "What to do when nothing is painted.",
            }),
        }}

    def crop(self, image, mask, grow, feather, surroundings, working_size,
             if_unpainted=UNPAINTED_ERROR):
        return crop_region(image, mask, grow, feather, surroundings, working_size,
                           allow_unpainted=if_unpainted == UNPAINTED_WHOLE)


class PasteEditArea:
    """Puts the redrawn area back into the original picture."""

    CATEGORY = "image/partial edit"
    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)
    FUNCTION = "paste"
    DESCRIPTION = (
        "Puts the redrawn area back into the original picture. "
        "Everything outside the area stays exactly as it was."
    )

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "region": (REGION_TYPE, {"tooltip": "The 'region' output of Crop Edit Area."}),
            "edited": ("IMAGE", {"tooltip": "The redrawn picture from VAE Decode."}),
        }}

    def paste(self, region, edited):
        return (paste_region(region, edited),)


NODE_CLASS_MAPPINGS = {
    "CropEditArea": CropEditArea,
    "PasteEditArea": PasteEditArea,
}
NODE_DISPLAY_NAME_MAPPINGS = {
    "CropEditArea": "Crop Edit Area",
    "PasteEditArea": "Paste Edit Area",
}
