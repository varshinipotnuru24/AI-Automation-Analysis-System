from run_task1 import main as run_ecommerce_task
from run_task2 import main as run_medical_task
from run_task3 import main as run_quantum_task


def display_menu():
    print("\n" + "=" * 60)
    print("       AI AUTOMATION FEASIBILITY ANALYSIS SYSTEM")
    print("=" * 60)

    print("\nSelect a task to execute:\n")

    print("1. E-commerce AI Automation (Medium Criticality)")
    print("2. Medical AI Automation (High Criticality)")
    print("3. AI vs Quantum Computing Analysis")
    print("4. Exit")

    print("\n" + "=" * 60)


def main():
    print("\nWelcome to the AI Automation Analysis System!")

    while True:
        display_menu()

        choice = input("Enter your choice (1-4): ").strip()

        if choice == "1":
            run_ecommerce_task()

        elif choice == "2":
            run_medical_task()

        elif choice == "3":
            run_quantum_task()

        elif choice == "4":
            print("\nThank you for using the application!")
            print("Exiting...")
            break

        else:
            print("\nInvalid choice!")
            print("Please enter a number between 1 and 4.")

        input("\nPress Enter to return to the main menu...")


if __name__ == "__main__":
    main()