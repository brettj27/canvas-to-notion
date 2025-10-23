from utilities import log
from canvas import get_canvas_assignments
from notion import add_assignment_to_notion

log("Fetching assignments from Canvas...")
assignments = get_canvas_assignments()
log(f"Found {len(assignments)} assignments", "SUCCESS")

for a in assignments:
    add_assignment_to_notion(a["title"], a["due"], a["course"])
log(f"Added {len(assignments)} assignments", "SUCCESS")
