import pygame


class GameTimer:
    def __init__(self):
        self.start_ticks = None
        self.paused_ticks = 0
        self.is_running = False
        self.is_paused = False
        self.total_paused_time = 0
        self.paused_at = 0

    def start(self):
        self.start_ticks = pygame.time.get_ticks()
        self.paused_ticks = 0
        self.total_paused_time = 0
        self.is_running = True
        self.is_paused = False

    def stop(self):
        self.is_running = False
        self.is_paused = False

    def pause(self):
        if self.is_running and not self.is_paused:
            self.paused_at = pygame.time.get_ticks()
            self.is_paused = True

    def resume(self):
        if self.is_running and self.is_paused:
            self.total_paused_time += pygame.time.get_ticks() - self.paused_at
            self.is_paused = False

    def get_elapsed_time(self):
        if not self.is_running:
            return 0

        current_ticks = pygame.time.get_ticks()
        elapsed = 0

        if self.is_paused:
            elapsed = self.paused_at - self.start_ticks - self.total_paused_time
        else:
            elapsed = current_ticks - self.start_ticks - self.total_paused_time

        return max(0, elapsed / 1000.0)

    def draw(self, screen, font_size=36, color=(255, 255, 255)):
        elapsed_time = self.get_elapsed_time()
        minutes = int(elapsed_time // 60)
        seconds = int(elapsed_time % 60)

        # Format the time as MM:SS
        time_str = f"{minutes:02d}:{seconds:02d}"

        # Create font and render text

        font = pygame.font.Font("fonts/ShareTechMono-Regular.ttf", 40)
        timer_surface = font.render(time_str, True, color)

        # Position at top middle
        screen_width = screen.get_width()
        x = screen_width // 2 - timer_surface.get_width() // 2
        y = 10  # 10 pixels from top

        # Draw the timer
        screen.blit(timer_surface, (x, y))