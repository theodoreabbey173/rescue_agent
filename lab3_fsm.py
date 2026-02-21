import asyncio
from spade.agent import Agent
from spade.behaviour import FSMBehaviour, State
from spade.message import Message

# 1. STATE DEFINITIONS
STATE_PATROL = "STATE_PATROL"
STATE_RESCUE = "STATE_RESCUE"
STATE_REPORT = "STATE_REPORT"

# 2. STATE CLASSES (The Logic)
class PatrolState(State):
    """The agent wanders until it receives a signal from the sensor."""
    async def run(self):
        print("--- [PATROL] Monitoring area for sensor data... ---")
        # Listen for an 'emergency' message for 10 seconds
        msg = await self.receive(timeout=10)
        
        if msg and "emergency" in msg.body.lower():
            print(f"!!! REACTIVE EVENT: Emergency signal received from {msg.sender} !!!")
            self.set_next_state(STATE_RESCUE)
        else:
            # Loop back to patrol if no message is received
            self.set_next_state(STATE_PATROL)

class RescueState(State):
    """The reactive state triggered by an event."""
    async def run(self):
        print("--- [RESCUE] Goal: Executing emergency protocols... ---")
        await asyncio.sleep(2) # Simulating action time
        print("--- [RESCUE] Operations successful. ---")
        self.set_next_state(STATE_REPORT)

class ReportState(State):
    """The final state to document the mission."""
    async def run(self):
        print("--- [REPORT] Logging mission to HQ Database. ---")
        # Setting next state to None terminates the FSM
        self.set_next_state(None)

# 3. FSM BEHAVIOUR (The Skeleton)
class RescueFSMBehaviour(FSMBehaviour):
    async def on_start(self):
        print(f"FSM starting at initial state: {self.current_state}")

    async def on_end(self):
        print("FSM finished. Closing agent.")

# 4. AGENT CLASS (The Launcher)
class RescueAgent(Agent):
    async def setup(self):
        fsm = RescueFSMBehaviour()
        
        # Adding states to the FSM
        fsm.add_state(name=STATE_PATROL, state=PatrolState(), initial=True)
        fsm.add_state(name=STATE_RESCUE, state=RescueState())
        fsm.add_state(name=STATE_REPORT, state=ReportState())
        
        # Defining logical transitions
        fsm.add_transition(source=STATE_PATROL, dest=STATE_PATROL)
        fsm.add_transition(source=STATE_PATROL, dest=STATE_RESCUE)
        fsm.add_transition(source=STATE_RESCUE, dest=STATE_REPORT)
        
        self.add_behaviour(fsm)

# 5. EXECUTION
async def main():
    # Replace JID and Password with your registered credentials
    agent = RescueAgent("rescue_agent@localhost", "password123")
    
    # We keep this one line to allow local connection without official SSL
    agent.verify_security = False
    
    await agent.start()
    
    while agent.is_alive():
        try:
            await asyncio.sleep(1)
        except KeyboardInterrupt:
            break
    await agent.stop()

if __name__ == "__main__":
    asyncio.run(main())