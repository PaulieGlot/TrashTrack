class UserRecord():
    def __init__(self) -> None:
        "Setting up type names"
        self.user_name: str = ""
        self.user_id: str = ""

    def set_user_name(self, name: str ) -> None:
        "Updates a username"
        self.user_name = name

    def set_user_id(self, user_id: str) -> None:
        "Updates a user ID"
        self.user_id = user_id

    def __str__(self) -> str:
        "Displays the user's name and ID"
        string_representation = ( 
            f"""Username: {self.user_name}\n"""
            f"""User ID: {self.user_id}\n"""
        )
        return string_representation 

if __name__ == "__main__":
    record = UserRecord()
    print(record)