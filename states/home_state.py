import pygame_gui
import pygame
from states.flow_state import FlowState
import states.second_state as second_state

singleton = None


class HomeState(FlowState):
    def __init__(self, dimensions):
        global singleton
        if singleton:
            raise Exception("Cannot reconstruct HomeState singleton.")

        self.dimensions = dimensions
        self.manager = pygame_gui.UIManager(dimensions)
        self.home_text = pygame_gui.elements.UITextBox(
            html_text="Welcome to the audio forwarder<br>Select an option to continue",
            relative_rect=pygame.Rect((10, 10), (400, 60)),
        )
        self.hello_button = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((350, 275), (100, 50)),
            text="Hi",
            manager=self.manager,
        )

        d_x, _ = dimensions
        self.exit_button = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((d_x - 60, 10), (50, 20)),
            text="QUIT",
            manager=self.manager,
        )

        singleton = self

    def handle_event(self, event) -> FlowState:
        if event.ui_element == self.hello_button:
            return second_state.get_or_create(self.dimensions, self)
        elif event.ui_element == self.exit_button:
            exit(0)
        return self

    def get_manager(self):
        return self.manager


def get_or_create(dimensions) -> FlowState:
    global singleton
    if singleton:
        return singleton
    return HomeState(dimensions)
