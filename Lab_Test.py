import sys


class Node:
	def __init__(self, name: str):
		self.name = name
		self.next = None


class LinkedList:
	"""Alphabetized singly linked list of passenger names (case-insensitive)."""
	def __init__(self):
		self.head = None

	def insert(self, name: str) -> bool:
		"""Insert `name` in alphabetical order. Return True if inserted, False if already present."""
		name = name.strip()
		if not name:
			return False

		new_node = Node(name)
		# empty list
		if self.head is None:
			self.head = new_node
			return True

		# already exists? (case-insensitive)
		if self.contains(name):
			return False

		# insert before head
		if name.lower() < self.head.name.lower():
			new_node.next = self.head
			self.head = new_node
			return True

		# walk and insert
		prev = None
		curr = self.head
		while curr and curr.name.lower() <= name.lower():
			prev = curr
			curr = curr.next

		prev.next = new_node
		new_node.next = curr
		return True

	def remove(self, name: str) -> bool:
		"""Remove name (case-insensitive). Return True if removed, False if not found."""
		name = name.strip()
		if self.head is None or not name:
			return False

		curr = self.head
		prev = None
		while curr:
			if curr.name.lower() == name.lower():
				if prev is None:
					self.head = curr.next
				else:
					prev.next = curr.next
				return True
			prev = curr
			curr = curr.next
		return False

	def contains(self, name: str) -> bool:
		name = name.strip()
		curr = self.head
		while curr:
			if curr.name.lower() == name.lower():
				return True
			curr = curr.next
		return False

	def to_list(self) -> list:
		res = []
		curr = self.head
		while curr:
			res.append(curr.name)
			curr = curr.next
		return res

	def __len__(self):
		n = 0
		curr = self.head
		while curr:
			n += 1
			curr = curr.next
		return n


class FlightNode:
	def __init__(self, flight_number: str):
		self.flight_number = flight_number
		self.passengers = LinkedList()
		self.next = None


class FlightList:
	"""Singly linked list of flights. Each flight has a LinkedList of passengers."""
	def __init__(self):
		self.head = None

	def add_flight(self, flight_number: str) -> FlightNode:
		flight_number = flight_number.strip()
		if not flight_number:
			raise ValueError("Invalid flight number")

		existing = self.get_flight(flight_number)
		if existing:
			return existing

		node = FlightNode(flight_number)
		if self.head is None:
			self.head = node
			return node

		# append to end
		curr = self.head
		while curr.next:
			curr = curr.next
		curr.next = node
		return node

	def get_flight(self, flight_number: str) -> FlightNode:
		curr = self.head
		while curr:
			if curr.flight_number == flight_number:
				return curr
			curr = curr.next
		return None

	def remove_flight(self, flight_number: str) -> bool:
		curr = self.head
		prev = None
		while curr:
			if curr.flight_number == flight_number:
				if prev is None:
					self.head = curr.next
				else:
					prev.next = curr.next
				return True
			prev = curr
			curr = curr.next
		return False

	def list_flights(self) -> list:
		res = []
		curr = self.head
		while curr:
			res.append((curr.flight_number, len(curr.passengers)))
			curr = curr.next
		return res

	def search_passenger_across(self, name: str) -> list:
		"""Return list of flight numbers where `name` is reserved."""
		found = []
		curr = self.head
		while curr:
			if curr.passengers.contains(name):
				found.append(curr.flight_number)
			curr = curr.next
		return found


def prompt(prompt_text: str) -> str:
	try:
		return input(prompt_text)
	except EOFError:
		return ""


