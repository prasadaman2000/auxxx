from abc import ABC, abstractmethod
import pygame
import pygame_gui


class FlowState(ABC):
    def common_init(self, dimensions, manager):
        d_x, _ = dimensions
        self.exit_button = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((d_x - 80, 10), (60, 30)),
            text="QUIT",
            manager=manager,
        )

    def common_events(self, ui_button):
        if ui_button == self.exit_button:
            exit(0)

    @abstractmethod
    def get_manager(self) -> pygame_gui.UIManager:
        pass

    @abstractmethod
    def handle_event(self, event: pygame.event.Event) -> "FlowState":
        pass
