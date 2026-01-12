import threading
import time


class TrafficSignalSystem:
    def __init__(self, road_names):
        
        # road_names: List of road names (e.g., ["North", "South", "East", "West"])
        
        self.road_names = road_names
        self.is_running = False
        
        # Store signal states: "RED", "YELLOW", or "GREEN"
        self.signal_states = {}
        
        # Store remaining time for each signal in secs
        self.remaining_times = {}
        
        # Store signal durations (configurable)
        self.signal_durations = {}
        
        # Track which road currently has green light
        self.current_green_road_index = 0
        
        # Emergency mode flag
        self.emergency_mode = False
        
        # Initialize all roads with default durations, again they are configuranle
        for road in road_names:
            # Default durations: Red=30s, Yellow=5s, Green=25s
            self.signal_durations[road] = {
                "red": 30.0,
                "yellow": 5.0,
                "green": 25.0
            }
            
            # Start all roads with RED light
            self.signal_states[road] = "RED"
            self.remaining_times[road] = 30.0
        
        # Start with first road having GREEN light
        if road_names:
            first_road = road_names[0]
            self.signal_states[first_road] = "GREEN"
            self.remaining_times[first_road] = self.signal_durations[first_road]["green"]
    
    def start(self):
        self.is_running = True
        print("Traffic Signal System Started!")
        print(f"   Managing {len(self.road_names)} roads: {', '.join(self.road_names)}")
        
        # Start the control loop in a separate thread ,so we can manage emergency and dispaly on the main thread
        control_thread = threading.Thread(target=self._run_control_loop, daemon=True)
        control_thread.start()
    
    def stop(self):
        self.is_running = False
        print("\n Traffic Signal System Stopped!")
    
    def _run_control_loop(self):
        while self.is_running:
            # Wait 1 second before next update
            time.sleep(1)
            # Skip updates if emergency mode is active
            if self.emergency_mode:
                continue
            # Update all signals
            self._update_signals()
    
    def _update_signals(self):
        # Decrease remaining time for all signals by 1 second
        for road in self.road_names:
            self.remaining_times[road] -= 1
        
        # Check the road that currently has green light
        current_road = self.road_names[self.current_green_road_index]
        current_state = self.signal_states[current_road]
        current_time = self.remaining_times[current_road]
        
        # If time is up, change the signal
        if current_time <= 0:
            if current_state == "GREEN":
                # GREEN -> YELLOW
                self.signal_states[current_road] = "YELLOW"
                self.remaining_times[current_road] = self.signal_durations[current_road]["yellow"]
                print(f" {current_road}: GREEN → YELLOW")
            
            elif current_state == "YELLOW":
                # YELLOW -> RED
                self.signal_states[current_road] = "RED"
                self.remaining_times[current_road] = self.signal_durations[current_road]["red"]
                print(f" {current_road}: YELLOW → RED")
                
                # Move to next road and give it GREEN
                self.current_green_road_index = (self.current_green_road_index + 1) % len(self.road_names)
                next_road = self.road_names[self.current_green_road_index]
                
                self.signal_states[next_road] = "GREEN"
                self.remaining_times[next_road] = self.signal_durations[next_road]["green"]
                print(f" {next_road}: RED → GREEN")
    
    def set_duration(self, road_name, signal_type, duration):
        # Update the duration
        self.signal_durations[road_name][signal_type] = duration
        print(f"Updated {road_name} {signal_type.upper()} duration to {duration} seconds")
    
    def activate_emergency(self, emergency_type="GENERAL"):
        
        # emergency_type: Type of emergency (e.g., "FIRE_TRUCK", "AMBULANCE")
        self.emergency_mode = True
        
        # Turn all signals to RED
        for road in self.road_names:
            self.signal_states[road] = "RED"
            self.remaining_times[road] = 60.0  # Keep red for 60 seconds
        
        print(f"\n EMERGENCY MODE ACTIVATED: {emergency_type}")
        print("   All signals turned RED for emergency vehicle passage")
    
    def deactivate_emergency(self):
        """Deactivate emergency mode and resume normal operation"""
        self.emergency_mode = False
        
        # Reset all signals to RED
        for road in self.road_names:
            self.signal_states[road] = "RED"
            self.remaining_times[road] = 5.0
        
        # Start with first road having GREEN
        if self.road_names:
            first_road = self.road_names[0]
            self.current_green_road_index = 0
            self.signal_states[first_road] = "GREEN"
            self.remaining_times[first_road] = self.signal_durations[first_road]["green"]
        
        print("Emergency mode deactivated. Normal operation resumed.")
    
    def get_status(self):
        status = {}
        for road in self.road_names:
            status[road] = {
                "state": self.signal_states[road],
                "remaining_time": max(0, int(self.remaining_times[road]))
            }
        return status
    
    def display_status(self):
        print("\n" + "="*60)
        print("TRAFFIC SIGNAL STATUS")
        print("="*60)
        
        if self.emergency_mode:
            print("EMERGENCY MODE ACTIVE")
            print()
        
        for road in self.road_names:
            state = self.signal_states[road]
            time_left = max(0, int(self.remaining_times[road]))
            print(f"{road:12} | {state:6} | Time: {time_left:3d} seconds")
        
        print("="*60)

# Example run
if __name__ == "__main__":
    print("="*60)
    print("TRAFFIC CONTROL SIGNAL SYSTEM DEMO")
    print("="*60)
    
    # Step 1: Create a 4-way intersection
    roads = ["North", "South", "East", "West"]
    traffic_system = TrafficSignalSystem(roads)
    
    # Step 2: Start the system
    traffic_system.start()
    
    try:
        # Step 3: Display status every 5 seconds
        for i in range(12):
            time.sleep(5)
            traffic_system.display_status()
            
            # Step 4: Simulate emergency after 20 seconds
            if i == 3:
                print("\n Emergency vehicle (Ambulance) approaching!")
                traffic_system.activate_emergency("AMBULANCE")
                time.sleep(8)  # Emergency lasts 8 seconds
                traffic_system.deactivate_emergency()
            
            # Step 5: Demonstrate changing signal durations
            if i == 7:
                print("\n Adjusting signal durations...")
                traffic_system.set_duration("North", "green", 35)
                traffic_system.set_duration("North", "yellow", 7)
                traffic_system.set_duration("East", "green", 30)
    
    except KeyboardInterrupt:
        print("\n\nUser interrupted the system...")
    finally:
        traffic_system.stop()
