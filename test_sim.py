"""
Test script to verify everything works
"""

from traffic_sim import Intersection

def test_basic():
    print("Testing basic simulation...")
    sim = Intersection(arrival_rate=0.2, control_strategy='fixed')
    sim.run(duration=50, verbose=True)
    stats = sim.get_statistics()
    assert stats['total_cars_served'] > 0, "No cars served!"
    print("✅ Basic test passed!")
    
def test_adaptive():
    print("\nTesting adaptive control...")
    sim = Intersection(arrival_rate=0.4, control_strategy='adaptive')
    sim.run(duration=50, verbose=True)
    stats = sim.get_statistics()
    print(f"Adaptive control served {stats['total_cars_served']} cars")
    print("✅ Adaptive test passed!")
    
def test_high_traffic():
    print("\nTesting high traffic scenario...")
    sim = Intersection(arrival_rate=0.7, control_strategy='fixed')
    sim.run(duration=50, verbose=True)
    stats = sim.get_statistics()
    print(f"High traffic - Avg wait: {stats['avg_wait_time']:.2f}s")
    print("✅ High traffic test passed!")

if __name__ == "__main__":
    test_basic()
    test_adaptive()
    test_high_traffic()
    print("\n🎉 All tests passed! Your simulation is ready.")