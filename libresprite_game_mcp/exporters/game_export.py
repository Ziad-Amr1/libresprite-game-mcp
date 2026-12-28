"""
Game-engine exporters for sprite sheets, Godot 4 SpriteFrames and GIF previews.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, Dict, List, Optional, Tuple, Union
from PIL import Image

if TYPE_CHECKING:
    from libresprite_game_mcp.core.aseprite_file import AsepriteProject


def export_sprite_sheet_native(
    project: AsepriteProject,
    output_png: Union[str, Path],
    output_json: Optional[Union[str, Path]] = None,
    padding: int = 1,
    layout: str = "horizontal",
) -> Dict:
    """Export composited animation frames and TexturePacker-style JSON metadata."""
    if not isinstance(padding, int) or padding < 0 or padding > 128:
        raise ValueError("padding must be an integer between 0 and 128.")
    if layout not in {"horizontal", "grid"}:
        raise ValueError("layout must be 'horizontal' or 'grid'.")

    frames = project.get_all_frame_images()
    if not frames:
        raise ValueError("Project contains no frames to export.")

    frame_w, frame_h = project.width, project.height
    frame_count = len(frames)
    if layout == "horizontal":
        cols, rows = frame_count, 1
    else:
        import math
        cols = math.ceil(math.sqrt(frame_count))
        rows = math.ceil(frame_count / cols)

    cell_w, cell_h = frame_w + padding, frame_h + padding
    sheet_w = cols * cell_w + padding
    sheet_h = rows * cell_h + padding
    sheet_img = Image.new("RGBA", (sheet_w, sheet_h), (0, 0, 0, 0))
    frames_meta = {}
    frame_rects: List[Tuple[int, int, int, int]] = []

    for index, frame_image in enumerate(frames):
        col, row = index % cols, index // cols
        x, y = padding + col * cell_w, padding + row * cell_h
        sheet_img.paste(frame_image, (x, y))
        frame_rects.append((x, y, frame_w, frame_h))
        duration_ms = project.sprite.frames[index].duration_ms
        frames_meta[f"frame_{index:03d}"] = {
            "frame": {"x": x, "y": y, "w": frame_w, "h": frame_h},
            "rotated": False,
            "trimmed": False,
            "spriteSourceSize": {"x": 0, "y": 0, "w": frame_w, "h": frame_h},
            "sourceSize": {"w": frame_w, "h": frame_h},
            "duration": duration_ms,
        }

    png_path = Path(output_png).expanduser().resolve()
    png_path.parent.mkdir(parents=True, exist_ok=True)
    sheet_img.save(png_path)

    tags = [
        {
            "name": tag.name,
            "from": tag.from_frame,
            "to": tag.to_frame,
            "direction": "forward",
        }
        for tag in project.sprite.tags
    ]
    json_data = {
        "frames": frames_meta,
        "meta": {
            "app": "LibreSprite Game MCP",
            "version": "1.1",
            "image": png_path.name,
            "format": "RGBA8888",
            "size": {"w": sheet_w, "h": sheet_h},
            "scale": "1",
            "frameTags": tags,
        },
    }

    json_path = None
    if output_json:
        json_path = Path(output_json).expanduser().resolve()
        json_path.parent.mkdir(parents=True, exist_ok=True)
        json_path.write_text(json.dumps(json_data, indent=2), encoding="utf-8")

    return {
        "sheet_path": str(png_path),
        "json_path": str(json_path) if json_path else None,
        "sheet_size": (sheet_w, sheet_h),
        "frames_count": frame_count,
        "frame_rects": frame_rects,
        "tags": tags,
    }


@dataclass(frozen=True)
class _DefaultAnimationTag:
    name: str
    from_frame: int
    to_frame: int


def export_godot_spriteframes(
    project: AsepriteProject,
    sheet_texture_res_path: str,
    output_tres_path: Union[str, Path],
    frame_rects: Optional[List[Tuple[int, int, int, int]]] = None,
    fps: float = 10.0,
    padding: int = 1,
    sheet_size: Optional[Tuple[int, int]] = None,
) -> Path:
    """
    Export a valid Godot 4 SpriteFrames resource backed by AtlasTexture subresources.

    The atlas layout must match export_sprite_sheet_native(layout='horizontal',
    padding=padding) unless explicit frame_rects are provided.
    Frame durations are represented in seconds relative to fps.
    """
    if not isinstance(fps, (int, float)) or fps <= 0:
        raise ValueError("fps must be a positive number.")
    if not isinstance(padding, int) or padding < 0:
        raise ValueError("padding must be a non-negative integer.")

    frames = project.sprite.frames
    if not frames:
        raise ValueError("Cannot export an animation with no frames.")

    texture_path = str(sheet_texture_res_path).replace("\\", "/")
    if not texture_path:
        raise ValueError("sheet_texture_res_path cannot be empty.")

    out_path = Path(output_tres_path).expanduser().resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    frame_w, frame_h = project.width, project.height

    if not frame_rects or len(frame_rects) != len(frames):
        frame_rects = [
            (padding + index * (frame_w + padding), padding, frame_w, frame_h)
            for index in range(len(frames))
        ]

    if sheet_size:
        sheet_w, sheet_h = sheet_size
        for index, (rx, ry, rw, rh) in enumerate(frame_rects):
            if rx < 0 or ry < 0 or (rx + rw) > sheet_w or (ry + rh) > sheet_h:
                raise ValueError(
                    f"Frame {index} region ({rx}, {ry}, {rw}, {rh}) exceeds atlas sheet bounds {sheet_size}"
                )

    lines = [
        f'[gd_resource type="SpriteFrames" load_steps={len(frames) + 2} format=3]',
        "",
        f'[ext_resource type="Texture2D" path={json.dumps(texture_path)} id="1_texture"]',
        "",
    ]

    for index, (rx, ry, rw, rh) in enumerate(frame_rects):
        lines.extend([
            f'[sub_resource type="AtlasTexture" id="AtlasTexture_{index}"]',
            'atlas = ExtResource("1_texture")',
            f"region = Rect2({rx}, {ry}, {rw}, {rh})",
            "",
        ])

    tags = list(project.sprite.tags)
    if not tags:
        tags = [_DefaultAnimationTag("default", 0, len(frames) - 1)]

    animations = []
    for tag in tags:
        animation_frames = []
        for frame_index in range(tag.from_frame, tag.to_frame + 1):
            if frame_index < 0 or frame_index >= len(frames):
                raise ValueError(f"Animation tag '{tag.name}' refers to invalid frame {frame_index}.")
            duration_seconds = max(1, int(frames[frame_index].duration_ms)) / 1000.0
            frame_duration = duration_seconds * float(fps)
            animation_frames.append(
                '{ "duration": %.6f, "texture": SubResource("AtlasTexture_%d") }'
                % (frame_duration, frame_index)
            )

        animations.append(
            "{\n"
            '  "frames": [' + ", ".join(animation_frames) + "],\n"
            '  "loop": true,\n'
            '  "name": &' + json.dumps(str(tag.name)) + ",\n"
            '  "speed": %.6f\n' % float(fps)
            + "}"
        )

    lines.extend([
        "[resource]",
        "animations = [" + ",\n".join(animations) + "]",
        "",
    ])
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path


def export_animated_gif(
    project: AsepriteProject,
    output_gif: Union[str, Path],
    scale: int = 4,
    loop: int = 0,
) -> Path:
    """Export an animated GIF using nearest-neighbor scaling."""
    if not isinstance(scale, int) or scale < 1 or scale > 16:
        raise ValueError("scale must be an integer between 1 and 16.")
    if loop < 0:
        raise ValueError("loop must be non-negative.")

    frames = project.get_all_frame_images()
    if not frames:
        raise ValueError("Project contains no frames.")

    gif_path = Path(output_gif).expanduser().resolve()
    gif_path.parent.mkdir(parents=True, exist_ok=True)
    scaled_frames = [
        frame.resize((frame.width * scale, frame.height * scale), Image.Resampling.NEAREST)
        for frame in frames
    ]
    durations = [max(1, int(frame.duration_ms)) for frame in project.sprite.frames]

    scaled_frames[0].save(
        gif_path,
        save_all=True,
        append_images=scaled_frames[1:],
        duration=durations,
        loop=loop,
        disposal=2,
    )
    return gif_path


def export_tag_gifs(
    project: AsepriteProject,
    output_dir: Union[str, Path],
    character_id: str,
    scale: int = 4,
    loop: int = 0,
) -> Dict[str, str]:
    """
    Exports individual looping GIFs for each tagged animation in the project (e.g. idle.gif, move.gif).
    """
    out_dir = Path(output_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    all_frames = project.get_all_frame_images()
    if not all_frames:
        return {}

    exported: Dict[str, str] = {}
    for tag in project.sprite.tags:
        from_f = max(0, min(tag.from_frame, len(all_frames) - 1))
        to_f = max(0, min(tag.to_frame, len(all_frames) - 1))
        if from_f > to_f:
            from_f, to_f = to_f, from_f

        tag_frames = []
        durations = []
        for i in range(from_f, to_f + 1):
            sf = all_frames[i].resize(
                (all_frames[i].width * scale, all_frames[i].height * scale),
                Image.Resampling.NEAREST
            )
            tag_frames.append(sf)
            d = 100
            if i < len(project.sprite.frames):
                d = project.sprite.frames[i].duration_ms
            durations.append(d)

        if tag_frames:
            tag_gif_path = out_dir / f"{character_id}_{tag.name}.gif"
            tag_frames[0].save(
                tag_gif_path,
                save_all=True,
                append_images=tag_frames[1:],
                duration=durations,
                loop=loop,
                disposal=2,
            )
            exported[tag.name] = str(tag_gif_path)

    return exported


def export_pixilart_project(
    project: AsepriteProject,
    output_pixil: Union[str, Path],
    title: str = "Pixilart Asset",
    fps: int = 10,
) -> Path:
    """
    Exports an AsepriteProject into a valid .pixil JSON project format
    compatible with Pixilart web and desktop editors.
    """
    pixil_path = Path(output_pixil).resolve()
    pixil_path.parent.mkdir(parents=True, exist_ok=True)

    frames_img = project.get_all_frame_images()
    if not frames_img:
        raise ValueError("Project contains no frames to export.")

    w = project.width
    h = project.height

    palette_set = set()
    pixil_frames = []

    for idx, frame in enumerate(frames_img):
        rgba = frame.convert("RGBA")
        pixels = []
        dur_ms = 100
        if idx < len(project.sprite.frames):
            dur_ms = project.sprite.frames[idx].duration_ms

        for y in range(h):
            for x in range(w):
                r, g, b, a = rgba.getpixel((x, y))
                if a > 0:
                    hex_color = f"#{r:02x}{g:02x}{b:02x}"
                    palette_set.add(hex_color)
                    pixels.append({
                        "x": x,
                        "y": y,
                        "color": hex_color,
                        "opacity": round(a / 255.0, 2),
                    })

        pixil_frames.append({
            "frame_index": idx,
            "duration_ms": dur_ms,
            "layers": [
                {
                    "name": "Layer 1",
                    "opacity": 1.0,
                    "visible": True,
                    "pixels": pixels,
                }
            ],
        })

    pixil_data = {
        "version": "1.0.0",
        "format": "pixil",
        "title": title,
        "width": w,
        "height": h,
        "fps": fps,
        "palette": sorted(list(palette_set)),
        "frames": pixil_frames,
    }

    with open(pixil_path, "w", encoding="utf-8") as f:
        json.dump(pixil_data, f, indent=2)

    return pixil_path


def export_godot_tileset(
    tileset_meta: Dict[str, Any],
    sheet_texture_res_path: str,
    output_tres_path: Union[str, Path],
    terrain_name: Optional[str] = None,
) -> Path:
    """
    Exports a 100% syntactically valid Godot 4.x TileSet (.tres) resource.
    Configures TileSetAtlasSource, terrain peering bits, and physics collision polygons.
    """
    tres_path = Path(output_tres_path).resolve()
    tres_path.parent.mkdir(parents=True, exist_ok=True)

    tile_size = int(tileset_meta.get("tile_size", 16))
    theme = terrain_name or tileset_meta.get("theme", "terrain")
    tiles = tileset_meta.get("tiles", [])

    lines = [
        '[gd_resource type="TileSet" load_steps=3 format=3]',
        "",
        f'[ext_resource type="Texture2D" path="{sheet_texture_res_path}" id="1_tex"]',
        "",
        '[sub_resource type="TileSetAtlasSource" id="TileSetAtlasSource_1"]',
        'texture = ExtResource("1_tex")',
        f'texture_region_size = Vector2i({tile_size}, {tile_size})',
    ]

    for t in tiles:
        col = t.get("col", 0)
        row = t.get("row", 0)
        coord_key = f"{col}:{row}/0"
        lines.append(f"{coord_key} = 0")
        lines.append(f"{coord_key}/terrain_set = 0")
        lines.append(f"{coord_key}/terrain = 0")

        # Collision polygon
        poly = t.get("collision_polygon")
        if poly:
            points_str = ", ".join(f"{pt[0]}, {pt[1]}" for pt in poly)
            lines.append(f"{coord_key}/physics_layer_0/polygon_0/points = PackedVector2Array({points_str})")

        # Godot Peering bits
        peering_bits = t.get("godot_peering_bits", {})
        for bit_name, val in peering_bits.items():
            lines.append(f"{coord_key}/terrains_peering_bit/{bit_name} = {val}")

    lines.extend([
        "",
        "[resource]",
        "physics_layer_0/collision_layer = 1",
        "terrain_set_0/mode = 0",
        f'terrain_set_0/terrain_0/name = "{theme}"',
        "terrain_set_0/terrain_0/color = Color(0.427, 0.667, 0.173, 1)",
        'sources/0 = SubResource("TileSetAtlasSource_1")',
        "",
    ])

    with open(tres_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    return tres_path

