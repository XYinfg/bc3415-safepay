"""
Seed script to populate database with demo data
Run with: python seed.py
"""

import sys
import os
import random
from datetime import datetime, timedelta
from decimal import Decimal
import uuid
import json

# Add parent directories to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../bff')))

import psycopg2
from psycopg2.extras import execute_values

# Database connection
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://safepay:safepay_dev_password@localhost:5432/safepay")

# Demo users
DEMO_USERS = [
    {"handle": "alice.tan"},
    {"handle": "bob.lim"},
    {"handle": "charlie.wong"},
    {"handle": "diana.chen"},
    {"handle": "eve.kumar"},
]

# Demo beneficiaries (mix of known and new)
DEMO_BENEFICIARIES = [
    # Alice's beneficiaries
    {"user_handle": "alice.tan", "name": "Bob Lim", "acct_ref": "BOB001", "phone": "+65-9123-4567"},
    {"user_handle": "alice.tan", "name": "Acme Pte Ltd", "acct_ref": "ACME123", "phone": "+65-6234-5678"},
    {"user_handle": "alice.tan", "name": "Mom", "acct_ref": "MOM789", "phone": "+65-9876-5432"},

    # Bob's beneficiaries
    {"user_handle": "bob.lim", "name": "Charlie Wong", "acct_ref": "CHAR456", "phone": "+65-9234-5678"},
    {"user_handle": "bob.lim", "name": "Utilities Co", "acct_ref": "UTIL999", "phone": "+65-6345-6789"},

    # Charlie's beneficiaries
    {"user_handle": "charlie.wong", "name": "Diana Chen", "acct_ref": "DIANA12", "phone": "+65-9345-6789"},
    {"user_handle": "charlie.wong", "name": "Landlord Services", "acct_ref": "LAND555", "phone": "+65-6456-7890"},

    # Diana's beneficiaries
    {"user_handle": "diana.chen", "name": "Eve Kumar", "acct_ref": "EVE678", "phone": "+65-9456-7890"},
    {"user_handle": "diana.chen", "name": "Coffee Shop", "acct_ref": "CAFE321", "phone": "+65-6567-8901"},
    {"user_handle": "diana.chen", "name": "Insurance Corp", "acct_ref": "INS444", "phone": "+65-6678-9012"},

    # Eve's beneficiaries
    {"user_handle": "eve.kumar", "name": "Alice Tan", "acct_ref": "ALICE99", "phone": "+65-9567-8901"},
    {"user_handle": "eve.kumar", "name": "Gym Membership", "acct_ref": "GYM777", "phone": "+65-6789-0123"},
]

# New beneficiaries for testing (will be added separately for demo scenarios)
NEW_BENEFICIARIES = [
    {"user_handle": "alice.tan", "name": "Suspicious Investment Ltd", "acct_ref": "SUS999", "phone": None},
    {"user_handle": "alice.tan", "name": "John Smith", "acct_ref": "JSMITH1", "phone": "+65-8888-8888"},
    {"user_handle": "bob.lim", "name": "Urgent Recovery Services", "acct_ref": "URG123", "phone": None},
    {"user_handle": "charlie.wong", "name": "Crypto Exchange", "acct_ref": "CRYPTO1", "phone": None},
    {"user_handle": "diana.chen", "name": "Tax Authority (Fake)", "acct_ref": "TAX9999", "phone": None},
    {"user_handle": "eve.kumar", "name": "Prize Winner Service", "acct_ref": "PRIZE88", "phone": None},
]

# CoP Registry entries (for mock CoP matching)
COP_REGISTRY = [
    {"acct_ref": "BOB001", "registered_name": "Bob Lim"},
    {"acct_ref": "ACME123", "registered_name": "Acme Pte Ltd"},
    {"acct_ref": "MOM789", "registered_name": "Mary Tan"},  # Registered as "Mary", not "Mom"
    {"acct_ref": "CHAR456", "registered_name": "Charlie Wong"},
    {"acct_ref": "UTIL999", "registered_name": "Utilities Company Pte Ltd"},
    {"acct_ref": "DIANA12", "registered_name": "Diana Chen"},
    {"acct_ref": "LAND555", "registered_name": "Landlord Services"},
    {"acct_ref": "EVE678", "registered_name": "Eve Kumar"},
    {"acct_ref": "CAFE321", "registered_name": "Coffee Shop Cafe"},
    {"acct_ref": "INS444", "registered_name": "Insurance Corporation"},
    {"acct_ref": "ALICE99", "registered_name": "Alice Tan"},
    {"acct_ref": "GYM777", "registered_name": "Fitness Gym Membership"},
    # New/suspicious ones - these will have mismatches
    {"acct_ref": "SUS999", "registered_name": "ABC Trading Company"},  # Mismatch!
    {"acct_ref": "JSMITH1", "registered_name": "Jonathan Smith"},  # Close match
    {"acct_ref": "URG123", "registered_name": "Recovery Services Ltd"},  # Partial match
    {"acct_ref": "CRYPTO1", "registered_name": "Digital Assets Exchange"},  # Mismatch
    {"acct_ref": "TAX9999", "registered_name": "Tax Collection Agency"},  # Close but suspicious
    {"acct_ref": "PRIZE88", "registered_name": "Prize Distribution Service"},  # Exact match but suspicious context
]


