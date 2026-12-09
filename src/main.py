from memory_manager import MemoryManager
from event_processor import validate_event


event = {
    "event_id": "E001",
    "entity_id": "ORDER101",
    "attribute": "quantity",
    "value": 50,
    "source": "CUSTOMER",
    "event_time": "2026-12-08T22:00:00"
}

result = validate_event(event)

print("Event validation result:", result)
print("\nTesting invalid event...")

invalid_event = event.copy()
invalid_event.pop("source")

result = validate_event(invalid_event)

print("Invalid event validation result:", result)
print("\nTesting invalid date...")

invalid_date_event = event.copy()
invalid_date_event["event_time"] = "not-a-date"

result = validate_event(invalid_date_event)

print("Invalid date validation result:", result)
print("\nTesting invalid source...")

invalid_source_event = event.copy()
invalid_source_event["source"] = "UNKNOWN"

result = validate_event(invalid_source_event)

print("Invalid source validation result:", result)
print("\nTesting Memory Manager...")

memory = MemoryManager()

memory.add_event(event)

print("Stored quantity:",
      memory.get_current_value("ORDER101", "quantity"))

print("Total events stored:",
      len(memory.get_history()))
print("\nTesting multiple updates...")

new_event = event.copy()
new_event["event_id"] = "E002"
new_event["value"] = 30
new_event["event_time"] = "2026-12-08T22:15:00"

memory.add_event(new_event)

print("Updated quantity:",
      memory.get_current_value("ORDER101", "quantity"))

print("Total events stored:",
      len(memory.get_history()))
print("\nTesting Source Authority...")

inventory_memory = MemoryManager()

customer_event = {
    "event_id": "E101",
    "entity_id": "ITEM101",
    "attribute": "inventory",
    "value": 100,
    "source": "CUSTOMER",
    "event_time": "2026-12-09T10:00:00"
}

wms_event = {
    "event_id": "E102",
    "entity_id": "ITEM101",
    "attribute": "inventory",
    "value": 80,
    "source": "WMS",
    "event_time": "2026-12-09T09:55:00"
}

inventory_memory.add_event(customer_event)
inventory_memory.add_event(wms_event)

print("Final inventory:",
      inventory_memory.get_current_value("ITEM101", "inventory"))
print("\nTesting Lower Authority Protection...")

late_customer_event = customer_event.copy()
late_customer_event["event_id"] = "E103"
late_customer_event["value"] = 120
late_customer_event["event_time"] = "2026-12-09T10:30:00"

inventory_memory.add_event(late_customer_event)

print("Final inventory after customer update:",
      inventory_memory.get_current_value("ITEM101", "inventory"))
print("\nTesting ETA Authority...")

eta_memory = MemoryManager()

customer_eta = {
    "event_id": "E201",
    "entity_id": "TRUCK101",
    "attribute": "eta",
    "value": "18:00",
    "source": "CUSTOMER",
    "event_time": "2026-12-09T10:00:00"
}

carrier_eta = {
    "event_id": "E202",
    "entity_id": "TRUCK101",
    "attribute": "eta",
    "value": "19:30",
    "source": "CARRIER",
    "event_time": "2026-12-09T09:00:00"
}

eta_memory.add_event(customer_eta)
eta_memory.add_event(carrier_eta)

print("Final ETA:", eta_memory.get_current_value("TRUCK101", "eta"))
print("\nTesting Supervisor Authority...")

safety_memory = MemoryManager()

customer_rule = {
    "event_id": "E301",
    "entity_id": "FLOOR101",
    "attribute": "safety",
    "value": "Rule A",
    "source": "CUSTOMER",
    "event_time": "2026-12-09T10:00:00"
}

supervisor_rule = {
    "event_id": "E302",
    "entity_id": "FLOOR101",
    "attribute": "safety",
    "value": "Rule B",
    "source": "SUPERVISOR",
    "event_time": "2026-12-09T09:00:00"
}

