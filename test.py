# Draw airplane body
points = [
    (self.x, self.y - self.size // 2),  # nose
    (self.x - self.size // 3, self.y + self.size // 3),  # left wing
    (self.x, self.y),  # center
    (self.x + self.size // 3, self.y + self.size // 3),  # right wing
    (self.x, self.y - self.size // 2)  # back to nose
]
pygame.draw.polygon(surface, PLAYER_COLOR, points)

# Draw cockpit
pygame.draw.circle(surface, (200, 230, 255), (self.x, self.y - self.size // 6), self.size // 6)

# Draw engine trail
pygame.draw.line(surface, (255, 100, 50),
                 (self.x, self.y + self.size // 3),
                 (self.x, self.y + self.size // 2), 3)
