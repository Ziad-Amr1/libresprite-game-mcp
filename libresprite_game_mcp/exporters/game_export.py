"""
Game-engine exporters for sprite sheets, Godot 4 SpriteFrames and GIF previews.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional, Union
from PIL import Image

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

    for index, frame_image in enumerate(frames):
        col, row = index % cols, index // cols
        x, y = padding + col * cell_w, padding + row * cell_h
        sheet_img.paste(frame_image, (x, y))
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
    fps: float = 10.0,
    padding: int = 1,
) -> Path:
    """
    Export a valid Godot 4 SpriteFrames resource backed by AtlasTexture subresources.

    The atlas layout must match export_sprite_sheet_native(layout='horizontal',
    padding=padding). Frame durations are represented in seconds relative to fps.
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

    lines = [
        f'[gd_resource type="SpriteFrames" load_steps={len(frames) + 2} format=3]',
        "",
        f'[ext_resource type="Texture2D" path={json.dumps(texture_path)} id="1_texture"]',
        "",
    ]

    # Each frame has a concrete atlas region; the previous exporter referenced
    # AtlasTexture IDs without defining the corresponding subresources.
    for index in range(len(frames)):
        x = padding + index * (frame_w + padding)
        y = padding
        lines.extend([
            f'[sub_resource type="AtlasTexture" id="AtlasTexture_{index}"]',
            'atlas = ExtResource("1_texture")',
            f"region = Rect2({x}, {y}, {frame_w}, {frame_h})",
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