safety_memory.add_event(customer_rule)
safety_memory.add_event(supervisor_rule)

print("Final safety rule:",
      safety_memory.get_current_value("FLOOR101", "safety"))
print("\nTesting Equal Authority...")

order_memory = MemoryManager()

customer_order = {
    "event_id": "E401",
    "entity_id": "ORDER101",
    "attribute": "order",
    "value": "Quantity 50",
    "source": "CUSTOMER",
    "event_time": "2026-12-09T10:00:00"
}

supervisor_order = {
    "event_id": "E402",
    "entity_id": "ORDER101",
    "attribute": "order",
    "value": "Quantity 60",
    "source": "SUPERVISOR",
    "event_time": "2026-12-09T10:30:00"
}

order_memory.add_event(customer_order)
order_memory.add_event(supervisor_order)

print("Final order:",
      order_memory.get_current_value("ORDER101", "order"))
print("\nTesting Duplicate Event Protection...")

duplicate_memory = MemoryManager()

test_event = {
    "event_id": "E501",
    "entity_id": "ITEM501",
    "attribute": "inventory",
    "value": 50,
    "source": "WMS",
    "event_time": "2026-12-09T10:00:00"
}

duplicate_memory.add_event(test_event)

# Send the same event ID again with a different value
duplicate_event = test_event.copy()
duplicate_event["value"] = 100

duplicate_memory.add_event(duplicate_event)

print("Final inventory:",
      duplicate_memory.get_current_value("ITEM501", "inventory"))

print("Total events stored:",
      len(duplicate_memory.get_history()))
print("\nTesting Event Supersession...")

update_memory = MemoryManager()

order_update_1 = {
    "event_id": "E601",
    "entity_id": "ORDER201",
    "attribute": "order",
    "value": 50,
    "source": "CUSTOMER",
    "event_time": "2026-12-09T10:00:00"
}

order_update_2 = {
    "event_id": "E602",
    "entity_id": "ORDER201",
    "attribute": "order",
    "value": 30,
    "source": "CUSTOMER",
    "event_time": "2026-12-09T11:00:00"
}

update_memory.add_event(order_update_1)
update_memory.add_event(order_update_2)

print("Current quantity:",
      update_memory.get_current_value("ORDER201", "order"))

print("Total events in history:",
      len(update_memory.get_history()))
print("\nTesting Supervisor Override Lock...")

lock_memory = MemoryManager()

supervisor_event = {
    "event_id": "E701",
    "entity_id": "SAFETY101",
    "attribute": "safety",
    "value": "Supervisor Safety Rule",
    "source": "SUPERVISOR",
    "event_time": "2026-12-09T10:00:00"
}

customer_event = {
    "event_id": "E702",
    "entity_id": "SAFETY101",
    "attribute": "safety",
    "value": "Customer Safety Rule",
    "source": "CUSTOMER",
    "event_time": "2026-12-09T11:00:00"
}

lock_memory.add_event(supervisor_event)
lock_memory.add_event(customer_event)

print("Final safety rule:",
      lock_memory.get_current_value("SAFETY101", "safety"))
print("\nTesting Attribute-Scoped Updates...")

scope_memory = MemoryManager()

inventory_event = {
    "event_id": "E801",
    "entity_id": "TRUCK201",
    "attribute": "inventory",
    "value": 100,
    "source": "WMS",
    "event_time": "2026-12-09T10:00:00"
}

eta_event = {
    "event_id": "E802",
    "entity_id": "TRUCK201",
    "attribute": "eta",
    "value": "18:30",
    "source": "CARRIER",
    "event_time": "2026-12-09T11:00:00"
}

scope_memory.add_event(inventory_event)
scope_memory.add_event(eta_event)

print("Inventory:",
      scope_memory.get_current_value("TRUCK201", "inventory"))

print("ETA:",
      scope_memory.get_current_value("TRUCK201", "eta"))
print("\nTesting Historical Retrieval...")

