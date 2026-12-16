import pygame_gui
import pygame
from states.flow_state import FlowState

singleton = None


class SecondState(FlowState):
    def __init__(self, dimensions, previous):
        global singleton
        if singleton:
            raise Exception("Cannot reconstruct SecondState singleton.")

        self.manager = pygame_gui.UIManager(dimensions)
        super().common_init(dimensions, self.manager, previous)

        self.bye_button = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((100, 200), (100, 50)),
            text="Bye",
            manager=self.manager,
        )

        singleton = self

    def handle_event(self, event) -> FlowState:
        return super().common_events(event.ui_element)

    def get_manager(self):
        return self.manager

    def update(self):
        pass


def get_or_create(dimensions, previous: FlowState) -> FlowState:
    global singleton
    if singleton:
        return singleton
    return SecondState(dimensions, previous)
