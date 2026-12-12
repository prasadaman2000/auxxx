import pygame
import pygame_gui
import states.home_state as home_state

pygame.init()

DIMENSIONS = (480, 320)
pygame.display.set_caption("Quick Start")
# window_surface = pygame.display.set_mode(DIMENSIONS)
window_surface = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)

background = pygame.Surface(DIMENSIONS)
background.fill(pygame.Color("#CE33AA"))

clock = pygame.time.Clock()
is_running = True

current_state = home_state.HomeState(DIMENSIONS)
while is_running:
    time_delta = clock.tick(10) / 1000.0
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            is_running = False
        if event.type == pygame_gui.UI_BUTTON_PRESSED:
            current_state = current_state.handle_event(event)

        current_state.get_manager().process_events(event)

    current_state.get_manager().update(time_delta)

    window_surface.blit(background, (0, 0))
    current_state.get_manager().draw_ui(window_surface)
    pygame.display.update()
