import time
import hashlib
import json
import threading
from typing import Dict, Any, List

# --- CRDT Implementation: G-Counter (Grow-only Counter) ---
class GCounter:
    """Grow-only Counter implementation."""
    def __init__(self, node_id: str):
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

    def sync_with(self, other_node: 'Node') -> None:
        """Simulates a gossip/sync round: Node A pulls state from Node B and merges."""
        with self.lock:
            incoming_state = other_node.get_state_data()
            self.crdt.merge(incoming_state)
            # Corrected: Update history after merge
            self.state_history.append(self.crdt.get_state().copy())

def run_simulation():
    # Setup nodes
    nodes = {
        "N1": Node("N1"),
        "N2": Node("N2"),
        "N3": Node("N3")
    }
    
    # 1. Concurrent Writes (N1 writes 2, N2 writes 1, N3 writes 1)
    # Note: The original simulation implied N1 wrote 2, N2 wrote 1, N3 wrote 1.
    # We simulate this by calling write multiple times or adjusting the initial state if necessary.
    # Based on the original output: N1: 2, N2: 1, N3: 1.
    nodes["N1"].write(amount=2) # Simulating the total write of 2
    nodes["N2"].write(amount=1)
    nodes["N3"].write(amount=1)

    print("\n--- Starting Synchronization Rounds ---")
    
    MAX_ROUNDS = 5
    round_num = 0
    
    # 2. Gossip Synchronization Loop (Full Gossip)
    while round_num < MAX_ROUNDS:
        round_num += 1
        print(f"\n[Round {round_num}]")
        
        # Implement full gossip: every node syncs with every other node
        for node_a_id in nodes:
            node_a = nodes[node_a_id]
            for node_b_id in nodes:
                if node_a_id != node_b_id:
                    # A syncs with B (A merges B's state)
                    node_a.sync_with(nodes[node_b_id])
        
        # Check for convergence after the round
        states = [node.get_serializable_state() for node in nodes.values()]
        
        if len(set(states)) == 1:
            print(f"Convergence achieved in Round {round_num}.")
            break
        else:
            print("States still divergent after this round.")
            time.sleep(0.05) # Small delay to simulate network latency
    else:
        print("Warning: Did not achieve convergence within MAX_ROUNDS.")

    # 3. Final Verification
    print("\n--- Final Verification ---")
    final_states = [node.get_serializable_state() for node in nodes.values()]
    
    # Check 1: All nodes have the same hash (100% consistency)
    consistency_check = len(set(final_states)) == 1
    
    # Check 2: The final value must be the sum of all writes (2 + 1 + 1 = 4)
    expected_value = 4
    final_value = nodes["N1"].crdt.value() # All should match if consistent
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