def connect_db():
    """Connect to PostgreSQL database"""
    conn = psycopg2.connect(DATABASE_URL)
    return conn


def clear_data(conn):
    """Clear existing seed data"""
    print("Clearing existing data...")
    with conn.cursor() as cur:
        cur.execute("TRUNCATE TABLE audit_log, risk_events, payments, beneficiaries, users, cop_registry, rag_docs, rag_chunks, alerts CASCADE")
    conn.commit()
    print("✓ Data cleared")


def seed_users(conn):
    """Seed demo users"""
    print("\nSeeding users...")
    user_ids = {}
    with conn.cursor() as cur:
        for user in DEMO_USERS:
            user_id = str(uuid.uuid4())
            cur.execute(
                "INSERT INTO users (id, handle) VALUES (%s, %s)",
                (user_id, user["handle"])
            )
            user_ids[user["handle"]] = user_id
    conn.commit()
    print(f"✓ Created {len(DEMO_USERS)} users")
    return user_ids


def seed_beneficiaries(conn, user_ids):
    """Seed demo beneficiaries"""
    print("\nSeeding beneficiaries...")
    beneficiary_ids = {}
    all_beneficiaries = DEMO_BENEFICIARIES + NEW_BENEFICIARIES

    with conn.cursor() as cur:
        for ben in all_beneficiaries:
            beneficiary_id = str(uuid.uuid4())
            user_id = user_ids.get(ben["user_handle"])
            if not user_id:
                continue

            cur.execute(
                "INSERT INTO beneficiaries (id, user_id, name, acct_ref, phone) VALUES (%s, %s, %s, %s, %s)",
                (beneficiary_id, user_id, ben["name"], ben["acct_ref"], ben["phone"])
            )
            beneficiary_ids[f"{ben['user_handle']}:{ben['acct_ref']}"] = beneficiary_id

    conn.commit()
    print(f"✓ Created {len(all_beneficiaries)} beneficiaries")
    return beneficiary_ids


def seed_cop_registry(conn):
    """Seed CoP registry for mock CoP service"""
    print("\nSeeding CoP registry...")
    with conn.cursor() as cur:
        for entry in COP_REGISTRY:
            cur.execute(
                "INSERT INTO cop_registry (acct_ref, registered_name) VALUES (%s, %s) ON CONFLICT (acct_ref) DO NOTHING",
                (entry["acct_ref"], entry["registered_name"])
            )
    conn.commit()
    print(f"✓ Created {len(COP_REGISTRY)} CoP registry entries")


def seed_payment_history(conn, user_ids, beneficiary_ids):
    """Seed historical payments for z-score calculations"""
    print("\nSeeding payment history (200 transactions)...")

    # Generate 200 historical payments with realistic patterns
    payments = []
    base_date = datetime.now() - timedelta(days=90)  # 90 days of history

    for i in range(200):
        # Pick random user
        user_handle = random.choice(list(user_ids.keys()))
        user_id = user_ids[user_handle]

        # Pick a beneficiary for this user
        user_beneficiaries = [k for k in beneficiary_ids.keys() if k.startswith(user_handle + ":")]
        if not user_beneficiaries:
            continue

        ben_key = random.choice(user_beneficiaries)
        beneficiary_id = beneficiary_ids[ben_key]

        # Generate amount (typically $50-$500 for regular payments)
        amount = Decimal(random.randint(50, 500))

        # Random date in the past 90 days
        payment_date = base_date + timedelta(days=random.randint(0, 89), hours=random.randint(8, 22))

        payments.append((
            str(uuid.uuid4()),
            user_id,
            beneficiary_id,
            amount,
            "SGD",
            "Regular payment",
            "EXECUTED",
            payment_date
        ))

    with conn.cursor() as cur:
        execute_values(
            cur,
            "INSERT INTO payments (id, user_id, beneficiary_id, amount, currency, memo, status, created_at) VALUES %s",
            payments
        )

    conn.commit()
    print(f"✓ Created {len(payments)} historical payments")


def main():
    """Main seed script"""
    print("=" * 60)
    print("SafePay Copilot - Database Seeding Script")
    print("=" * 60)

    try:
        conn = connect_db()
        print("✓ Connected to database")

        # Clear existing data
        clear_data(conn)

        # Seed data
        user_ids = seed_users(conn)
        beneficiary_ids = seed_beneficiaries(conn, user_ids)
        seed_cop_registry(conn)
        seed_payment_history(conn, user_ids, beneficiary_ids)

        # Save user IDs to a file for reference
        with open("demo_users.json", "w") as f:
            json.dump(user_ids, f, indent=2)

        print("\n" + "=" * 60)
        print("✓ Database seeding completed successfully!")
        print("=" * 60)
        print("\nDemo Users:")
        for handle, user_id in user_ids.items():
            print(f"  - {handle}: {user_id}")

        print("\nUser IDs saved to demo_users.json")

        conn.close()

    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
