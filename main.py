import csv
import os
import uuid
from collections import deque
import networkx as nx
import matplotlib.pyplot as plt


class Station:
    def __init__(self, name, lines, neighbours):
        self.name = name
        self.lines = lines.split(";")
        self.neighbours = {}
        for pair in neighbours.split(";"):
            if ":" in pair:
                n, l = pair.split(":")
                self.neighbours[n] = l


class Ticket:
    def __init__(self, ticket_id, user_name, origin, destination, price, path):
        self.ticket_id = ticket_id
        self.user_name = user_name
        self.origin = origin
        self.destination = destination
        self.price = price
        self.path = path


class User:
    def __init__(self, user_name):
        self.user_name = user_name


class MetroSystem:
    def __init__(self):
        self.stations = {}
        self.tickets = []
        self.users = []
        self.load_stations()
        self.load_tickets()
        self.load_users()

    def load_stations(self):
        if not os.path.exists("stations.csv"):
            return
        with open("stations.csv", "r") as f:
            reader = csv.DictReader(f)
            for row in reader:
                name = row["name"]
                lines = row["lines"]
                neighbours = row["neighbours"]
                self.stations[name] = Station(name, lines, neighbours)

    def load_tickets(self):
        if not os.path.exists("tickets.csv"):
            return
        with open("tickets.csv", "r") as f:
            reader = csv.DictReader(f)
            for row in reader:
                ticket = Ticket(
                    row["ticket_id"],
                    row["user_name"],
                    row["origin"],
                    row["destination"],
                    float(row["price"]),
                    row["path"].split(";") if row.get("path") else [],
                )
                self.tickets.append(ticket)

    def load_users(self):
        if not os.path.exists("users.csv"):
            return
        with open("users.csv", "r") as f:
            reader = csv.DictReader(f)
            for row in reader:
                user = User(row["user_name"])
                self.users.append(user)

    def save_ticket(self, ticket):
        fieldnames = [
            "ticket_id",
            "user_name",
            "origin",
            "destination",
            "price",
            "path",
        ]
        write_header = not os.path.exists("tickets.csv")
        with open("tickets.csv", "a", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            if write_header:
                writer.writeheader()
            writer.writerow(
                {
                    "ticket_id": ticket.ticket_id,
                    "user_name": ticket.user_name,
                    "origin": ticket.origin,
                    "destination": ticket.destination,
                    "price": ticket.price,
                    "path": ";".join(ticket.path),
                }
            )

    def save_user(self, user):
        fieldnames = ["user_name"]
        write_header = not os.path.exists("users.csv")
        with open("users.csv", "a", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            if write_header:
                writer.writeheader()
            writer.writerow({"user_name": user.user_name})

    def show_stations(self):
        print("Available stations:")
        for station in self.stations.values():
            print(f"{station.name} (Lines: {', '.join(station.lines)})")

    def shortest_path(self, start, end):
        queue = deque([[start]])
        visited = set()
        while queue:
            path = queue.popleft()
            station = path[-1]
            if station == end:
                return path
            if station not in visited:
                visited.add(station)
                for neighbour in self.stations[station].neighbours:
                    new_path = list(path)
                    new_path.append(neighbour)
                    queue.append(new_path)
        return []

    def print_path_with_line_changes(self, path):
        if not path:
            return
        print("Instructions:")
        prev_line = None
        for i in range(len(path) - 1):
            from_station = self.stations[path[i]]
            to_station = path[i + 1]
            line = from_station.neighbours[to_station]
            if prev_line and line != prev_line:
                print(f"Change line at {path[i]} to {line}")
            print(f"- Go to {to_station} via {line} line")
            prev_line = line

    def visualize_network(self):
        line_colors = {"Red": "red", "Blue": "blue", "Green": "green"}
        G = nx.Graph()
        edge_colors = []
        edge_labels = {}
        edges = set()
        for station in self.stations.values():
            for neighbour, line in station.neighbours.items():
                edge = tuple(sorted([station.name, neighbour]))
                if edge not in edges:
                    edges.add(edge)
                    color = line_colors.get(line, "black")
                    G.add_edge(station.name, neighbour)
                    edge_colors.append(color)
                    edge_labels[(station.name, neighbour)] = line
        pos = nx.spring_layout(G)
        nx.draw(
            G,
            pos,
            with_labels=True,
            node_color="lightblue",
            node_size=2000,
            edge_color=edge_colors,
            width=2,
        )
        nx.draw_networkx_edge_labels(
            G, pos, edge_labels=edge_labels, font_color="black", font_size=9
        )
        plt.title("Metro Map Visualization")
        plt.show()

    def buy_ticket(self, user_name, origin, destination):
        if user_name not in [user.user_name for user in self.users]:
            user = User(user_name)
            self.users.append(user)
            self.save_user(user)
        path = self.shortest_path(origin, destination)
        if not path:
            print("No route available.")
            return
        price = 10 * (len(path) - 1)
        ticket_id = str(uuid.uuid4())
        ticket = Ticket(ticket_id, user_name, origin, destination, price, path)
        self.tickets.append(ticket)
        self.save_ticket(ticket)
        print(f"Ticket purchased! ID: {ticket_id}, Price: Rs. {price}")
        self.print_path_with_line_changes(path)

    def show_tickets(self, user_name):
        print(f"Tickets for {user_name}:")
        for t in self.tickets:
            if t.user_name == user_name:
                print(
                    f"ID: {t.ticket_id}, {t.origin} -> {t.destination}, Price: Rs. {t.price}"
                )
                self.print_path_with_line_changes(t.path)


def main():
    system = MetroSystem()
    while True:
        print(
            "\n1. Show stations\n2. Buy ticket\n3. Show my tickets\n4. Visualize metro map\n0. Exit"
        )
        choice = input("Choose: ")
        if choice == "1":
            system.show_stations()
        elif choice == "2":
            user = input("Name: ")
            origin = input("Origin station: ")
            destination = input("Destination station: ")
            system.buy_ticket(user, origin, destination)
        elif choice == "3":
            user = input("Your name: ")
            system.show_tickets(user)
        elif choice == "4":
            system.visualize_network()
        elif choice == "0":
            break


if __name__ == "__main__":
    main()
