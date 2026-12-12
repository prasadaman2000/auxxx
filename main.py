import argparse
import pygame
import pygame_gui
import os


def push_to_fb1(surface: pygame.Surface):
    rgb565_surface = surface.convert(16, 0)
    with open("/dev/fb1", "wb") as fb:
        fb.write(rgb565_surface.get_buffer())


parser = argparse.ArgumentParser()
parser.add_argument(
    "-d",
    "--dry_run",
    action=argparse.BooleanOptionalAction,
    default=True,
    help="Whether this is running on the actual device or not",
)
args = parser.parse_args()

if not args.dry_run:
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    os.environ["SDL_FBDEV"] = "/dev/fb1"
    os.environ["SDL_MOUSEDRV"] = "TSLIB"
    os.environ["SDL_MOUSEDEV"] = "/dev/input/event0"

pygame.init()

DIMENSIONS = (480, 320)
pygame.display.set_caption("Quick Start")
# window_surface = pygame.display.set_mode(DIMENSIONS)
window_surface = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)

background = pygame.Surface(DIMENSIONS)
background.fill(pygame.Color("#000000"))

manager = pygame_gui.UIManager(DIMENSIONS)
hello_button = pygame_gui.elements.UIButton(
    relative_rect=pygame.Rect((350, 275), (100, 50)),
    text="Hi",
    manager=manager,
)
exit_button = pygame_gui.elements.UIButton(
    relative_rect=pygame.Rect((100, 200), (100, 50)),
    text="X",
    manager=manager,
)

manager2 = pygame_gui.UIManager(DIMENSIONS)
hello_button_2 = pygame_gui.elements.UIButton(
    relative_rect=pygame.Rect((350, 275), (100, 50)),
    text="Hello",
    manager=manager2,
)

clock = pygame.time.Clock()
is_running = True

current_manager = manager
while is_running:
    time_delta = clock.tick(10) / 1000.0
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            is_running = False
        if event.type == pygame_gui.UI_BUTTON_PRESSED:
            if event.ui_element == hello_button:
                current_manager = manager2
            elif event.ui_element == hello_button_2:
                current_manager = manager
            elif event.ui_element == exit_button:
                exit(0)

        current_manager.process_events(event)

    current_manager.update(time_delta)

    window_surface.blit(background, (0, 0))
    current_manager.draw_ui(window_surface)
    pygame.display.update()
    if not args.dry_run:
        push_to_fb1(window_surface)
