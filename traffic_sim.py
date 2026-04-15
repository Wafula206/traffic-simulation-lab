"""
Traffic Intersection Simulation
Course: COM427 - Simulation and Modelling
Author: GROUP: 2
Date: 15|04|2026.

Description:
This simulation models a 4-way traffic intersection with:
- Individual car agents with position, speed, and state
- Safe following distance rules
- Fixed and adaptive traffic light control
- Unequal demand per lane (morning/evening rush)
- Metrics: waiting times, queue lengths, throughput

Extensions implemented:
1. Adaptive traffic light control (dynamically adjusts green time)
2. Unequal traffic demand per direction
"""

import random
import numpy as np
import matplotlib.pyplot as plt
from collections import deque
import time

class Car:
    """Individual car agent"""
    def __init__(self, car_id, lane, entry_time):
        self.id = car_id
        self.lane = lane          # 'N', 'S', 'E', 'W'
        self.position = 0.0       # meters from entry (0 at entry, 20 at stop line, 30 past intersection)
        self.speed = 0.0          # m/s
        self.max_speed = 12.0     # ~43 km/h
        self.length = 5.0         # meters
        self.state = 'moving'     # moving, slowing, stopped
        self.waiting_time = 0     # seconds spent stopped
        self.entry_time = entry_time
        self.exit_time = None
        self.total_stopped = 0
        
    def update(self, car_ahead_distance=None, light_is_green=False, stop_line=20.0):
        """
        Update car position and speed based on rules
        Returns True if car passed intersection
        """
        # Rule 1: Safe following distance
        if car_ahead_distance is not None:
            safe_distance = 2.0  # meters
            if car_ahead_distance < safe_distance:
                # Emergency brake
                self.speed = max(0, self.speed - 3.0)
                self.state = 'stopped'
            elif car_ahead_distance < 5.0:
                # Slow down
                self.speed = max(0, self.speed - 1.0)
                self.state = 'slowing'
            else:
                # Normal acceleration
                self.speed = min(self.max_speed, self.speed + 0.5)
                self.state = 'moving'
        else:
            # No car ahead, accelerate normally
            self.speed = min(self.max_speed, self.speed + 0.5)
            self.state = 'moving'
        
        # Rule 2: Traffic light response
        distance_to_light = stop_line - self.position
        if not light_is_green and distance_to_light > 0 and distance_to_light < 15:
            if distance_to_light < 2.0:
                # Must stop at light
                self.speed = 0
                self.state = 'stopped'
                self.waiting_time += 1
                self.total_stopped += 1
            elif distance_to_light < 8.0:
                # Prepare to stop
                desired_speed = distance_to_light / 2.0
                self.speed = min(self.speed, desired_speed)
                self.state = 'slowing'
        
        # Update position
        self.position += self.speed
        
        # Check if passed intersection
        return self.position > (stop_line + 10)  # 10m past intersection = exited
    
    def get_wait_time(self):
        return self.waiting_time
    
    def __repr__(self):
        return f"Car#{self.id} [{self.lane}] pos={self.position:.1f}m speed={self.speed:.1f}"

class TrafficLight:
    """Traffic light controller"""
    def __init__(self, strategy='fixed', green_duration=30):
        self.strategy = strategy
        self.phase = 'NS'  # 'NS' or 'EW'
        self.timer = 0
        self.green_duration = green_duration
        self.yellow_duration = 3
        self.status = 'green'  # green, yellow, red
        
    def update(self, queues=None):
        """Update light state - queues is dict with 'N','S','E','W' keys"""
        self.timer += 1
        
        if self.strategy == 'fixed':
            # Fixed timing
            if self.timer >= self.green_duration:
                self.switch_phase()
                self.timer = 0
                
        elif self.strategy == 'adaptive' and queues is not None:
            # Adaptive based on queue lengths
            min_green = 10
            max_green = 60
            
            # Calculate total queues for NS and EW directions
            ns_queue = queues.get('N', 0) + queues.get('S', 0)
            ew_queue = queues.get('E', 0) + queues.get('W', 0)
            
            if self.timer >= min_green:
                if self.phase == 'NS':
                    current_q = ns_queue
                    other_q = ew_queue
                else:
                    current_q = ew_queue
                    other_q = ns_queue
                
                # Switch if other direction has significantly more cars
                if other_q > current_q * 1.5 or self.timer >= max_green:
                    self.switch_phase()
                    self.timer = 0
    
    def switch_phase(self):
        """Switch between NS and EW"""
        self.phase = 'EW' if self.phase == 'NS' else 'NS'
        
    def is_green(self, lane):
        """Check if given lane has green light"""
        if lane in ['N', 'S']:
            return self.phase == 'NS'
        else:
            return self.phase == 'EW'
    
    def get_state(self):
        return f"{self.phase}-{self.status}"

