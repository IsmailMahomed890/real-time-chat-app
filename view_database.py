#!/usr/bin/env python3
"""
Simple database viewer for your chat app
Run this script to see all data in your database
"""

import sqlite3
from datetime import datetime

def view_database():
    conn = sqlite3.connect('instance/chat.db')
    cursor = conn.cursor()
    
    print("=" * 60)
    print("🗄️  CHAT APP DATABASE VIEWER")
    print("=" * 60)
    
    # Users
    print("\n👥 USERS:")
    print("-" * 50)
    cursor.execute("SELECT id, username, email, created_at, is_active FROM user")
    users = cursor.fetchall()
    if users:
        print(f"{'ID':<3} {'Username':<15} {'Email':<20} {'Active':<6} {'Created'}")
        print("-" * 50)
        for user in users:
            created = user[3][:10] if user[3] else "N/A"  # Show just date
            active = "Yes" if user[4] else "No"
            print(f"{user[0]:<3} {user[1]:<15} {user[2]:<20} {active:<6} {created}")
    else:
        print("No users found")
    
    # Rooms
    print("\n🏠 ROOMS:")
    print("-" * 70)
    cursor.execute("SELECT id, name, description, is_private, invite_code, created_by FROM room")
    rooms = cursor.fetchall()
    if rooms:
        print(f"{'ID':<3} {'Name':<20} {'Description':<20} {'Private':<7} {'Invite Code':<10} {'Creator'}")
        print("-" * 70)
        for room in rooms:
            private = "Yes" if room[3] else "No"
            invite = room[4] if room[4] else "N/A"
            print(f"{room[0]:<3} {room[1]:<20} {room[2]:<20} {private:<7} {invite:<10} {room[5]}")
    else:
        print("No rooms found")
    
    # Room Memberships
    print("\n👤 ROOM MEMBERSHIPS:")
    print("-" * 50)
    cursor.execute("""
        SELECT rm.user_id, u.username, rm.room_id, r.name, rm.is_admin 
        FROM room_membership rm
        JOIN user u ON rm.user_id = u.id
        JOIN room r ON rm.room_id = r.id
    """)
    memberships = cursor.fetchall()
    if memberships:
        print(f"{'User ID':<7} {'Username':<15} {'Room ID':<7} {'Room Name':<15} {'Admin'}")
        print("-" * 50)
        for membership in memberships:
            admin = "Yes" if membership[4] else "No"
            print(f"{membership[0]:<7} {membership[1]:<15} {membership[2]:<7} {membership[3]:<15} {admin}")
    else:
        print("No memberships found")
    
    # Messages
    print("\n💬 RECENT MESSAGES (Last 10):")
    print("-" * 80)
    cursor.execute("""
        SELECT m.id, u.username, r.name, m.content, m.timestamp 
        FROM message m
        JOIN user u ON m.user_id = u.id
        JOIN room r ON m.room_id = r.id
        ORDER BY m.timestamp DESC
        LIMIT 10
    """)
    messages = cursor.fetchall()
    if messages:
        print(f"{'ID':<3} {'User':<12} {'Room':<15} {'Message':<30} {'Time'}")
        print("-" * 80)
        for message in messages:
            timestamp = message[4][:16] if message[4] else "N/A"  # Show date and time
            content = message[3][:30] + "..." if len(message[3]) > 30 else message[3]
            print(f"{message[0]:<3} {message[1]:<12} {message[2]:<15} {content:<30} {timestamp}")
    else:
        print("No messages found")
    
    conn.close()
    print("\n" + "=" * 60)

if __name__ == "__main__":
    view_database()