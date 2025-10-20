def time_to_minutes(time_str):
    """Converts a 'HH:MM' time string to minutes from midnight."""
    hours, minutes = map(int, time_str.split(':'))
    return hours * 60 + minutes

def minutes_to_time(minutes):
    """Converts minutes from midnight back to a 'HH:MM' time string."""
    if minutes is None:
        return ""
    hours = minutes // 60
    mins = minutes % 60
    return f"{hours:02d}:{mins:02d}"

# 2. THE MAIN FUNCTION
def schedule_manager_with_working_hours(events_list, working_start_str="08:00", working_end_str="18:00"):
    """
    Manages scheduling, conflict detection, and resolution for a list of events,
    respecting working hours.
    """
    for event in events_list:
        event['start_min'] = time_to_minutes(event['start'])
        event['end_min'] = time_to_minutes(event['end'])
        event['duration'] = event['end_min'] - event['start_min']

    sorted_events = sorted(events_list, key=lambda x: x['start_min'])

    print("Sorted Schedule:")
    for i, event in enumerate(sorted_events):
        print(f"{i+1}. \"{event['name']}\", Start: \"{event['start']}\", End: \"{event['end']}\"")
    print("-" * 30)

    conflicts = []
    conflicting_event_names = set()
    for i in range(len(sorted_events)):
        for j in range(i + 1, len(sorted_events)):
            event1 = sorted_events[i]
            event2 = sorted_events[j]
            if event1['start_min'] < event2['end_min'] and event2['start_min'] < event1['end_min']:
                conflicts.append((event1['name'], event2['name']))
                conflicting_event_names.add(event1['name'])
                conflicting_event_names.add(event2['name'])

    if not conflicts:
        print("No conflicting events found.")
        return

    print("Conflicting Events:")
    for i, (name1, name2) in enumerate(conflicts):
        print(f"{i+1}. \"{name1}\" and \"{name2}\"")
    print("-" * 30)

    print("Suggested Resolutions:")
    event_to_reschedule_name = sorted(list(conflicting_event_names))[0]
    event_to_reschedule = next((e for e in sorted_events if e['name'] == event_to_reschedule_name), None)
    if not event_to_reschedule: return

    other_events = [e for e in sorted_events if e['name'] != event_to_reschedule_name]
    working_start_min = time_to_minutes(working_start_str)
    working_end_min = time_to_minutes(working_end_str)
    potential_start_min = working_start_min
    slot_found = False

    while not slot_found:
        potential_end_min = potential_start_min + event_to_reschedule['duration']
        if potential_end_min > working_end_min:
            print(f"1. Could not find a free slot for \"{event_to_reschedule['name']}\" within working hours ({working_start_str}-{working_end_str}).")
            return

        is_valid_slot = True
        for other_event in other_events:
            if potential_start_min < other_event['end_min'] and other_event['start_min'] < potential_end_min:
                potential_start_min = other_event['end_min']
                is_valid_slot = False
                break
        
        if is_valid_slot:
            slot_found = True
    
    new_start_time = minutes_to_time(potential_start_min)
    new_end_time = minutes_to_time(potential_start_min + event_to_reschedule['duration'])
    print(f"1. Reschedule \"{event_to_reschedule['name']}\" to Start: \"{new_start_time}\", End: \"{new_end_time}\"")

# 3. DATA AND FUNCTION CALL
events_data = [
    {"name": "Meeting A", "start": "09:00", "end": "10:30"},
    {"name": "Workshop B", "start": "10:00", "end": "11:30"},
    {"name": "Lunch Break", "start": "12:00", "end": "13:00"},
    {"name": "Presentation C", "start": "10:30", "end": "12:00"}
]

# Run the manager with the example data
schedule_manager_with_working_hours(events_data)