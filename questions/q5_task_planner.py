"""
Q5 - Task Planning Agent
========================
A Python agent that accepts a high-level goal, breaks it into
actionable sub-tasks, and refines them based on simulated tool output.
"""

import json
from datetime import datetime


# ─────────────────────────────────────────
# SIMULATED TOOLS
# These pretend to call real external APIs
# ─────────────────────────────────────────

def tool_get_location() -> dict:
    """Simulates getting the user's current location."""
    return {
        "city": "Chennai",
        "latitude": 13.0827,
        "longitude": 80.2707
    }


def tool_search_directory(query: str, location: str) -> list:
    """Simulates searching a business directory."""
    mock_results = {
        "coffee shop": [
            {"name": "Brew & Co", "rating": 4.8, "distance": "0.3 km", "open": True},
            {"name": "The Bean Bar", "rating": 4.6, "distance": "0.7 km", "open": True},
            {"name": "Cafe Noir", "rating": 4.2, "distance": "1.1 km", "open": False},
        ],
        "hospital": [
            {"name": "Apollo Hospital", "rating": 4.9, "distance": "1.2 km", "open": True},
        ],
        "restaurant": [
            {"name": "Spice Garden", "rating": 4.5, "distance": "0.5 km", "open": True},
        ]
    }
    # Match by keyword
    for key in mock_results:
        if key in query.lower():
            return mock_results[key]
    return [{"name": "Generic Place", "rating": 4.0, "distance": "1.0 km", "open": True}]


def tool_check_menu(place_name: str) -> dict:
    """Simulates checking if a place has a specific item."""
    menus = {
        "Brew & Co": ["espresso", "doppio", "latte", "cappuccino", "cold brew"],
        "The Bean Bar": ["espresso", "latte", "matcha", "americano"],
    }
    return {
        "place": place_name,
        "menu": menus.get(place_name, ["espresso", "coffee", "tea"])
    }


# ─────────────────────────────────────────
# TASK PLANNER AGENT
# ─────────────────────────────────────────

