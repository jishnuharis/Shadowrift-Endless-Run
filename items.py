from settings import *


class Item():
    def __init__(self, name, x, y):
        self.name = name
        self.rect = pygame.Rect(x, y, 32, 32)
        self.image = pygame.Surface((32, 32))
        self.image.fill((255, 255, 0))

    def draw(self, screen):
        screen.blit(self.image, self.rect.topleft)