"""
Preprocess Xenium OME-TIFF histology images for iStar.

Reads a morphology.ome.tif file, rescales from its native resolution
(0.2125 µm/pixel) to the target resolution used by iStar (0.5 µm/pixel),
pads to a multiple of 256 pixels, converts to RGB, and saves as PNG.

Usage:
    python image_structure.py <input.ome.tif> <output.png>
"""

import sys
import numpy as np
import cv2
from ome_types import from_tiff
import tifffile


def pad_to_multiple(image, multiple=256):
    h, w = image.shape[:2]
    new_h = ((h // multiple) + 1) * multiple if h % multiple != 0 else h
    new_w = ((w // multiple) + 1) * multiple if w % multiple != 0 else w
    return cv2.copyMakeBorder(image, 0, new_h - h, 0, new_w - w, cv2.BORDER_REFLECT)


def main():
    input_path = sys.argv[1] if len(sys.argv) > 1 else "morphology.ome.tif"
    output_path = sys.argv[2] if len(sys.argv) > 2 else "processed_morphology.png"

    ome_metadata = from_tiff(input_path)
    pixel_size = ome_metadata.image[0].pixels.physical_size_x
    print(f"Native pixel size: {pixel_size} µm/pixel")

    with tifffile.TiffFile(input_path) as tif:
        image_data = tif.asarray()

    original_res = pixel_size
    target_res = 0.5
    scale_factor = original_res / target_res

    resized_img = cv2.resize(
        image_data, (0, 0), fx=scale_factor, fy=scale_factor,
        interpolation=cv2.INTER_AREA)

    padded_img = pad_to_multiple(resized_img)

    if len(padded_img.shape) == 2:
        rgb_img = cv2.cvtColor(padded_img, cv2.COLOR_GRAY2RGB)
    else:
        if padded_img.shape[0] == 2:
            he_img = np.stack([
                padded_img[0] * 0.65,
                padded_img[1] * 0.50,
                padded_img[1] * 0.30,
            ], axis=-1)
            rgb_img = np.clip(he_img * 255, 0, 255).astype(np.uint8)
        else:
            rgb_img = padded_img[..., :3]

    final_img = cv2.normalize(rgb_img, None, 0, 255, cv2.NORM_MINMAX)
    cv2.imwrite(output_path, final_img, [cv2.IMWRITE_PNG_COMPRESSION, 9])
    print(f"Done. Output shape: {final_img.shape} → {output_path}")


if __name__ == "__main__":
    main()
