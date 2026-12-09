
from datetime import datetime
from event_processor import validate_event

MEMORY_PRIORITY = {
    "safety": 5,
    "order": 4,
    "inventory": 3,
    "eta": 2,
    "general": 1
}

SOURCE_AUTHORITY = {
    "safety": {
        "SUPERVISOR": 4,
        "WMS": 3,
        "CARRIER": 2,
        "CUSTOMER": 1
    },
    "order": {
        "SUPERVISOR": 4,
        "CUSTOMER": 4,
        "WMS": 2,
        "CARRIER": 1
    },
    "inventory": {
        "WMS": 4,
        "SUPERVISOR": 3,
        "CARRIER": 2,
        "CUSTOMER": 1
    },
    "eta": {
        "CARRIER": 4,
        "SUPERVISOR": 3,
        "WMS": 2,
        "CUSTOMER": 1
    }
}


class MemoryManager:

    def __init__(self):
        self.event_history = []
        self.current_state = {}
        self.current_event_time = {}
        self.current_source_rank = {}
        self.processed_event_ids = set()
        self.supervisor_locked = set()
        self.dispatched_orders = set()
        self.quarantined_events = []
        self.escalation_queue = []
        self.recall_calls = 0
        self.recall_tokens = 0
        self.max_recall_calls = 2
        self.max_recall_tokens = 1500
        self.max_working_memory_tokens = 6000
        self.working_memory = {}
        self.working_memory_priorities = {}
    def start_recall_session(self):
        self.recall_calls = 0
        self.recall_tokens = 0
    def can_recall(self):
        if self.recall_calls >= self.max_recall_calls:
            return False

        if self.recall_tokens >= self.max_recall_tokens:
            return False

        return True
    def estimate_tokens(self, text):
        return max(1, (len(str(text)) + 3) // 4)
    def get_working_memory_tokens(self):
        memory_text = str(self.working_memory)
        return self.estimate_tokens(memory_text)
    def get_memory_priority(self, attribute):
        return MEMORY_PRIORITY.get(attribute, 1)
    def add_to_working_memory(self, key, value):
        updated_memory = self.working_memory.copy()
        updated_memory[key] = value

        estimated_tokens = self.estimate_tokens(str(updated_memory))

        if estimated_tokens > self.max_working_memory_tokens:
            return False

        self.working_memory[key] = value
        return True
    def add_prioritized_memory(self, key, value, attribute):
        priority = self.get_memory_priority(attribute)

        updated_memory = self.working_memory.copy()
        updated_priorities = self.working_memory_priorities.copy()

        updated_memory[key] = value
        updated_priorities[key] = priority

        while self.estimate_tokens(str(updated_memory)) > self.max_working_memory_tokens:

            lower_priority_items = [
                item for item in updated_priorities
                if updated_priorities[item] < priority
            ]

            if not lower_priority_items:
                return False

            lowest_item = min(
                lower_priority_items,
                key=lambda item: updated_priorities[item]
            )

            del updated_memory[lowest_item]
            del updated_priorities[lowest_item]

        self.working_memory = updated_memory
        self.working_memory_priorities = updated_priorities

        return True
    def record_recall(self, text):
        if not self.can_recall():
            return False

        estimated_tokens = self.estimate_tokens(text)

        if self.recall_tokens + estimated_tokens > self.max_recall_tokens:
            return False

        self.recall_calls += 1
        self.recall_tokens += estimated_tokens

        return True
    
    def recall_history(self, entity, attribute):
        if not self.can_recall():
            return []

        history = self.get_attribute_history(entity, attribute)

        # Pass 1: Rank relevant historical events
        ranked_history = self.rank_history_events(history)

        # Pass 2: Select events within the token budget
        selected_events = []
        remaining_tokens = self.max_recall_tokens - self.recall_tokens

        for event in ranked_history:
            event_tokens = self.estimate_tokens(str(event))

            if event_tokens > remaining_tokens:
                continue

            selected_events.append(event)
            remaining_tokens -= event_tokens

        if not selected_events:
            return []

        self.recall_calls += 1
        self.recall_tokens += (
            self.max_recall_tokens - self.recall_tokens - remaining_tokens
        )

        return selected_events
    def get_source_rank(self, event):
        attribute = event["attribute"]
        source = event["source"]

        return SOURCE_AUTHORITY.get(attribute, {}).get(source, 0)

    def add_event(self, event):

        if not validate_event(event):
            return False

        event_id = event["event_id"]
        if event_id in self.processed_event_ids:
            return False    

        self.processed_event_ids.add(event_id)
        self.event_history.append(event.copy())

        entity = event["entity_id"]
        attribute = event["attribute"]
        key = (entity, attribute)
        if (
            attribute == "status"
            and event["value"] == "DISPATCHED"
            and event["source"] == "WMS"
        ):
            self.dispatched_orders.add(entity)
        if (
            entity in self.dispatched_orders
            and attribute == "order"
            and event["source"] == "CUSTOMER"
        ):
            self.quarantined_events.append(event.copy())
            return
        if key in self.supervisor_locked and event["source"] != "SUPERVISOR":
            return

        event_time = datetime.fromisoformat(event["event_time"])
        new_rank = self.get_source_rank(event)

        if event["source"] == "SUPERVISOR" and attribute == "safety":
            self.supervisor_locked.add(key)

        if key not in self.current_state:
            self.current_state[key] = event["value"]
            self.current_event_time[key] = event_time
            self.current_source_rank[key] = new_rank
            return True
            return True

        old_rank = self.current_source_rank[key]

        if new_rank > old_rank or (
            new_rank == old_rank
            and event_time > self.current_event_time[key]
        ):
            self.current_state[key] = event["value"]
            self.current_event_time[key] = event_time
            self.current_source_rank[key] = new_rank

    def get_current_value(self, entity, attribute):
        key = (entity, attribute)
        return self.current_state.get(key)
    def should_escalate(self, event1, event2):
        if event1["entity_id"] != event2["entity_id"]:
            return False

        if event1["attribute"] != event2["attribute"]:
            return False

        if event1["value"] == event2["value"]:
            return False

        rank1 = self.get_source_rank(event1)
        rank2 = self.get_source_rank(event2)

        if rank1 == rank2:
            self.add_escalation(event1, event2)
            return True

        return False
    def is_dispatched(self, entity):
        return entity in self.dispatched_orders
    def get_attribute_history(self, entity, attribute):

        matching_events = []

        for event in self.event_history:
            if (event["entity_id"] == entity
                    and event["attribute"] == attribute):
                matching_events.append(event.copy())

        return matching_events
    def rank_history_events(self, history):
        return sorted(
            history,
            key=lambda event: (
                self.get_source_rank(event),
                datetime.fromisoformat(event["event_time"])
            ),
            reverse=True
        )
    def get_value_at_time(self, entity, attribute, as_of_time):

        target_time = datetime.fromisoformat(as_of_time)

        eligible_events = []

        for event in self.event_history:

            if (event["entity_id"] == entity
                    and event["attribute"] == attribute):

                event_time = datetime.fromisoformat(
                    event["event_time"]
                )

                if event_time <= target_time:
                    eligible_events.append(event)

        if not eligible_events:
            return None

        selected_event = max(
            eligible_events,
            key=lambda event: (
                self.get_source_rank(event),
                datetime.fromisoformat(event["event_time"])
            )
        )

        return selected_event["value"]
    def get_history(self):
        return self.event_history.copy()
    def get_quarantined_events(self):
        return self.quarantined_events.copy()
    def add_escalation(self, event1, event2):
        escalation = {
        "entity_id": event1["entity_id"],
        "attribute": event1["attribute"],
        "event1": event1.copy(),
        "event2": event2.copy(),
        "status": "PENDING"
    }

        self.escalation_queue.append(escalation)
        return escalation
    def get_pending_escalations(self):
        return [
            item for item in self.escalation_queue
            if item["status"] == "PENDING"
        ]

    def resolve_escalation(self, index, decision):
        if index < 0 or index >= len(self.escalation_queue):
            return False

        self.escalation_queue[index]["status"] = "RESOLVED"
        self.escalation_queue[index]["decision"] = decision
        return True