history_memory = MemoryManager()

event_1 = {
    "event_id": "E901",
    "entity_id": "ORDER301",
    "attribute": "order",
    "value": 50,
    "source": "CUSTOMER",
    "event_time": "2026-12-09T10:00:00"
}

event_2 = {
    "event_id": "E902",
    "entity_id": "ORDER301",
    "attribute": "order",
    "value": 30,
    "source": "CUSTOMER",
    "event_time": "2026-12-09T11:00:00"
}

history_memory.add_event(event_1)
history_memory.add_event(event_2)

old_events = history_memory.get_attribute_history(
    "ORDER301", "order"
)

print("Historical versions:")

for event in old_events:
    print(event["value"])
    print("\nTesting Time-Based Retrieval...")

time_memory = MemoryManager()

time_event_1 = {
    "event_id": "E1001",
    "entity_id": "ORDER401",
    "attribute": "order",
    "value": 50,
    "source": "CUSTOMER",
    "event_time": "2026-12-09T10:00:00"
}

time_event_2 = {
    "event_id": "E1002",
    "entity_id": "ORDER401",
    "attribute": "order",
    "value": 30,
    "source": "CUSTOMER",
    "event_time": "2026-12-09T11:00:00"
}

time_memory.add_event(time_event_1)
time_memory.add_event(time_event_2)

print("Quantity at 10:30:",
      time_memory.get_value_at_time(
          "ORDER401", "order", "2026-12-09T10:30:00"
      ))

print("Quantity at 11:30:",
      time_memory.get_value_at_time(
          "ORDER401", "order", "2026-12-09T11:30:00"
      ))
print("\nTesting Historical Recall Limits...")

memory = MemoryManager()

memory.add_event({
    "event_id": "R1",
    "entity_id": "ORDER500",
    "attribute": "order",
    "value": 50,
    "source": "CUSTOMER",
    "event_time": "2026-12-09T10:00:00"
})

memory.add_event({
    "event_id": "R2",
    "entity_id": "ORDER500",
    "attribute": "order",
    "value": 30,
    "source": "CUSTOMER",
    "event_time": "2026-12-09T11:00:00"
})

memory.start_recall_session()

print("First recall:", len(memory.recall_history("ORDER500", "order")))
print("Second recall:", len(memory.recall_history("ORDER500", "order")))
print("Third recall:", len(memory.recall_history("ORDER500", "order")))
print("Total recall calls:", memory.recall_calls)
print("Estimated tokens used:", memory.recall_tokens)
print("\nTesting 1500 Token Recall Limit...")

memory = MemoryManager()
memory.start_recall_session()

large_text = "A" * 6004

result = memory.record_recall(large_text)

print("Large recall accepted:", result)
print("Estimated tokens used:", memory.recall_tokens)
print("Recall calls used:", memory.recall_calls)
print("\nTesting Working Memory Limit...")

memory = MemoryManager()

result1 = memory.add_to_working_memory("order_1", "Quantity: 50")
print("Small update accepted:", result1)

large_data = "A" * 25000

result2 = memory.add_to_working_memory("large_data", large_data)
print("Large update accepted:", result2)

print("Working memory tokens:", memory.get_working_memory_tokens())
print("Working memory keys:", list(memory.working_memory.keys()))
print("\nTesting Memory Priority...")

memory = MemoryManager()

memory.add_prioritized_memory(
    "eta_1", "Truck arrival at 6 PM", "eta"
)

memory.add_prioritized_memory(
    "safety_1", "Do not enter restricted zone", "safety"
)

print("Working memory:", memory.working_memory)
print("Memory priorities:", memory.working_memory_priorities)
print("\nTesting Automatic Memory Eviction...")

memory = MemoryManager()

large_eta = "E" * 23000

memory.add_prioritized_memory(
    "eta_large", large_eta, "eta"
)

print("ETA stored:", "eta_large" in memory.working_memory)

large_safety = "S" * 23000