class TaskPlannerAgent:
    """
    An agent that:
    1. Parses a high-level goal
    2. Generates an initial plan
    3. Uses tools to refine the plan
    4. Prints the final ordered sub-tasks
    """

    def __init__(self, goal: str):
        self.goal = goal
        self.plan = []
        self.context = {}  # stores tool results for refinement
        self.log = []

    def _log(self, message: str):
        """Internal logger with timestamp."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        entry = f"[{timestamp}] {message}"
        self.log.append(entry)
        print(entry)

    def generate_initial_plan(self) -> list:
        """
        Rule-based plan generator.
        Parses keywords from the goal and maps them to task templates.
        """
        goal_lower = self.goal.lower()
        tasks = []

        # Always start with location if 'near me' is mentioned
        if "near me" in goal_lower or "nearby" in goal_lower:
            tasks.append({
                "step": 1,
                "action": "Get current location",
                "tool": "tool_get_location",
                "status": "pending"
            })

        # Search for the main subject
        subjects = ["coffee shop", "restaurant", "hospital", "hotel", "pharmacy"]
        found_subject = None
        for subject in subjects:
            if subject in goal_lower:
                found_subject = subject
                tasks.append({
                    "step": len(tasks) + 1,
                    "action": f"Search for {subject} near current location",
                    "tool": "tool_search_directory",
                    "status": "pending"
                })
                break

        # Check for ordering intent
        order_keywords = ["order", "buy", "get", "purchase"]
        for kw in order_keywords:
            if kw in goal_lower:
                tasks.append({
                    "step": len(tasks) + 1,
                    "action": "Check menu / item availability at best match",
                    "tool": "tool_check_menu",
                    "status": "pending"
                })
                tasks.append({
                    "step": len(tasks) + 1,
                    "action": "Place the order",
                    "tool": None,
                    "status": "pending"
                })
                break

        # Always end with confirmation
        tasks.append({
            "step": len(tasks) + 1,
            "action": "Confirm completion and notify user",
            "tool": None,
            "status": "pending"
        })

        return tasks

    def refine_with_tools(self):
        """
        Execute tool calls and refine the plan based on results.
        Adds or modifies steps depending on what tools return.
        """
        self._log("🔧 Running tools to refine plan...")

        for task in self.plan:
            tool_name = task.get("tool")

            if tool_name == "tool_get_location":
                result = tool_get_location()
                self.context["location"] = result
                task["result"] = result
                task["status"] = "done"
                self._log(f"   📍 Location found: {result['city']}")

            elif tool_name == "tool_search_directory":
                location = self.context.get("location", {}).get("city", "unknown")
                # Extract search subject from action text
                subject = task["action"].split("for ")[-1].split(" near")[0]
                results = tool_search_directory(subject, location)
                self.context["search_results"] = results

                # Filter to only open places
                open_places = [r for r in results if r.get("open")]
                if open_places:
                    best = open_places[0]  # highest rated (already sorted)
                    self.context["best_place"] = best
                    task["result"] = best
                    task["status"] = "done"
                    self._log(f"   🏆 Best match: {best['name']} ({best['rating']}⭐, {best['distance']})")

                    # REFINEMENT: insert navigation step after search
                    nav_step = {
                        "step": task["step"] + 0.5,
                        "action": f"Navigate to {best['name']} ({best['distance']} away)",
                        "tool": None,
                        "status": "pending",
                        "refined": True
                    }
                    self.plan.append(nav_step)
                    self._log(f"   ➕ Added refinement step: Navigate to {best['name']}")
                else:
                    task["result"] = "No open places found"
                    task["status"] = "done"
                    self._log("   ⚠️  No open places found nearby")

            elif tool_name == "tool_check_menu":
                best_place = self.context.get("best_place", {})
                place_name = best_place.get("name", "Unknown")
                menu_result = tool_check_menu(place_name)
                self.context["menu"] = menu_result

                # Check if the specific item from the goal is available
                goal_lower = self.goal.lower()
                available_items = menu_result.get("menu", [])
                matched = [item for item in available_items if item in goal_lower]

                task["result"] = menu_result
                task["status"] = "done"

                if matched:
                    self._log(f"   ✅ '{matched[0]}' is available at {place_name}")
                else:
                    self._log(f"   ⚠️  Requested item not found. Available: {', '.join(available_items)}")
                    # REFINEMENT: add a fallback step
                    fallback = {
                        "step": task["step"] + 0.5,
                        "action": f"Choose alternative item from menu at {place_name}",
                        "tool": None,
                        "status": "pending",
                        "refined": True
                    }
                    self.plan.append(fallback)
                    self._log(f"   ➕ Added refinement step: Choose alternative item")

        # Re-sort and renumber steps after refinements
        self.plan.sort(key=lambda x: x["step"])
        for i, task in enumerate(self.plan):
            task["step"] = i + 1

    def print_final_plan(self):
        """Print the final ordered plan in a readable format."""
        print("\n" + "═" * 55)
        print(f"  🎯 GOAL: {self.goal}")
        print("═" * 55)
        print("  📋 FINAL ACTION PLAN:")
        print("─" * 55)
        for task in self.plan:
            refined_tag = " 🔄 [refined]" if task.get("refined") else ""
            status_icon = "✅" if task["status"] == "done" else "⏳"
            print(f"  {status_icon} Step {task['step']}: {task['action']}{refined_tag}")
        print("═" * 55 + "\n")

    def run(self):
        """Main entry point — generate, refine, and print the plan."""
        self._log(f"\n🚀 Starting Task Planner Agent")
        self._log(f"   Goal: '{self.goal}'")

        # Step 1: Generate initial plan
        self._log("\n📝 Generating initial plan...")
        self.plan = self.generate_initial_plan()
        self._log(f"   Initial plan has {len(self.plan)} steps")

        # Step 2: Refine using tools
        self.refine_with_tools()

        # Step 3: Print final plan
        self.print_final_plan()


# ─────────────────────────────────────────
# RUN EXAMPLES
# ─────────────────────────────────────────

if __name__ == "__main__":
    # Example 1: Coffee shop order
    agent1 = TaskPlannerAgent(
        goal="Find the best coffee shop near me and order a doppio"
    )
    agent1.run()

    # Example 2: Restaurant
    agent2 = TaskPlannerAgent(
        goal="Find a good restaurant nearby and order food"
    )
    agent2.run()