
# ==========================================================
# FILE: scripts/run_pipeline.py
# PURPOSE: Central CLI launcher for Ansys_Pipeline Build
# AUTHOR: AxSK & Dr. Sunday
# ==========================================================

import subprocess
import sys
import os

# Helper: Clear terminal screen
def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

# Menu options
def print_menu():
    print("\n🎛️  Ansys_Pipeline Control Panel")
    print("-" * 50)
    print("1. 🧹 Clean MAPDL Lock Files")
    print("2. 🏗️  Generate I-Beam Geometry (w/ stiffeners)")
    print("3. 🔧 Apply Contact & Pilot Node [Upcoming]")
    print("4. 🪓 Apply Boundary Conditions [Upcoming]")
    print("5. 🧮 Solve Simulation [Upcoming]")
    print("6. 📊 Postprocess Results [Upcoming]")
    print("7. 🧱 Legacy: Generate C-section Geometry")
    print("8. 🧩 Legacy: Apply Volume Meshing")
    print("0. ❌ Exit")
    print("-" * 50)

# Script dispatcher
def run_script(choice):
    script_map = {
        "1": "scripts/cleanup_lock.py",
        "2": "scripts/generate_ibeam_model.py",
        "3": "scripts/apply_contacts_and_pilot.py",        # Placeholder
        "4": "scripts/apply_boundary_conditions.py",       # Placeholder
        "5": "scripts/solve_model.py",                     # Placeholder
        "6": "scripts/postprocess_results.py",             # Placeholder
        "7": "scripts/archive/generate_model.py",          # Legacy C-section
        "8": "scripts/archive/apply_meshing.py"            # Legacy vmesh
    }

    reserved = {"3", "4", "5", "6"}
    archived = {"7", "8"}

    if choice in script_map:
        script = script_map[choice]

        if choice in reserved:
            print(f"🛠️  Option {choice} is currently under development.")
            return

        if not os.path.exists(script):
            print(f"❌ Script not found: {script}")
        else:
            clear()
            print(f"\n🚀 Running {os.path.basename(script)}...\n")
            subprocess.run([sys.executable, script])
    else:
        print("❌ Invalid selection. Please enter a valid option number.")

# Main loop
def main():
    clear()
    while True:
        print_menu()
        choice = input("Enter option number: ").strip()

        if choice == "0":
            print("\n👋 Exiting pipeline. Goodbye!\n")
            break
        run_script(choice)
        input("\n🔸 Press Enter to return to the main menu...")
        clear()

# Entrypoint
if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Pipeline interrupted by user. Exiting gracefully.")
