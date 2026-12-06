from werkzeug.security import generate_password_hash
import json
from datetime import datetime

users = {
    "admin": {
        "password": generate_password_hash("admin123"),
        "role": "admin",
        "created_at": datetime.now().isoformat()
    }
}

with open("users.json", "w") as f:
    json.dump(users, f, indent=2)

print("Admin user created successfully")