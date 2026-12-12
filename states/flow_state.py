from abc import ABC, abstractmethod
import pygame
import pygame_gui


class FlowState(ABC):
    @abstractmethod
    def get_manager(self) -> pygame_gui.UIManager:
        pass

    @abstractmethod
    def handle_event(self, event: pygame.event.Event) -> "FlowState":
        pass