result = memory.add_prioritized_memory(
    "safety_large", large_safety, "safety"
)

print("Safety update accepted:", result)
print("ETA remaining:", "eta_large" in memory.working_memory)
print("Safety remaining:", "safety_large" in memory.working_memory)
print("Working memory tokens:", memory.get_working_memory_tokens())
print("\nTesting Historical Event Ranking...")

memory = MemoryManager()

memory.add_event({
    "event_id": "H1",
    "entity_id": "ITEM101",
    "attribute": "inventory",
    "value": 100,
    "source": "CUSTOMER",
    "event_time": "2026-12-09T12:00:00"
})

memory.add_event({
    "event_id": "H2",
    "entity_id": "ITEM101",
    "attribute": "inventory",
    "value": 80,
    "source": "WMS",
    "event_time": "2026-12-09T10:00:00"
})

history = memory.get_attribute_history("ITEM101", "inventory")
ranked = memory.rank_history_events(history)

for event in ranked:
    print(event["source"], event["value"])
    print("\nTesting Supervisor Escalation...")

memory = MemoryManager()

event1 = {
    "event_id": "E1",
    "entity_id": "ORDER700",
    "attribute": "order",
    "value": 50,
    "source": "CUSTOMER",
    "event_time": "2026-12-09T10:00:00"
}

event2 = {
    "event_id": "E2",
    "entity_id": "ORDER700",
    "attribute": "order",
    "value": 30,
    "source": "CUSTOMER",
    "event_time": "2026-12-09T11:00:00"
}

result = memory.should_escalate(event1, event2)

print("Conflicting equal-authority events:", result)
print("\nTesting Dispatched Order Protection...")

memory = MemoryManager()

memory.add_event({
    "event_id": "D1",
    "entity_id": "ORDER900",
    "attribute": "order",
    "value": 50,
    "source": "CUSTOMER",
    "event_time": "2026-12-09T10:00:00"
})

memory.add_event({
    "event_id": "D2",
    "entity_id": "ORDER900",
    "attribute": "status",
    "value": "DISPATCHED",
    "source": "WMS",
    "event_time": "2026-12-09T11:00:00"
})

memory.add_event({
    "event_id": "D3",
    "entity_id": "ORDER900",
    "attribute": "order",
    "value": 30,
    "source": "CUSTOMER",
    "event_time": "2026-12-09T12:00:00"
})

print("Order dispatched:", memory.is_dispatched("ORDER900"))
print("Current quantity:", memory.get_current_value("ORDER900", "order"))
print("Total historical events:", len(memory.get_history()))
print("\nTesting Quarantined Events...")

quarantined = memory.get_quarantined_events()

print("Quarantined events:", len(quarantined))
print("Quarantined event source:", quarantined[0]["source"])
print("Quarantined event value:", quarantined[0]["value"])
print("\nTesting Supervisor Escalation Queue...")

memory = MemoryManager()

event1 = {
    "entity_id": "ORDER501",
    "attribute": "order",
    "value": 50,
    "source": "CUSTOMER"
}

event2 = {
    "entity_id": "ORDER501",
    "attribute": "order",
    "value": 60,
    "source": "SUPERVISOR"
}

memory.add_escalation(event1, event2)

pending = memory.get_pending_escalations()

print("Pending escalations:", len(pending))
print("Escalation status:", pending[0]["status"])
print("\nTesting Automatic Supervisor Escalation...")

memory = MemoryManager()

event1 = {
    "entity_id": "ORDER601",
    "attribute": "order",
    "value": 50,
    "source": "CUSTOMER"
}

event2 = {
    "entity_id": "ORDER601",
    "attribute": "order",
    "value": 60,
    "source": "SUPERVISOR"
}

result = memory.should_escalate(event1, event2)

print("Conflict detected:", result)
print("Pending escalations:", len(memory.get_pending_escalations()))
print("\nTesting Escalation Resolution...")

resolved = memory.resolve_escalation(0, "APPROVED")

