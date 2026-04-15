"""
Quick test script without plots - for running multiple experiments
"""

from traffic_sim import Intersection

def run_test(arrival_rate, control, green_duration, duration=100):
    """Run a single test and return results"""
    print(f"\n{'='*60}")
    print(f"TEST: {control.upper()} control | {arrival_rate} cars/sec | {green_duration}s green")
    print(f"{'='*60}")
    
    sim = Intersection(
        arrival_rate=arrival_rate,
        control_strategy=control,
        green_duration=green_duration
    )
    sim.run(duration=duration, verbose=True)
    
    stats = sim.get_statistics()
    
    print(f"\n📊 RESULTS:")
    print(f"   Cars served: {stats['total_cars_served']}")
    print(f"   Avg waiting time: {stats['avg_wait_time']:.2f} seconds")
    print(f"   Max waiting time: {stats['max_wait_time']:.2f} seconds")
    
    return stats

# Run your comparison tests
print("\n" + "🔬"*20)
print("TRAFFIC SIMULATION EXPERIMENTS")
print("🔬"*20)

# Test 1: Fixed control, high traffic (your previous run)
run_test(arrival_rate=0.8, control='fixed', green_duration=45, duration=100)

# Test 2: Adaptive control, same parameters
run_test(arrival_rate=0.8, control='adaptive', green_duration=45, duration=100)

# Test 3: Fixed control, shorter green (see congestion)
run_test(arrival_rate=0.8, control='fixed', green_duration=15, duration=100)

# Test 4: Adaptive control, shorter green
run_test(arrival_rate=0.8, control='adaptive', green_duration=15, duration=100)

print("\n" + "="*60)
print("✅ ALL TESTS COMPLETE")
print("="*60)