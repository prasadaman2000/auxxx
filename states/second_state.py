import pygame_gui
import pygame
from states.flow_state import FlowState

singleton = None


class SecondState(FlowState):
    def __init__(self, dimensions, previous):
        global singleton
        if singleton:
            raise Exception("Cannot reconstruct SecondState singleton.")

        self.previous = previous
        self.manager = pygame_gui.UIManager(dimensions)
        d_x, d_y = dimensions
        self.exit_button = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((d_x - 60, 10), (50, 20)),
            text="QUIT",
            manager=self.manager,
        )
        self.bye_button = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((100, 200), (100, 50)),
            text="Bye",
            manager=self.manager,
        )

        singleton = self

    def handle_event(self, event) -> FlowState:
        if event.ui_element == self.bye_button:
            return self.previous
        elif event.ui_element == self.exit_button:
            exit(0)
        return self

    def get_manager(self):
        return self.manager


def get_or_create(dimensions, previous: FlowState) -> FlowState:
    global singleton
    if singleton:
        return singleton
    return SecondState(dimensions, previous)
