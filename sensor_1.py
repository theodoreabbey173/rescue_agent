import asyncio
from spade.agent import Agent
from spade.message import Message

class SensorAgent(Agent):
    async def setup(self):
        print(f"--- [SENSOR] Agent {self.jid} started. ---")

async def main():
    # 1. Initialize the sensor agent
    # Ensure this JID matches what the Rescue Agent expects
    sensor = SensorAgent("sensor_1@localhost", "password123")
    
    # Disable security for local lab connection
    sensor.verify_security = False
    
    await sensor.start()

    # 2. Prepare the Emergency Message
    # 'to' must match the JID of your Rescue Agent
    msg = Message(to="rescue_agent@localhost")
    msg.set_metadata("performative", "inform")
    msg.body = "emergency"  # The trigger word for the FSM transition
    
    # 3. Send the message
    await sensor.send(msg)
    print("--- [SENSOR] Emergency signal sent to Rescue Agent! ---")
    
    # Give it a moment to ensure the message is sent before closing
    await asyncio.sleep(2)
    await sensor.stop()
    print("--- [SENSOR] Task complete. Agent offline. ---")

if __name__ == "__main__":
    asyncio.run(main())