def main():
	flights = FlightList()

	# seed with a default flight
	flights.add_flight("FL100")

	menu = (
		"\nAirline Reservation System\n"
		"1. Reserve a ticket\n"
		"2. Cancel a reservation\n"
		"3. Check whether a ticket is reserved for a person\n"
		"4. Display passengers for a flight\n"
		"5. Display all flights\n"
		"6. Add a flight\n"
		"7. Remove a flight\n"
		"8. Exit\n"
	)

	while True:
		print(menu)
		choice = prompt("Choose an option (1-8): ").strip()
		if choice == "1":
			fn = prompt("Enter flight number to reserve on (or press Enter for FL100): ").strip()
			if not fn:
				fn = "FL100"
			flight = flights.get_flight(fn)
			if not flight:
				create = prompt(f"Flight {fn} not found. Create it? (y/n): ").strip().lower()
				if create == "y":
					flight = flights.add_flight(fn)
					print(f"Flight {fn} created.")
				else:
					print("Reservation cancelled.")
					continue

			name = prompt("Enter passenger name: ").strip()
			if not name:
				print("No name entered.")
				continue
			ok = flight.passengers.insert(name)
			if ok:
				print(f"Reserved {name} on flight {fn}.")
			else:
				print(f"{name} already has a reservation on flight {fn}.")

		elif choice == "2":
			fn = prompt("Enter flight number to cancel from (or press Enter to search across flights): ").strip()
			name = prompt("Enter passenger name to cancel: ").strip()
			if not name:
				print("No name entered.")
				continue
			if fn:
				flight = flights.get_flight(fn)
				if not flight:
					print(f"Flight {fn} not found.")
					continue
				removed = flight.passengers.remove(name)
				if removed:
					print(f"Cancelled reservation of {name} on {fn}.")
				else:
					print(f"{name} not found on flight {fn}.")
			else:
				found_flights = flights.search_passenger_across(name)
				if not found_flights:
					print(f"{name} has no reservations.")
				elif len(found_flights) == 1:
					flights.get_flight(found_flights[0]).passengers.remove(name)
					print(f"Cancelled reservation of {name} on {found_flights[0]}.")
				else:
					print("Passenger found on multiple flights:")
					for i, f in enumerate(found_flights, 1):
						print(f"{i}. {f}")
					pick = prompt("Enter number to cancel on (or 0 to cancel none): ").strip()
					try:
						p = int(pick)
					except ValueError:
						p = 0
					if 1 <= p <= len(found_flights):
						flights.get_flight(found_flights[p - 1]).passengers.remove(name)
						print(f"Cancelled reservation of {name} on {found_flights[p - 1]}.")
					else:
						print("No cancellation made.")

		elif choice == "3":
			name = prompt("Enter passenger name to check: ").strip()
			if not name:
				print("No name entered.")
				continue
			found = flights.search_passenger_across(name)
			if not found:
				print(f"{name} has no reservations.")
			else:
				print(f"{name} is reserved on: {', '.join(found)}")

		elif choice == "4":
			fn = prompt("Enter flight number to display (or press Enter to list all flights): ").strip()
			if fn:
				flight = flights.get_flight(fn)
				if not flight:
					print(f"Flight {fn} not found.")
				else:
					plist = flight.passengers.to_list()
					if not plist:
						print(f"No passengers on {fn}.")
					else:
						print(f"Passengers on {fn} ({len(plist)}):")
						for p in plist:
							print(f" - {p}")
			else:
				fl = flights.list_flights()
				if not fl:
					print("No flights.")
				else:
					for flight_number, count in fl:
						print(f"{flight_number}: {count} passenger(s)")

		elif choice == "5":
			fl = flights.list_flights()
			if not fl:
				print("No flights.")
			else:
				for flight_number, count in fl:
					print(f"{flight_number}: {count} passenger(s)")

		elif choice == "6":
			fn = prompt("Enter new flight number: ").strip()
			if not fn:
				print("No flight number entered.")
				continue
			flight = flights.add_flight(fn)
			print(f"Flight {flight.flight_number} added.")

		elif choice == "7":
			fn = prompt("Enter flight number to remove: ").strip()
			if not fn:
				print("No flight number entered.")
				continue
			ok = flights.remove_flight(fn)
			if ok:
				print(f"Flight {fn} removed.")
			else:
				print(f"Flight {fn} not found.")

		elif choice == "8":
			print("Goodbye.")
			break
		else:
			print("Invalid choice. Please choose 1-8.")


if __name__ == "__main__":
	try:
		main()
	except KeyboardInterrupt:
		print('\nInterrupted. Exiting.')
		sys.exit(0)
