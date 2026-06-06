import random

import pygame

from .constants import SCREEN_H, SCREEN_W, LIGHT_BLUE, WHITE


class Player:
    def __init__(self, frames):
        self.frames = frames
        self.x = 100
        self.y = SCREEN_H // 2 - 75
        self.w = 120
        self.h = 150
        self.speed = 4
        self.anim_frame = 0
        self.anim_timer = 0
        self.facing_left = False

    def move(self, keys):
        moving = False
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.x -= self.speed
            self.facing_left = False
            moving = True
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.x += self.speed
            self.facing_left = True
            moving = True
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.y -= self.speed
            moving = True
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.y += self.speed
            moving = True

        if moving and self.frames:
            self.anim_timer += 1
            if self.anim_timer >= 10:
                self.anim_frame = (self.anim_frame + 1) % len(self.frames)
                self.anim_timer = 0
        else:
            self.anim_frame = 0
            self.anim_timer = 0

        self.x = max(0, min(SCREEN_W - self.w, self.x))
        self.y = max(80, min(SCREEN_H - self.h - 20, self.y))

    def draw(self, surface):
        if self.frames:
            img = self.frames[self.anim_frame]
            if self.facing_left:
                img = pygame.transform.flip(img, True, False)
            surface.blit(img, (self.x, self.y))
        else:
            pygame.draw.rect(surface, LIGHT_BLUE, (self.x, self.y, self.w, self.h), border_radius=6)
            pygame.draw.rect(surface, WHITE, (self.x + 10, self.y + 8, 20, 16), border_radius=3)

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)


class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.vx = random.uniform(-2, 2)
        self.vy = random.uniform(-2, 2)
        self.life = random.randint(40, 80)
        self.color = color
        self.size = random.randint(3, 6)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        self.size = max(0, self.size - 0.08)

    def draw(self, surface):
        if self.life > 0:
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), int(self.size))