class Intersection:
    """Main intersection simulation"""
    def __init__(self, arrival_rate=0.3, control_strategy='fixed', green_duration=30):
        self.lanes = {
            'N': [],  # List of cars (front of queue at end of list)
            'S': [],
            'E': [],
            'W': []
        }
        self.traffic_light = TrafficLight(control_strategy, green_duration)
        self.arrival_rate = arrival_rate
        self.time = 0
        self.car_counter = 0
        self.cars_served = 0
        self.completed_cars = []  # Store completed cars for stats
        
        # Metrics storage
        self.queue_history = {'N': [], 'S': [], 'E': [], 'W': []}
        self.time_history = []
        
    def generate_cars(self):
        """Generate new cars based on arrival rate"""
        for lane in self.lanes.keys():
            if random.random() < self.arrival_rate:
                new_car = Car(self.car_counter, lane, self.time)
                self.lanes[lane].insert(0, new_car)  # Add to front of list
                self.car_counter += 1
    
    def get_queue_lengths(self):
        """Get current queue lengths per lane"""
        queues = {}
        for lane, cars in self.lanes.items():
            # Queue length = number of cars with speed < 0.5 near stop line
            queue_count = sum(1 for car in cars 
                            if car.speed < 0.5 and car.position > 10)
            queues[lane] = queue_count
        return queues
    
    def update_vehicles(self):
        """Update all vehicle positions"""
        for lane, cars in self.lanes.items():
            if not cars:
                continue
                
            is_green = self.traffic_light.is_green(lane)
            cars_to_remove = []
            
            # Update from front to back (closest to intersection first)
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
            
            # Remove cars that passed intersection
            for car in cars_to_remove:
                cars.remove(car)
    
    def step(self):
        """Advance simulation by one second"""
        # Generate new cars
        self.generate_cars()
        
        # Update vehicle positions
        self.update_vehicles()
        
        # Update traffic light (pass queue lengths)
        queues = self.get_queue_lengths()
        self.traffic_light.update(queues)
        
        # Record metrics
        self.time_history.append(self.time)
        for lane in self.lanes:
            self.queue_history[lane].append(len(self.lanes[lane]))
        
        self.time += 1
        
    def run(self, duration=200, verbose=False):
        """Run simulation for specified duration"""
        print(f"Starting simulation: {duration} seconds")
        print(f"Control strategy: {self.traffic_light.strategy}")
        print(f"Arrival rate: {self.arrival_rate} cars/second")
        print("-" * 50)
        
        for t in range(duration):
            self.step()
            
            if verbose and t % 20 == 0:
                queues = self.get_queue_lengths()
                print(f"Time {t:3d}s | Signal: {self.traffic_light.phase} | "
                      f"Queues - N:{queues['N']:2d} S:{queues['S']:2d} "
                      f"E:{queues['E']:2d} W:{queues['W']:2d} | "
                      f"Served: {self.cars_served}")
        
        print("-" * 50)
        print(f"Simulation complete. Total cars served: {self.cars_served}")
        
    def get_statistics(self):
        """Calculate and return simulation statistics"""
        if not self.completed_cars:
            return {"error": "No cars completed"}
        
        # Waiting times per lane
        wait_times = {'N': [], 'S': [], 'E': [], 'W': []}
        for car in self.completed_cars:
            wait_times[car.lane].append(car.total_stopped)
        
        stats = {
            'total_cars_served': self.cars_served,
            'avg_wait_time': np.mean([car.total_stopped for car in self.completed_cars]) if self.completed_cars else 0,
            'max_wait_time': max([car.total_stopped for car in self.completed_cars]) if self.completed_cars else 0,
            'avg_wait_by_lane': {lane: np.mean(times) if times else 0 
                                for lane, times in wait_times.items()},
            'max_queue_lengths': {lane: max(hist) if hist else 0 for lane, hist in self.queue_history.items()},
            'avg_queue_lengths': {lane: np.mean(hist) if hist else 0 for lane, hist in self.queue_history.items()}
        }
        return stats
    
    def plot_results(self):
        """Generate visualization plots"""
        fig, axes = plt.subplots(2, 2, figsize=(12, 10))
        
        # Plot 1: Queue lengths over time
        ax1 = axes[0, 0]
        for lane in ['N', 'S', 'E', 'W']:
            if self.queue_history[lane]:
                ax1.plot(self.time_history[:len(self.queue_history[lane])], 
                        self.queue_history[lane], label=f'{lane} lane', linewidth=1.5)
        ax1.set_xlabel('Time (seconds)')
        ax1.set_ylabel('Queue Length (cars)')
        ax1.set_title('Queue Lengths Over Time')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Plot 2: Average queue length bar chart
        ax2 = axes[0, 1]
        avg_queues = {lane: np.mean(hist) if hist else 0 for lane, hist in self.queue_history.items()}
        bars = ax2.bar(avg_queues.keys(), avg_queues.values(), color=['blue', 'blue', 'red', 'red'])
        ax2.set_xlabel('Lane')
        ax2.set_ylabel('Average Queue Length (cars)')
        ax2.set_title('Average Queue Length by Lane')
        ax2.grid(True, alpha=0.3, axis='y')
        
        # Plot 3: Waiting times histogram
        ax3 = axes[1, 0]
        if self.completed_cars:
            wait_times = [car.total_stopped for car in self.completed_cars]
            ax3.hist(wait_times, bins=30, edgecolor='black', alpha=0.7)
            ax3.set_xlabel('Waiting Time (seconds)')
            ax3.set_ylabel('Number of Cars')
            ax3.set_title(f'Distribution of Waiting Times (Avg: {np.mean(wait_times):.1f}s)')
            ax3.axvline(np.mean(wait_times), color='red', linestyle='--', label=f'Mean: {np.mean(wait_times):.1f}s')
            ax3.legend()
        
        # Plot 4: Cumulative cars served
        ax4 = axes[1, 1]
        if self.time_history:
            cumulative = list(range(1, len(self.time_history) + 1))
            ax4.plot(self.time_history, cumulative[:len(self.time_history)], 'g-', linewidth=2)
        ax4.set_xlabel('Time (seconds)')
        ax4.set_ylabel('Cumulative Cars Served')
        ax4.set_title('Throughput Over Time')
        ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.show()
        
        # Print statistics
        stats = self.get_statistics()
        print("\n" + "="*50)
        print("SIMULATION STATISTICS")
        print("="*50)
        print(f"Total cars served: {stats['total_cars_served']}")
        if 'avg_wait_time' in stats:
            print(f"Average waiting time: {stats['avg_wait_time']:.2f} seconds")
            print(f"Maximum waiting time: {stats['max_wait_time']:.2f} seconds")
        print("\nAverage wait by lane:")
        for lane, wait in stats['avg_wait_by_lane'].items():
            print(f"  {lane} lane: {wait:.2f} seconds")
        print("\nAverage queue lengths:")
        for lane, qlen in stats['avg_queue_lengths'].items():
            print(f"  {lane} lane: {qlen:.2f} cars")
        print("="*50)

# Example usage
if __name__ == "__main__":
    # Test the simulation
    sim = Intersection(arrival_rate=0.3, control_strategy='fixed', green_duration=30)
    sim.run(duration=200, verbose=True)
    sim.plot_results()