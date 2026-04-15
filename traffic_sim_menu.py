"""
Traffic Simulation with Interactive Menu
Asks user for values at runtime
Now includes Unequal Demand extension option
"""

from traffic_sim import Intersection, Car
import random

class UnequalIntersection(Intersection):
    """Extended intersection with per-lane arrival rates"""
    def __init__(self, rates={'N':0.6, 'S':0.6, 'E':0.2, 'W':0.2}, 
                 control_strategy='adaptive', green_duration=30):
        super().__init__(arrival_rate=0.4, control_strategy=control_strategy, 
                        green_duration=green_duration)
        self.lane_rates = rates
        
    def generate_cars(self):
        """Generate cars with lane-specific rates"""
        for lane in self.lanes.keys():
            if random.random() < self.lane_rates[lane]:
                new_car = Car(self.car_counter, lane, self.time)
                self.lanes[lane].insert(0, new_car)
                self.car_counter += 1

def get_user_input():
    """Get simulation parameters from user"""
    print("\n" + "="*50)
    print("TRAFFIC SIMULATION CONFIGURATOR")
    print("="*50)
    
    # Arrival rate
    while True:
        try:
            rate = float(input("\nCar arrival rate (0.1 to 0.8, default 0.3): ") or 0.3)
            if 0.05 <= rate <= 1.0:
                break
            print("Please enter a value between 0.05 and 1.0")
        except ValueError:
            print("Please enter a number")
    
    # Control strategy
    while True:
        control = input("Control strategy (fixed/adaptive, default fixed): ").lower()
        if control in ['fixed', 'adaptive', '']:
            control = control if control else 'fixed'
            break
        print("Please enter 'fixed' or 'adaptive'")
    
    # Green duration
    while True:
        try:
            green = int(input("Green light duration in seconds (10-60, default 30): ") or 30)
            if 5 <= green <= 120:
                break
            print("Please enter a value between 5 and 120")
        except ValueError:
            print("Please enter a whole number")
    
    # Simulation duration
    while True:
        try:
            duration = int(input("Simulation duration in seconds (50-500, default 200): ") or 200)
            if 10 <= duration <= 1000:
                break
            print("Please enter a value between 10 and 1000")
        except ValueError:
            print("Please enter a whole number")
    
    # Verbose output
    verbose = input("Show detailed output? (y/n, default n): ").lower() == 'y'
    
    # Unequal demand option
    unequal = input("\nUse unequal demand per lane? (y/n, default n): ").lower() == 'y'
    
    rates = None
    if unequal:
        print("\n📊 UNEQUAL DEMAND SETUP")
        print("   (Higher rate = more traffic, e.g., 0.6 = heavy, 0.2 = light)")
        print("-" * 40)
        n_rate = float(input("North lane arrival rate (0.1-0.8): ") or 0.6)
        s_rate = float(input("South lane arrival rate (0.1-0.8): ") or 0.6)
        e_rate = float(input("East lane arrival rate (0.1-0.8): ") or 0.2)
        w_rate = float(input("West lane arrival rate (0.1-0.8): ") or 0.2)
        rates = {'N':n_rate, 'S':s_rate, 'E':e_rate, 'W':w_rate}
    
    return rate, control, green, duration, verbose, unequal, rates

def main():
    # Get user inputs
    arrival_rate, control, green_duration, duration, verbose, unequal, rates = get_user_input()
    
    # Display summary
    print("\n" + "="*50)
    print("RUNNING SIMULATION WITH:")
    print(f"  ✓ Arrival rate: {arrival_rate} cars/sec")
    print(f"  ✓ Control: {control}")
    print(f"  ✓ Green duration: {green_duration} seconds")
    print(f"  ✓ Duration: {duration} seconds")
    if unequal:
        print(f"  ✓ UNEQUAL DEMAND ENABLED:")
        print(f"     North: {rates['N']}, South: {rates['S']}, East: {rates['E']}, West: {rates['W']}")
    else:
        print(f"  ✓ Equal demand (all lanes: {arrival_rate})")
    print("="*50 + "\n")
    
    # Run simulation (with or without unequal demand)
    if unequal:
        sim = UnequalIntersection(rates, control, green_duration)
    else:
        sim = Intersection(arrival_rate, control, green_duration)
    
    sim.run(duration=duration, verbose=verbose)
    sim.plot_results()
    
    # Show statistics
    stats = sim.get_statistics()
    print("\n" + "="*50)
    print("FINAL STATISTICS")
    print("="*50)
    print(f"Total cars served: {stats['total_cars_served']}")
    print(f"Average waiting time: {stats['avg_wait_time']:.2f} seconds")
    print(f"Maximum waiting time: {stats['max_wait_time']:.2f} seconds")
    
    if unequal:
        print("\n📊 PER-LANE WAITING TIMES:")
        print(f"  North lane: {stats['avg_wait_by_lane']['N']:.2f} seconds")
        print(f"  South lane: {stats['avg_wait_by_lane']['S']:.2f} seconds")
        print(f"  East lane:  {stats['avg_wait_by_lane']['E']:.2f} seconds")
        print(f"  West lane:  {stats['avg_wait_by_lane']['W']:.2f} seconds")
    
    # Ask if user wants to run again
    again = input("\nRun another simulation? (y/n): ").lower()
    if again == 'y':
        print("\n" + "="*50)
        main()
    else:
        print("\n✅ Simulation complete. Goodbye!")

if __name__ == "__main__":
    main()