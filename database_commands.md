# Database Check Commands for Chat App

## Quick Commands:

# 1. See all tables
sqlite3 instance/chat.db ".tables"

# 2. Count records in each table
sqlite3 instance/chat.db "SELECT 'Users: ' || COUNT(*) FROM user UNION SELECT 'Rooms: ' || COUNT(*) FROM room UNION SELECT 'Messages: ' || COUNT(*) FROM message UNION SELECT 'Memberships: ' || COUNT(*) FROM room_membership;"

# 3. See latest activity
sqlite3 instance/chat.db "SELECT 'Latest User: ' || username || ' (' || email || ')' FROM user ORDER BY created_at DESC LIMIT 1;"

# 4. See room details
sqlite3 instance/chat.db "SELECT name, description, CASE WHEN is_private THEN 'Private' ELSE 'Public' END as type, invite_code FROM room;"

# 5. See who's in which room
sqlite3 instance/chat.db "SELECT u.username, r.name as room, CASE WHEN rm.is_admin THEN 'Admin' ELSE 'Member' END as role FROM room_membership rm JOIN user u ON rm.user_id = u.id JOIN room r ON rm.room_id = r.id;"

# 6. Interactive mode (opens SQLite shell)
sqlite3 instance/chat.db

## In interactive mode, useful commands:
# .help               - Show help
# .tables             - List tables
# .schema table_name  - Show table structure
# .mode column        - Better formatting
# .headers on         - Show column headers
# .quit               - Exit