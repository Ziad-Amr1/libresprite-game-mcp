import struct

def parse_aseprite(path):
    print(f"=== ASEPRITE: {path} ===")
    with open(path, "rb") as f:
        data = f.read()
    
    file_size, magic, frames, width, height, color_depth, flags, speed = struct.unpack_from("<IHHHHHIH", data, 0)
    print(f"Header: size={file_size}, magic={hex(magic)}, frames={frames}, w={width}, h={height}, bpp={color_depth}, default_speed={speed}ms")
    
    offset = 128
    frame_durations = []
    for f_idx in range(frames):
        if offset + 16 > len(data):
            break
        bytes_in_frame, frame_magic, old_chunks, frame_duration = struct.unpack_from("<IHHH", data, offset)
        if frame_duration == 0:
            frame_duration = speed
        frame_durations.append(frame_duration)
        offset += bytes_in_frame
    print(f"Frame durations ({len(frame_durations)}): {frame_durations}")

parse_aseprite(r"E:\course\03_Programming_Data\game_dev\assets\_test\sample(idle_walk)\idle\idle.aseprite")
parse_aseprite(r"E:\course\03_Programming_Data\game_dev\assets\_test\sample(idle_walk)\walk\walk.aseprite")
