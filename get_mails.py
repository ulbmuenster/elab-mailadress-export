import click
import requests
import sys
import json
from datetime import datetime
import os


def is_archived(user, teams_is_json=False):
    """Return True if user is archived in all their teams."""
    teams = user.get("teams") or []
    if teams_is_json and isinstance(teams, str):
        teams = json.loads(teams)
    return bool(teams) and all(t.get("is_archived") == 1 for t in teams)

def exit_with_error(message):
    print(message)
    if getattr(sys, "frozen", False):
        input("\nPress Enter to exit...")
    sys.exit(1)


class ElabFTW:
    """Class for interacting with an ElabFTW server."""

    session = None
    host_url = None

    def __init__(self, host_url, apikey, user_agent_string="api_test_elabftw"):
        """
        Initialize an instance of the ElabFTW class.

        Args:
            host_url (str): The URL of the ElabFTW server.
            apikey (str): The API key used for authentication.

        """
        print("Initializing ElabFTW class with user_agent_string: " + user_agent_string)
        self.host_url = host_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update(
            {"Authorization": apikey, "User-Agent": user_agent_string}
        )
        self.all_users = None
        self.user_data_list = None

    def check_connection(self):
        """Check if the connection to ElabFTW is working.

        Return True if the connection is working, otherwise raises a critical error and exits the script.
        """
        try:
            resp = self.session.get(self.host_url + "/api/v2/info")
        except requests.exceptions.ConnectionError:
            exit_with_error("Error connecting to ElabFTW: Connection refused")
        else:
            if resp.status_code != 200:
                exit_with_error(
                    "Error connecting to ElabFTW: "
                    + str(resp.status_code)
                    + " "
                    + resp.text
                )
            else:
                return True

    def get_all_users(self):
        """Get all users from ElabFTW as JSON."""
        print("Getting all users from ElabFTW...")
        resp = self.session.get(self.host_url + "/api/v2/users?includeArchived=1")
        if resp.status_code != 200:
            exit_with_error("Error getting users: " + resp.text)

        return resp.json()

    def get_active_users(self):
        active_users = [
            user for user in self.all_users
            if user.get("last_login") and not is_archived(user, teams_is_json=True)
        ]
        print(f"Number of active users: {len(active_users)}")
        return active_users

    def get_active_team_leaders(self):
        active_users = [user for user in self.all_users if user.get("last_login")]
        user_ids = [user["userid"] for user in active_users]
        user_data_list = []
        active_team_leaders = []
        total = len(user_ids)
        for i, user_id in enumerate(user_ids, 1):
            if i % 50 == 0 or i == total:
                print(f"Fetching user details: {i}/{total}...")
            user_resp = self.session.get(self.host_url + f"/api/v2/users/{user_id}")
            if user_resp.status_code != 200:
                print("Error get user object: " + user_resp.text)
            else:
                user_data_list.append(user_resp.json())

        for user in user_data_list:
            if is_archived(user):
                continue
            for team in user["teams"]:
                if team.get("is_admin") == 1:
                    active_team_leaders.append(user)
                    break
        print(f"Number of active team leaders: {len(active_team_leaders)}")
        return active_team_leaders


def connect_to_elabftw(ELABFTW_HOST, ELABFTW_APIKEY):
    # Check if the connection to ElabFTW is working

    elabftw = ElabFTW(ELABFTW_HOST, ELABFTW_APIKEY)

    if elabftw.check_connection():
        print("Connection to ElabFTW successful")
    else:
        print("Connection to ElabFTW failed")

    elabftw.all_users = elabftw.get_all_users()

    print(f"Total number of users: {len(elabftw.all_users)}")
    return elabftw


def save_for_outlook(userlist, type, output_dir):
    current_date = datetime.now().strftime("%Y-%m-%d")
    filename = f"{current_date}_{type}_user_mails_for_outlook.txt"
    emails = set([user["email"] for user in userlist])
    with open(os.path.join(output_dir, filename), "w") as f:
        f.write(" ; ".join(emails))
    print(f"{len(emails)} unique mail addresses saved to {os.path.join(output_dir, filename)}")


def save_to_textfile(userlist, type, output_dir):
    current_date = datetime.now().strftime("%Y-%m-%d")
    filename = f"{current_date}_{type}_user_mails.txt"
    emails = set([user["email"] for user in userlist])
    with open(os.path.join(output_dir, filename), "w") as f:
        f.write("\n".join(emails))
    print(f"{len(emails)} unique mail addresses saved to {os.path.join(output_dir, filename)}")


@click.command()
def start():
    
    output_dir = os.path.join(os.getcwd(), "output")
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    system = click.prompt("Staging (1) or Production (2)?", type=int)
    if system == 1:
        ELABFTW_HOST = "https://elab-staging.uni-muenster.de"
        click.echo(ELABFTW_HOST)
    elif system == 2:
        ELABFTW_HOST = "https://elab.uni-muenster.de"
        click.echo(ELABFTW_HOST)
    else:
        exit_with_error("Invalid option. Please choose 1 (Staging) or 2 (Production).")

    ELABFTW_APIKEY = click.prompt("Please enter your API key", type=str)
    elabftw = connect_to_elabftw(ELABFTW_HOST, ELABFTW_APIKEY)

    team_leaders_or_all_users = click.prompt(
        "Do you want to get all users (1) or only team leaders (2)?", type=int
    )
    if team_leaders_or_all_users == 1:
        print("Getting all active users...")
        type = "all"
        userlist = elabftw.get_active_users()
    elif team_leaders_or_all_users == 2:
        print("Getting all team leaders...")
        type = "team_leaders"
        userlist = elabftw.get_active_team_leaders()

    saving_option = click.prompt("Save to text file (1) or Outlook (2)?", type=int)
    if saving_option == 1:
        save_to_textfile(userlist, type, output_dir)
    elif saving_option == 2:
        save_for_outlook(userlist, type, output_dir)


if __name__ == "__main__":
    start()
