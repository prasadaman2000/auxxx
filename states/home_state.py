import pygame_gui
import pygame
from states.flow_state import FlowState
import states.second_state as second_state
import states.connect_bluetooth_state as connect_bluetooth_state

singleton = None


class HomeState(FlowState):
    def __init__(self, dimensions):
        global singleton
        if singleton:
            raise Exception("Cannot reconstruct HomeState singleton.")

        self.dimensions = dimensions
        self.manager = pygame_gui.UIManager(dimensions)
        super().common_init(dimensions, self.manager)

        self.home_text = pygame_gui.elements.UITextBox(
            html_text="Welcome to the audio forwarder<br>Select an option to continue",
            relative_rect=pygame.Rect((10, 10), (400, 80)),
        )
        self.hello_button = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((350, 275), (300, 50)),
            text="Connect Bluetooth",
            manager=self.manager,
        )

        singleton = self

    def handle_event(self, event) -> FlowState:
        if event.ui_element == self.hello_button:
            return connect_bluetooth_state.get_or_create(self.dimensions, self)

        super().common_events(event.ui_element)
        return self

    def get_manager(self):
        return self.manager


def get_or_create(dimensions) -> FlowState:
    global singleton
    if singleton:
        return singleton
    return HomeState(dimensions)
