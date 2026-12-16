import pygame_gui
import pygame
from states.flow_state import FlowState
import states.connect_bluetooth_state as connect_bluetooth_state

singleton = None


class HomeState(FlowState):
    def __init__(self, dimensions):
        global singleton
        if singleton:
            raise Exception("Cannot reconstruct HomeState singleton.")

        self.dimensions = dimensions
        self.manager = pygame_gui.UIManager(dimensions)
        super().common_init(dimensions, self.manager, self)
        self.hello_button = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((10, 90), (300, 50)),
            text="Connect Bluetooth",
            manager=self.manager,
        )
        self.display_status(
            "Welcome to the audio forwarder<br>Select an option to continue"
        )

        singleton = self

    def handle_event(self, event) -> FlowState:
        if event.ui_element == self.hello_button:
            return connect_bluetooth_state.get_or_create(self.dimensions, self)

        return super().common_events(event.ui_element)

    def get_manager(self):
        return self.manager

    def update(self):
        pass


def get_or_create(dimensions) -> FlowState:
    global singleton
    if singleton:
        return singleton
    return HomeState(dimensions)
