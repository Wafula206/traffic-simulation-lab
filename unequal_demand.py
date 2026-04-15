"""
Extension: Unequal Traffic Demand
Shows how adaptive control handles unbalanced traffic (morning/evening rush)
Updated with user input options
"""

import random
from traffic_sim import Intersection, Car
import matplotlib.pyplot as plt

class UnequalIntersection(Intersection):
    def __init__(self, rates={'N':0.6, 'S':0.6, 'E':0.2, 'W':0.2}):
        super().__init__(arrival_rate=0.4, control_strategy='adaptive', green_duration=30)
        self.lane_rates = rates
        
    def generate_cars(self):
        """Generate cars with lane-specific rates"""
        for lane in self.lanes.keys():
            if random.random() < self.lane_rates[lane]:
                new_car = Car(self.car_counter, lane, self.time)
                self.lanes[lane].insert(0, new_car)
                self.car_counter += 1

def run_scenario(rates, scenario_name):
    """Run a single scenario and return statistics"""
    print(f"\n{'='*60}")
    print(f"{scenario_name}")
    print(f"Rates - N:{rates['N']:.1f} S:{rates['S']:.1f} E:{rates['E']:.1f} W:{rates['W']:.1f}")
    print(f"{'='*60}")
    
    sim = UnequalIntersection(rates)
    sim.run(100, verbose=True)
    stats = sim.get_statistics()
    
    print(f"\n📊 RESULTS:")
    print(f"   North lane wait: {stats['avg_wait_by_lane']['N']:.2f} seconds")
    print(f"   South lane wait: {stats['avg_wait_by_lane']['S']:.2f} seconds")
    print(f"   East lane wait:  {stats['avg_wait_by_lane']['E']:.2f} seconds")
    print(f"   West lane wait:  {stats['avg_wait_by_lane']['W']:.2f} seconds")
    print(f"   Total cars served: {stats['total_cars_served']}")
    
    return stats