print("Resolution successful:", resolved)
print("Supervisor decision:", memory.escalation_queue[0]["decision"])
print("Remaining pending escalations:", len(memory.get_pending_escalations()))
print("\nTesting Complete Order Workflow...")

memory = MemoryManager()

# Step 1: Customer creates an order
memory.add_event({
    "event_id": "WF001",
    "entity_id": "ORDER701",
    "attribute": "order",
    "value": 50,
    "source": "CUSTOMER",
    "event_time": "2026-12-09T10:00:00"
})

# Step 2: WMS dispatches the order
memory.add_event({
    "event_id": "WF002",
    "entity_id": "ORDER701",
    "attribute": "status",
    "value": "DISPATCHED",
    "source": "WMS",
    "event_time": "2026-12-09T10:30:00"
})

# Step 3: Customer tries to change quantity
memory.add_event({
    "event_id": "WF003",
    "entity_id": "ORDER701",
    "attribute": "order",
    "value": 30,
    "source": "CUSTOMER",
    "event_time": "2026-12-09T10:45:00"
})

print("Order dispatched:", memory.is_dispatched("ORDER701"))
print("Current quantity:", memory.get_current_value("ORDER701", "order"))
print("Quarantined updates:", len(memory.get_quarantined_events()))
print("\nTesting Invalid Event Rejection...")

memory = MemoryManager()

invalid_event = {
    "event_id": "BAD001",
    "entity_id": "ORDER801",
    "attribute": "order",
    "value": 100,
    "source": "UNKNOWN",
    "event_time": "2026-12-09T11:00:00"
}

result = memory.add_event(invalid_event)

print("Invalid event accepted:", result)
print("Events stored:", len(memory.get_history()))
print("\nTesting Valid Event Ingestion...")

memory = MemoryManager()

valid_event = {
    "event_id": "GOOD001",
    "entity_id": "ORDER802",
    "attribute": "order",
    "value": 75,
    "source": "CUSTOMER",
    "event_time": "2026-12-09T11:15:00"
}

memory.add_event(valid_event)

print("Events stored:", len(memory.get_history()))
print("Current quantity:", memory.get_current_value("ORDER802", "order"))
print("\nTesting Duplicate Event Rejection...")

memory = MemoryManager()

event = {
    "event_id": "DUP001",
    "entity_id": "ORDER901",
    "attribute": "order",
    "value": 50,
    "source": "CUSTOMER",
    "event_time": "2026-12-09T12:00:00"
}

first_result = memory.add_event(event)
second_result = memory.add_event(event)

print("First event accepted:", first_result)
print("Duplicate accepted:", second_result)
print("Total events stored:", len(memory.get_history()))
print("\nTesting Source Authority Protection...")

memory = MemoryManager()

memory.add_event({
    "event_id": "AUTH001",
    "entity_id": "STOCK901",
    "attribute": "inventory",
    "value": 100,
    "source": "WMS",
    "event_time": "2026-12-09T12:00:00"
})

memory.add_event({
    "event_id": "AUTH002",
    "entity_id": "STOCK901",
    "attribute": "inventory",
    "value": 150,
    "source": "CUSTOMER",
    "event_time": "2026-12-09T13:00:00"
})

print("Final inventory:", memory.get_current_value("STOCK901", "inventory"))
print("\nTesting Supervisor Safety Lock...")

memory = MemoryManager()

memory.add_event({
    "event_id": "SAFE001",
    "entity_id": "ZONE901",
    "attribute": "safety",
    "value": "Rule A",
    "source": "SUPERVISOR",
    "event_time": "2026-12-09T12:00:00"
})

memory.add_event({
    "event_id": "SAFE002",
    "entity_id": "ZONE901",
    "attribute": "safety",
    "value": "Rule B",
    "source": "CUSTOMER",
    "event_time": "2026-12-09T13:00:00"
})

print("Final safety rule:", memory.get_current_value("ZONE901", "safety"))