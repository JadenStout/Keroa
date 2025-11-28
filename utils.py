import pygame

def get_sprites(spritesheet, animations):
    extracted_animations = {}
    frame_height_offset = 0

    for name, (size, frame_count, frame_speed) in animations.items():
        width, height = size
        extracted_animations[name] = []

        for frame in range(frame_count):
            frame_surface = spritesheet.subsurface(
                (frame * width, frame_height_offset, width, height)
            )
            extracted_animations[name].append(frame_surface)

        frame_height_offset += height

    return extracted_animations