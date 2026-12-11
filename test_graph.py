
from backend.graph import app

print("LangGraph workflow compiled successfully.")

print("\n========== GRAPH STRUCTURE ==========\n")

print(app.get_graph().draw_ascii())

print("\nGraph test passed.")
