import pygame_gui
import pygame
from states.flow_state import FlowState
import states.connect_bluetooth_state as connect_bluetooth_state
import states.sonos_state as sonos_state
import states.exit_state as exit_state

singleton = None


class HomeState(FlowState):
    def __init__(self, dimensions):
        global singleton
        if singleton:
            raise Exception("Cannot reconstruct HomeState singleton.")

        self.dimensions = dimensions
        self.manager = pygame_gui.UIManager(dimensions, "theme.json")
        super().common_init(dimensions, self.manager, self)
        self.menu_text = pygame_gui.elements.UITextBox(
            relative_rect=pygame.Rect((15, 20), (250, 40)),
            html_text="Select an option to continue",
            manager=self.manager,
            object_id=pygame_gui.core.ObjectID(object_id="#transparent_box"),
        )
        self.bluetooth_button = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((15, 90), (250, 40)),
            text="Connect Bluetooth",
            manager=self.manager,
        )

        self.sonos_button = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((15, 140), (250, 40)),
            text="Connect Sonos",
            manager=self.manager,
        )

        self.power_button = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((15, 190), (250, 40)),
            text="Power",
            manager=self.manager,
        )

        self.display_status("Welcome to the audio forwarder.")

        singleton = self

    def handle_event(self, event) -> FlowState:
        if event.ui_element == self.bluetooth_button:
            return connect_bluetooth_state.get_or_create(self.dimensions, self)
        if event.ui_element == self.sonos_button:
            return sonos_state.get_or_create(self.dimensions, self)
        if event.ui_element == self.power_button:
            return exit_state.get_or_create(self.dimensions, self)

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
