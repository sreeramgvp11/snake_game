# state_machine.py
"""
Finite State Machine (FSM) engine. Manages state changes, transitions,
and delegates standard game loop processes (events, update, draw) to the active state.
"""

class StateMachine:
    def __init__(self):
        self.states = {}
        self.active_state = None

    def add_state(self, name, state_obj):
        """Registers a state in the state machine."""
        self.states[name] = state_obj
        state_obj.state_machine = self

    def change_state(self, name, *args, **kwargs):
        """Triggers a transition from the current active state to another."""
        if self.active_state:
            self.active_state.exit()
        
        self.active_state = self.states.get(name)
        if self.active_state:
            self.active_state.enter(*args, **kwargs)
        else:
            raise ValueError(f"State '{name}' is not registered in the State Machine.")

    def handle_events(self, events):
        """Delegates event processing to the active state."""
        if self.active_state:
            self.active_state.handle_events(events)

    def update(self):
        """Delegates game state update to the active state."""
        if self.active_state:
            self.active_state.update()

    def draw(self, surface):
        """Delegates visual rendering to the active state."""
        if self.active_state:
            self.active_state.draw(surface)
