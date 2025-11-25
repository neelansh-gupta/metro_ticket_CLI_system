import csv


def reset_users_csv():
    with open("users.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["user_name"])


def reset_tickets_csv():
    with open("tickets.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            ["ticket_id", "user_name", "origin", "destination", "price", "path"]
        )


def reset_stations_csv():
    with open("stations.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["name", "lines", "neighbours"])
        # Sample 5-station, proper neighbour/line assignments:
        writer.writerow(["A", "Red", "B:Red;C:Blue"])
        writer.writerow(["B", "Red;Blue", "A:Red;C:Blue;D:Red"])
        writer.writerow(["C", "Blue;Green", "A:Blue;B:Blue;D:Green;E:Green"])
        writer.writerow(["D", "Red;Green", "B:Red;C:Green;E:Green"])
        writer.writerow(["E", "Green", "C:Green;D:Green"])


def main():
    reset_users_csv()
    reset_tickets_csv()
    reset_stations_csv()
    print(
        "All CSV files have been reset! You may now re-run your metro Python code safely."
    )


if __name__ == "__main__":
    main()
