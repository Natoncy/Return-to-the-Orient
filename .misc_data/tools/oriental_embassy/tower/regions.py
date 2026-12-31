"""Atlas layout shared by paint.py and model.py: x0, y0, x1, y1 in pixels, y down.
Full-width regions tile along u. PX = atlas pixels per world unit on those strips."""
N = 2048
PX = 256.0
REGION = {
    "ashlar": (0, 0, 2048, 256), "brick": (0, 256, 2048, 512), "frieze": (0, 512, 2048, 640), "muqarnas": (0, 640, 2048, 768), "ablaq": (0, 768, 2048, 832),
    "moulding": (0, 832, 2048, 896), "goldband": (0, 896, 2048, 928), "cobaltband": (0, 928, 2048, 960), "jali": (0, 960, 2048, 1024),
    "mashrabiya": (0, 1024, 256, 1536), "qamariya": (256, 1024, 512, 1536), "door": (512, 1024, 768, 1536), "banner": (768, 1024, 1024, 1536),
    "gore": (1024, 1024, 1280, 1536), "arabesque": (1536, 1024, 2048, 1536), "clock": (1280, 1024, 1536, 1280), "slate": (0, 1536, 2048, 1792),
    "gold": (0, 1792, 256, 2048), "marble": (256, 1792, 512, 2048), "iron": (512, 1792, 768, 2048), "hedge": (768, 1792, 1024, 2048),
    "terracotta": (1024, 1792, 1280, 2048), "paving": (1280, 1792, 1536, 2048), "lamp": (1536, 1792, 1792, 2048), "dark": (1792, 1792, 2048, 2048),
}
