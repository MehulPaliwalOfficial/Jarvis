import json
import os


class ContactsManager:

    def __init__(self):
        self.contacts_path = "Data/contacts.json"
        self.contacts = self._load_contacts()

    # -------------------------
    # LOAD CONTACTS
    # -------------------------
    def _load_contacts(self):
        if not os.path.exists(self.contacts_path):
            print("[Contacts] No contacts file found")
            return {}

        try:
            with open(self.contacts_path, "r") as f:
                contacts = json.load(f)

            print(f"[Contacts] Loaded {len(contacts)} contacts")
            return contacts

        except Exception as e:
            print("[Contacts] Error:", e)
            return {}

    # -------------------------
    # GET CONTACT (ADVANCED)
    # -------------------------
    def get_contact(self, name):
        name = name.lower().strip()

        for main_name, data in self.contacts.items():
            aliases = data.get("aliases", [])

            for alias in aliases:
                alias_clean = alias.lower().strip()

                # Exact match
                if name == alias_clean:
                    return data

                # Partial match (smart fallback)
                if name in alias_clean or alias_clean in name:
                    return data

        return None


# -------------------------
# TEST
# -------------------------
# if __name__ == "__main__":
#     cm = ContactsManager()

#     print("\n--- ALL CONTACTS ---\n")
#     for name, data in cm.contacts.items():
#         print(name, "->", data)

#     print("\n--- SEARCH TEST ---")
#     name = input("Enter name: ")
#     print(cm.get_contact(name))