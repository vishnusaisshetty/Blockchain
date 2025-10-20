import tkinter as tk

# --- Data and Helper Functions from the original solution ---
def time_to_minutes(time_str):
    hours, minutes = map(int, time_str.split(':'))
    return hours * 60 + minutes

def minutes_to_time(minutes):
    hours = minutes // 60
    mins = minutes % 60
    return f"{hours:02d}:{mins:02d}"

# --- GUI Application Class ---
class SchedulerApp:
    def __init__(self, root, events):
        self.root = root
        self.root.title("Event Scheduler")
        self.events = events
        self.item_to_event = {} # Maps canvas item ID to event dictionary
        
        # --- Constants for drawing the timeline ---
        self.CANVAS_WIDTH = 800
        self.CANVAS_HEIGHT = 400
        self.TIME_START_HOUR = 8  # Start timeline at 8 AM
        self.TIME_END_HOUR = 18   # End timeline at 6 PM
        self.HOURS_IN_DAY = self.TIME_END_HOUR - self.TIME_START_HOUR
        self.PIXELS_PER_MINUTE = self.CANVAS_WIDTH / (self.HOURS_IN_DAY * 60)

        # Create the canvas
        self.canvas = tk.Canvas(root, width=self.CANVAS_WIDTH, height=self.CANVAS_HEIGHT, bg="white")
        self.canvas.pack(pady=20, padx=20)
        
        self.draw_timeline()
        self.draw_events()
        self.check_all_conflicts()

    def time_to_x(self, minutes):
        """Converts time in minutes to a canvas x-coordinate."""
        return (minutes - self.TIME_START_HOUR * 60) * self.PIXELS_PER_MINUTE

    def x_to_time(self, x_coord):
        """Converts a canvas x-coordinate back to time in minutes."""
        return int(x_coord / self.PIXELS_PER_MINUTE) + self.TIME_START_HOUR * 60

    def draw_timeline(self):
        """Draws the hour markers and lines on the canvas."""
        for hour in range(self.TIME_START_HOUR, self.TIME_END_HOUR + 1):
            minutes = hour * 60
            x = self.time_to_x(minutes)
            self.canvas.create_line(x, 0, x, self.CANVAS_HEIGHT, fill="#cccccc")
            self.canvas.create_text(x, 15, text=f"{hour:02d}:00", anchor=tk.N)

    def draw_events(self):
        """Draws the event rectangles on the canvas."""
        event_y_pos = 60
        for event in self.events:
            event['start_min'] = time_to_minutes(event['start'])
            event['end_min'] = time_to_minutes(event['end'])
            
            x1 = self.time_to_x(event['start_min'])
            x2 = self.time_to_x(event['end_min'])
            
            # Create the rectangle and text for the event
            rect = self.canvas.create_rectangle(x1, event_y_pos, x2, event_y_pos + 40, fill="lightblue", outline="blue")
            text = self.canvas.create_text((x1 + x2) / 2, event_y_pos + 20, text=event['name'])
            
            # Use tags to group the rectangle and text
            tag = f"event_{id(event)}"
            self.canvas.addtag_withtag(tag, rect)
            self.canvas.addtag_withtag(tag, text)
            
            # Map the tag to the event data
            self.item_to_event[tag] = event
            
            # Bind mouse events to the tag
            self.canvas.tag_bind(tag, "<ButtonPress-1>", self.on_drag_start)
            self.canvas.tag_bind(tag, "<B1-Motion>", self.on_drag_motion)
            self.canvas.tag_bind(tag, "<ButtonRelease-1>", self.on_drag_end)
            
            event_y_pos += 50 # Move down for the next event

    def check_all_conflicts(self):
        """Checks for conflicts and updates event colors."""
        # Reset all colors to default
        for tag, event in self.item_to_event.items():
            self.canvas.itemconfig(tag, fill="lightblue")

        conflicting_tags = set()
        event_list = list(self.item_to_event.values())

        for i in range(len(event_list)):
            for j in range(i + 1, len(event_list)):
                e1 = event_list[i]
                e2 = event_list[j]
                if e1['start_min'] < e2['end_min'] and e2['start_min'] < e1['end_min']:
                    # Find tags corresponding to the conflicting events
                    tag1 = next(t for t, ev in self.item_to_event.items() if ev is e1)
                    tag2 = next(t for t, ev in self.item_to_event.items() if ev is e2)
                    conflicting_tags.add(tag1)
                    conflicting_tags.add(tag2)

        # Update color for conflicting events
        for tag in conflicting_tags:
            self.canvas.itemconfig(tag, fill="salmon")
    
    # --- Drag and Drop Event Handlers ---
    def on_drag_start(self, event):
        self._drag_data = {"x": event.x, "item": self.canvas.find_closest(event.x, event.y)[0]}

    def on_drag_motion(self, event):
        delta_x = event.x - self._drag_data["x"]
        tag = self.canvas.gettags(self._drag_data["item"])[0]
        self.canvas.move(tag, delta_x, 0)
        self._drag_data["x"] = event.x

    def on_drag_end(self, event):
        tag = self.canvas.gettags(self._drag_data["item"])[0]
        event_data = self.item_to_event[tag]
        
        # Get the new position of the rectangle
        new_x1, _, _, _ = self.canvas.coords(tag)
        
        # Update the event's internal time data
        duration = event_data['end_min'] - event_data['start_min']
        event_data['start_min'] = self.x_to_time(new_x1)
        event_data['end_min'] = event_data['start_min'] + duration
        
        # Update the string representation for display (optional)
        event_data['start'] = minutes_to_time(event_data['start_min'])
        event_data['end'] = minutes_to_time(event_data['end_min'])

        # Re-check all conflicts after dropping the event
        self.check_all_conflicts()
        self._drag_data = {}


# --- Main execution ---
if __name__ == "__main__":
    events_data = [
        {"name": "Meeting A", "start": "09:00", "end": "10:30"},
        {"name": "Workshop B", "start": "10:00", "end": "11:30"},
        {"name": "Lunch Break", "start": "12:00", "end": "13:00"},
        {"name": "Presentation C", "start": "10:30", "end": "12:00"}
    ]
    
    root = tk.Tk()
    app = SchedulerApp(root, events_data)
    root.mainloop()

    