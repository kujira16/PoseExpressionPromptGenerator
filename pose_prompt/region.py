"""Cut the painted area out of a picture, and paste the edited result back.

Images are (batch, height, width, channels) tensors and masks are
(batch, height, width), both in the 0-1 range, as everywhere in ComfyUI.
"""

import math

import torch
import torch.nn.functional as F

# Krea 2: the VAE shrinks by 8 and the model reads 2x2 patches.
SIZE_STEP = 16
# Never cut out less than this many source pixels per side (if the picture has them).
MIN_CROP = 256
# Longer shapes than this get more surroundings instead.
MAX_ASPECT = 2.0

EMPTY_MASK_MESSAGE = (
    "編集する範囲が塗られていません。Load Image の画像を右クリックして "
    "「Open in MaskEditor」で塗り、保存してください。\n"
    "The mask is empty. Right-click the picture in Load Image, choose "
    "'Open in MaskEditor', paint the area to edit and save."
)


def _fit_mask(mask, height, width):
    """One mask of the picture's size, covering everything painted in the batch."""
    if mask.dim() == 2:
        mask = mask.unsqueeze(0)
    mask = mask.float().amax(dim=0)[None, None]
    if mask.shape[-2:] != (height, width):
        mask = F.interpolate(mask, size=(height, width), mode="bilinear", align_corners=False)
    return (mask > 0.5).float()


def _grow(mask, pixels):
    if pixels <= 0:
        return mask
    size = pixels * 2 + 1
    mask = F.max_pool2d(mask, (size, 1), stride=1, padding=(pixels, 0))
    return F.max_pool2d(mask, (1, size), stride=1, padding=(0, pixels))


def _soften(mask, pixels):
    """Fade the edge over `pixels` on each side of it."""
    if pixels <= 0:
        return mask
    ramp = torch.arange(-pixels, pixels + 1, dtype=mask.dtype, device=mask.device)
    kernel = torch.exp(-0.5 * (ramp / (pixels / 2)) ** 2)
    kernel = kernel / kernel.sum()
    mask = F.pad(mask, (pixels, pixels, pixels, pixels), mode="replicate")
    mask = F.conv2d(mask, kernel.view(1, 1, -1, 1))
    return F.conv2d(mask, kernel.view(1, 1, 1, -1)).clamp(0, 1)


def _span(start, end, wanted, limit):
    """Widen start..end to `wanted`, staying inside 0..limit."""
    wanted = min(max(wanted, end - start), limit)
    start = round((start + end - wanted) / 2)
    start = max(0, min(start, limit - wanted))
    return start, start + wanted


def find_box(area, surroundings):
    """(top, bottom, left, right) around the non-zero part of a 2D mask."""
    height, width = area.shape
    rows = torch.nonzero(area.amax(dim=1) > 0)
    cols = torch.nonzero(area.amax(dim=0) > 0)
    top, bottom = int(rows[0]), int(rows[-1]) + 1
    left, right = int(cols[0]), int(cols[-1]) + 1

    want_h = max(math.ceil((bottom - top) * surroundings), MIN_CROP)
    want_w = max(math.ceil((right - left) * surroundings), MIN_CROP)
    want_h = max(want_h, math.ceil(want_w / MAX_ASPECT))
    want_w = max(want_w, math.ceil(want_h / MAX_ASPECT))
    return (*_span(top, bottom, want_h, height), *_span(left, right, want_w, width))


def working_size(height, width, side):
    """Same shape with about side x side pixels, in steps the model accepts."""
    scale = side / math.sqrt(height * width)
    return tuple(max(SIZE_STEP, round(n * scale / SIZE_STEP) * SIZE_STEP) for n in (height, width))


def _resize(image, height, width):
    if image.shape[1:3] == (height, width):
        return image
    out = F.interpolate(image.movedim(-1, 1), size=(height, width), mode="bicubic",
                        align_corners=False, antialias=True)
    return out.movedim(1, -1).clamp(0, 1)


def crop_region(image, mask, grow=16, feather=16, surroundings=2.0, side=1024,
                allow_unpainted=False):
    """Return (cropped image, mask for sampling, data for paste_region).

    With allow_unpainted, an empty mask selects the whole picture.
    """
    height, width = image.shape[1:3]
    painted = _fit_mask(mask, height, width)
    if not painted.any():
        if not allow_unpainted:
            raise ValueError(EMPTY_MASK_MESSAGE)
        painted = torch.ones_like(painted)

    blend = _soften(_grow(painted, grow), feather)
    # Everything that is pasted back, even faintly, has to be redrawn.
    redraw = (blend > 0).float()
    top, bottom, left, right = box = find_box(redraw[0, 0], surroundings)

    out_h, out_w = working_size(bottom - top, right - left, side)
    crop = _resize(image[:, top:bottom, left:right, :3], out_h, out_w)
    redraw = F.interpolate(redraw[:, :, top:bottom, left:right], size=(out_h, out_w), mode="nearest")
    region = {"image": image, "box": box, "blend": blend[0, 0, top:bottom, left:right]}
    return crop, redraw[:, 0], region


def paste_region(region, edited):
    """Put the edited crop back. Pixels outside the blended area stay identical."""
    image = region["image"]
    top, bottom, left, right = region["box"]
    count = max(image.shape[0], edited.shape[0])
    # Several results from one picture (batch) each get their own copy.
    result = image[torch.arange(count) % image.shape[0]].clone()
    edited = edited[torch.arange(count) % edited.shape[0]].to(result)

    patch = _resize(edited[..., :3], bottom - top, right - left)
    blend = region["blend"].to(result)[None, :, :, None]
    old = result[:, top:bottom, left:right, :3]
    result[:, top:bottom, left:right, :3] = torch.where(blend > 0, old + (patch - old) * blend, old)
    return result
