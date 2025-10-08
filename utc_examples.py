# UTC Datetime Methods - Examples

from datetime import datetime, timezone

# Method 1: datetime.utcnow() - Will be deprecated in Python 3.12+
# This is what you're probably using
timestamp1 = datetime.utcnow()
print(f"Method 1 - utcnow(): {timestamp1}")

# Method 2: datetime.now(timezone.utc) - RECOMMENDED
# This is the modern, recommended approach
timestamp2 = datetime.now(timezone.utc)
print(f"Method 2 - now(timezone.utc): {timestamp2}")

# Method 3: For SQLAlchemy models (what you should use in your models)
# In your model definitions, use one of these:

# Option A: Using datetime.utcnow (current way)
# created_at = db.Column(db.DateTime, default=datetime.utcnow)

# Option B: Using lambda with timezone-aware datetime (RECOMMENDED)
# created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

print("\n=== For your models, use this import ===")
print("from datetime import datetime, timezone")
print("\n=== And in your model columns, use ===")
print("created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))")