def compare_scenarios(scenario1_stats, scenario2_stats, scenario1_name, scenario2_name):
    """Create comparison bar chart"""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    lanes = ['North', 'South', 'East', 'West']
    
    # First scenario
    waits1 = [
        scenario1_stats['avg_wait_by_lane']['N'],
        scenario1_stats['avg_wait_by_lane']['S'],
        scenario1_stats['avg_wait_by_lane']['E'],
        scenario1_stats['avg_wait_by_lane']['W']
    ]
    
    # Determine colors based on which direction is heavy
    if scenario1_stats['avg_wait_by_lane']['N'] > scenario1_stats['avg_wait_by_lane']['E']:
        colors1 = ['blue', 'blue', 'red', 'red']
    else:
        colors1 = ['red', 'red', 'blue', 'blue']
    
    bars1 = ax1.bar(lanes, waits1, color=colors1)
    ax1.set_ylabel('Average Waiting Time (seconds)')
    ax1.set_title(scenario1_name)
    ax1.set_ylim(0, max(waits1) + 2)
    
    for i, v in enumerate(waits1):
        ax1.text(i, v + 0.1, f'{v:.1f}s', ha='center', fontweight='bold')
    
    # Second scenario
    waits2 = [
        scenario2_stats['avg_wait_by_lane']['N'],
        scenario2_stats['avg_wait_by_lane']['S'],
        scenario2_stats['avg_wait_by_lane']['E'],
        scenario2_stats['avg_wait_by_lane']['W']
    ]
    
    if scenario2_stats['avg_wait_by_lane']['E'] > scenario2_stats['avg_wait_by_lane']['N']:
        colors2 = ['red', 'red', 'blue', 'blue']
    else:
        colors2 = ['blue', 'blue', 'red', 'red']
    
    bars2 = ax2.bar(lanes, waits2, color=colors2)
    ax2.set_ylabel('Average Waiting Time (seconds)')
    ax2.set_title(scenario2_name)
    ax2.set_ylim(0, max(waits2) + 2)
    
    for i, v in enumerate(waits2):
        ax2.text(i, v + 0.1, f'{v:.1f}s', ha='center', fontweight='bold')
    
    plt.suptitle('Unequal Traffic Demand: Adaptive Control Response', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig('unequal_demand_results.png', dpi=150)
    plt.show()

def main():
    print("="*60)
    print("EXTENSION: UNEQUAL TRAFFIC DEMAND")
    print("Shows how adaptive control handles rush hour traffic")
    print("="*60)
    
    # Ask user for input method
    print("\nChoose mode:")
    print("1. Run default scenarios (Morning vs Evening Rush)")
    print("2. Enter custom rates for each lane")
    print("3. Quick demo (both scenarios automatically)")
    
    choice = input("\nEnter choice (1, 2, or 3): ") or "1"
    
    if choice == "1":
        # Default scenarios
        print("\n▶ Running DEFAULT SCENARIOS")
        
        # Morning rush: North/South heavy
        morning_stats = run_scenario(
            {'N':0.6, 'S':0.6, 'E':0.2, 'W':0.2},
            "MORNING RUSH: North-South Heavy (0.6) vs East-West Light (0.2)"
        )
        
        # Evening rush: East/West heavy
        evening_stats = run_scenario(
            {'N':0.2, 'S':0.2, 'E':0.6, 'W':0.6},
            "EVENING RUSH: East-West Heavy (0.6) vs North-South Light (0.2)"
        )
        
        # Compare
        compare_scenarios(morning_stats, evening_stats, 
                         "Morning Rush: N/S Heavy", "Evening Rush: E/W Heavy")
        
    elif choice == "2":
        # Custom rates from user
        print("\n▶ Enter CUSTOM TRAFFIC RATES")
        print("   (0.1 = light traffic, 0.6 = heavy traffic, 0.8 = very heavy)")
        print("-" * 50)
        
        n_rate = float(input("North lane arrival rate (0.1-0.8): ") or 0.4)
        s_rate = float(input("South lane arrival rate (0.1-0.8): ") or 0.4)
        e_rate = float(input("East lane arrival rate (0.1-0.8): ") or 0.4)
        w_rate = float(input("West lane arrival rate (0.1-0.8): ") or 0.4)
        
        scenario_name = f"CUSTOM SCENARIO: N:{n_rate} S:{s_rate} E:{e_rate} W:{w_rate}"
        
        stats = run_scenario(
            {'N':n_rate, 'S':s_rate, 'E':e_rate, 'W':w_rate},
            scenario_name
        )
        
        # Show single scenario bar chart
        fig, ax = plt.subplots(figsize=(10, 6))
        lanes = ['North', 'South', 'East', 'West']
        waits = [
            stats['avg_wait_by_lane']['N'],
            stats['avg_wait_by_lane']['S'],
            stats['avg_wait_by_lane']['E'],
            stats['avg_wait_by_lane']['W']
        ]
        
        # Color based on which direction has higher rates
        if n_rate > e_rate:
            colors = ['blue', 'blue', 'red', 'red']
        else:
            colors = ['red', 'red', 'blue', 'blue']
        
        bars = ax.bar(lanes, waits, color=colors)
        ax.set_ylabel('Average Waiting Time (seconds)')
        ax.set_title(f'Custom Traffic Pattern Results')
        ax.set_ylim(0, max(waits) + 2)
        
        for i, v in enumerate(waits):
            ax.text(i, v + 0.1, f'{v:.1f}s', ha='center', fontweight='bold')
        
        plt.tight_layout()
        plt.savefig('custom_unequal_demand.png', dpi=150)
        plt.show()
        
    else:
        # Quick demo - both scenarios with less output
        print("\n▶ Running QUICK DEMO...")
        
        print("\n[1/2] Testing Morning Rush...")
        morning = UnequalIntersection({'N':0.6, 'S':0.6, 'E':0.2, 'W':0.2})
        morning.run(100, verbose=False)
        morning_stats = morning.get_statistics()
        
        print("[2/2] Testing Evening Rush...")
        evening = UnequalIntersection({'N':0.2, 'S':0.2, 'E':0.6, 'W':0.6})
        evening.run(100, verbose=False)
        evening_stats = evening.get_statistics()
        
        # Print summary
        print("\n" + "="*60)
        print("QUICK DEMO RESULTS")
        print("="*60)
        print(f"\nMorning Rush (N/S Heavy):")
        print(f"   N/S avg wait: {(morning_stats['avg_wait_by_lane']['N'] + morning_stats['avg_wait_by_lane']['S'])/2:.2f}s")
        print(f"   E/W avg wait: {(morning_stats['avg_wait_by_lane']['E'] + morning_stats['avg_wait_by_lane']['W'])/2:.2f}s")
        print(f"   Cars served: {morning_stats['total_cars_served']}")
        
        print(f"\nEvening Rush (E/W Heavy):")
        print(f"   E/W avg wait: {(evening_stats['avg_wait_by_lane']['E'] + evening_stats['avg_wait_by_lane']['W'])/2:.2f}s")
        print(f"   N/S avg wait: {(evening_stats['avg_wait_by_lane']['N'] + evening_stats['avg_wait_by_lane']['S'])/2:.2f}s")
        print(f"   Cars served: {evening_stats['total_cars_served']}")
        
        compare_scenarios(morning_stats, evening_stats,
                         "Morning Rush: N/S Heavy", "Evening Rush: E/W Heavy")
    
    # Final insights
    print("\n" + "="*60)
    print("KEY INSIGHTS FOR LAB REPORT:")
    print("="*60)
    print("✅ Adaptive control automatically gives more green time")
    print("   to the heavier traffic direction")
    print("✅ Waiting times remain balanced despite unequal demand")
    print("✅ No need to manually reconfigure signals for rush hour")
    print("✅ System adapts in real-time to changing conditions")

if __name__ == "__main__":
    main()