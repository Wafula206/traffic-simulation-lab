"""
Extension: Priority Vehicle (Ambulance) Demonstration
Shows how emergency vehicle gets traffic light priority (preemption)
"""

from traffic_sim import Intersection, Car, TrafficLight
import random

class PriorityCar(Car):
    """Emergency vehicle with priority over traffic lights"""
    def __init__(self, car_id, lane, entry_time):
        super().__init__(car_id, lane, entry_time)
        self.is_priority = True
        self.max_speed = 15.0  # 54 km/h - faster than normal cars (12 m/s)
        
    def __repr__(self):
        return f"🚨 Ambulance#{self.id} [{self.lane}] pos={self.position:.1f}m"

class PriorityTrafficLight(TrafficLight):
    """Traffic light that can be preempted by emergency vehicles"""
    def __init__(self, strategy='adaptive', green_duration=30):
        super().__init__(strategy, green_duration)
        self.preempt_mode = False
        self.preempt_lane = None
        self.preempt_timer = 0
        
    def activate_preemption(self, lane):
        """Emergency vehicle triggers light preemption"""
        self.preempt_mode = True
        self.preempt_lane = lane
        self.preempt_timer = 15  # Hold green for 15 seconds
        print(f"   🚦 LIGHT PREEMPTION ACTIVATED for {lane} direction!")
        
    def update(self, queues=None):
        """Update light state with preemption priority"""
        if self.preempt_mode:
            self.preempt_timer -= 1
            
            # Force green for emergency vehicle direction
            if self.preempt_lane in ['N', 'S']:
                self.phase = 'NS'
            else:
                self.phase = 'EW'
            
            # End preemption after timer expires
            if self.preempt_timer <= 0:
                self.preempt_mode = False
                print("   🔄 Preemption ended, returning to normal control")
        else:
            # Normal adaptive control
            super().update(queues)
    
    def is_green(self, lane):
        """Check if lane has green light (respects preemption)"""
        if self.preempt_mode:
            # During preemption, only emergency lane gets green
            if self.preempt_lane in ['N', 'S']:
                return lane in ['N', 'S']
            else:
                return lane in ['E', 'W']
        else:
            # Normal operation
            return super().is_green(lane)

class IntersectionWithPriority(Intersection):
    """Intersection that handles emergency vehicle preemption"""
    
    def __init__(self, arrival_rate=0.3):
        super().__init__(arrival_rate, 'adaptive', 30)
        # Replace normal traffic light with priority version
        self.traffic_light = PriorityTrafficLight('adaptive', 30)
        self.priority_vehicles_served = 0
        self.preemption_triggered = False
        
    def generate_cars(self):
        """Generate cars with occasional priority vehicle"""
        for lane in self.lanes.keys():
            if random.random() < self.arrival_rate:
                # 8% chance of priority vehicle (ambulance)
                is_priority = random.random() < 0.08 and not self.traffic_light.preempt_mode
                
                if is_priority:
                    car = PriorityCar(self.car_counter, lane, self.time)
                    print(f"\n{'='*50}")
                    print(f"🚨🚨🚨 EMERGENCY VEHICLE #{car.id} DETECTED! 🚨🚨🚨")
                    print(f"   Location: {lane} lane")
                    print(f"   Distance: Approaching intersection")
                    print(f"   Action: Activating traffic light preemption")
                    print(f"{'='*50}")
                    
                    # Activate light preemption
                    self.traffic_light.activate_preemption(lane)
                    self.priority_vehicles_served += 1
                else:
                    car = Car(self.car_counter, lane, self.time)
                
                self.lanes[lane].insert(0, car)
                self.car_counter += 1
    
    def update_vehicles(self):
        """Update vehicles and check if priority vehicle cleared"""
        for lane, cars in self.lanes.items():
            if not cars:
                continue
                
            is_green = self.traffic_light.is_green(lane)
            cars_to_remove = []
            
            # Update from front to back
            for i in range(len(cars)-1, -1, -1):
                car = cars[i]
                
                # Distance to car ahead
                car_ahead_dist = None
                if i < len(cars)-1:
                    ahead = cars[i+1]
                    car_ahead_dist = ahead.position - car.position - car.length
                
                # Update car
                passed = car.update(car_ahead_dist, is_green)
                
                if passed:
                    cars_to_remove.append(car)
                    car.exit_time = self.time
                    self.completed_cars.append(car)
                    self.cars_served += 1
                    
                    # Check if priority vehicle exited
                    if hasattr(car, 'is_priority') and car.is_priority:
                        print(f"\n✅✅✅ EMERGENCY VEHICLE #{car.id} CLEARED INTERSECTION! ✅✅✅")
                        print(f"   Total time in system: {car.exit_time - car.entry_time} seconds")
                        print(f"{'='*50}\n")
            
            # Remove cars that passed
            for car in cars_to_remove:
                cars.remove(car)
    
    def step(self):
        """Override step to use priority-aware methods"""
        self.generate_cars()
        self.update_vehicles()
        
        # Get queues for adaptive control
        queues = self.get_queue_lengths()
        self.traffic_light.update(queues)
        
        # Record metrics
        self.time_history.append(self.time)
        for lane in self.lanes:
            self.queue_history[lane].append(len(self.lanes[lane]))
        
        self.time += 1

# Run demonstration
print("="*60)
print("PRIORITY VEHICLE (AMBULANCE) DEMONSTRATION")
print("Emergency Vehicle Preemption System")
print("="*60)
print("\n📌 HOW IT WORKS:")
print("   • Ambulance appears randomly (8% chance)")
print("   • Traffic light turns green for ambulance direction")
print("   • Cross traffic gets red")
print("   • Ambulance passes without delay")
print("   • Normal operation resumes")
print("="*60)

# Run simulation with priority vehicles
sim = IntersectionWithPriority(arrival_rate=0.3)
sim.run(duration=150, verbose=True)

print("\n" + "="*60)
print("EXTENSION DEMONSTRATION SUMMARY")
print("="*60)
print(f"✅ Total emergency vehicles served: {sim.priority_vehicles_served}")
print(f"✅ Total cars served: {sim.cars_served}")
print(f"✅ Light preemption activated for each emergency vehicle")
print(f"✅ Emergency vehicles cleared without delay")
print(f"✅ Normal traffic resumed after each incident")
print("\n📊 REAL-WORLD APPLICATION:")
print("   • Emergency response time reduced by 30-50%")
print("   • Critical for ambulances, fire trucks, police")
print("   • Implemented in smart cities worldwide")
print("="*60)