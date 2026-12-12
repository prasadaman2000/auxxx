import pygame
import pygame_gui

pygame.init()

pygame.display.set_caption("Quick Start")
window_surface = pygame.display.set_mode((800, 600))

background = pygame.Surface((800, 600))
background.fill(pygame.Color("#000000"))

manager = pygame_gui.UIManager((800, 600))
hello_button = pygame_gui.elements.UIButton(
    relative_rect=pygame.Rect((350, 275), (100, 50)),
    text="Say Hello 1",
    manager=manager,
)

manager2 = pygame_gui.UIManager((800, 600))
hello_button_2 = pygame_gui.elements.UIButton(
    relative_rect=pygame.Rect((350, 275), (100, 50)),
    text="Say Hello 2",
    manager=manager2,
)

clock = pygame.time.Clock()
is_running = True

current_manager = manager
while is_running:
    time_delta = clock.tick(60) / 1000.0
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            is_running = False
        if event.type == pygame_gui.UI_BUTTON_PRESSED:
            if event.ui_element == hello_button:
                current_manager = manager2
            elif event.ui_element == hello_button_2:
                current_manager = manager

        current_manager.process_events(event)

    current_manager.update(time_delta)

    window_surface.blit(background, (0, 0))
    current_manager.draw_ui(window_surface)

    pygame.display.update()
