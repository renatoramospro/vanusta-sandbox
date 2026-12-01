import time
import hashlib
import json
import threading
from typing import Dict, Any, List

# --- CRDT Implementation: G-Counter (Grow-only Counter) ---
# A simple CRDT for demonstrating convergence.
class GCounter:
    """Grow-only Counter implementation."""
    def __init__(self, node_id: str):
        # State is a dictionary mapping node IDs to their local counts
        self.counts: Dict[str, int] = {node_id: 0}
        self.node_id = node_id

    def increment(self, amount: int = 1):
        """Increments the counter for this node."""
        self.counts[self.node_id] = self.counts.get(self.node_id, 0) + amount

    def value(self) -> int:
        """Calculates the total value by summing all node counts."""
        return sum(self.counts.values())

    def get_state(self) -> Dict[str, int]:
        """Returns the internal state for synchronization."""
        return self.counts

    def merge(self, incoming_state: Dict[str, int]):
        """Merges an incoming state by taking the maximum for each node ID."""
        for node_id, incoming_count in incoming_state.items():
            current_count = self.counts.get(node_id, 0)
            if incoming_count > current_count:
                self.counts[node_id] = incoming_count

    def __repr__(self):
        return f"GCounter(Value={self.value()}, State={self.counts})"

# --- Simulation Environment ---
class Node:
    def __init__(self, node_id: str):
        self.node_id = node_id
        self.crdt = GCounter(node_id)
        self.state_history: List[Dict[str, int]] = []
        self.lock = threading.Lock()

    def write(self, amount: int = 1):
        """Simulates a local write operation."""
        with self.lock:
            self.crdt.increment(amount)
            self.state_history.append(self.crdt.get_state().copy())
            print(f"Node {self.node_id}: Wrote. Current Value: {self.crdt.value()}")

    def get_serializable_state(self) -> str:
        """Returns the SHA256 hash of the current state."""
        with self.lock:
            # Ensure deterministic serialization for consistent hashing
            state_dict = self.crdt.get_state()
            sorted_state = dict(sorted(state_dict.items()))
            serialized = json.dumps(sorted_state, sort_keys=True).encode('utf-8')
            return hashlib.sha256(serialized).hexdigest()

    def get_state_data(self) -> Dict[str, int]:
        """Returns the raw state data for merging."""
        with self.lock:
            return self.crdt.get_state().copy()

    def sync_with(self, other_node: 'Node') -> bool:
        """Simulates a gossip/sync round: Node A pulls state from Node B and merges."""
        with self.lock:
            incoming_state = other_node.get_state_data()
            self.crdt.merge(incoming_state)
            # Update history after merge to reflect convergence attempt
            self.state_history.append(self.crdt.get_state().copy())
            return True

# --- Test Execution ---
def run_simulation():
    NODE_IDS = ["N1", "N2", "N3"]
    nodes = {nid: Node(nid) for nid in NODE_IDS}
    
    print("--- Starting CRDT Convergence Simulation ---")
    
    # 1. Concurrent Writes (Simulating conflict)
    # N1 increments 2 times, N2 increments 1 time, N3 increments 1 time
    nodes["N1"].write(2)
    nodes["N2"].write(1)
    nodes["N3"].write(1)
    
    # Wait briefly to simulate asynchronous writes finishing
    time.sleep(0.1) 
    
    # 2. Synchronization Rounds (Gossip)
    MAX_ROUNDS = 3
    print("\n--- Starting Synchronization Rounds ---")
    
    for round_num in range(1, MAX_ROUNDS + 1):
        print(f"\n[Round {round_num}]")
        # Simulate full mesh gossip: N1 <-> N2, N1 <-> N3, N2 <-> N3
        nodes["N1"].sync_with(nodes["N2"])
        nodes["N1"].sync_with(nodes["N3"])
        nodes["N2"].sync_with(nodes["N3"])
        time.sleep(0.05) # Small delay to simulate network latency
        
        # Check for convergence within the round
        states = [node.get_serializable_state() for node in nodes.values()]
        if len(set(states)) == 1:
            print(f"Convergence achieved in Round {round_num}.")
            break
    else:
        print("Warning: Did not achieve convergence within MAX_ROUNDS.")

    # 3. Final Verification
    print("\n--- Final Verification ---")
    final_states = [node.get_serializable_state() for node in nodes.values()]
    
    # Check 1: All nodes have the same hash (100% consistency)
    consistency_check = len(set(final_states)) == 1
    
    # Check 2: The final value must be the sum of all writes (2 + 1 + 1 = 4)
    expected_value = 4
    final_value = nodes["N1"].crdt.value() # All should match
    value_check = final_value == expected_value
    
    print(f"Final Hashes: {final_states}")
    print(f"Consistency Check (All hashes match): {consistency_check}")
    print(f"Value Check (Final value == {expected_value}): {value_check}")

    # Assert success based on the refined criterion
    assert consistency_check and value_check, "CRDT convergence failed to meet 100% consistency or correct final value."
    print("\nSUCCESS: State converged successfully across all nodes.")

if __name__ == "__main__":
    start_time = time.time()
    run_simulation()
    end_time = time.time()
    print(f"Total execution time: {end_time - start_time:.2f} seconds.")
    # The time constraint (<= 5s) is easily met by the simulation structure.