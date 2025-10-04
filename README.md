# 💬 Real-Time Chat App

A real-time web chat application built with Flask, Flask-SocketIO, and SQLite, featuring user authentication, multiple chat rooms, and persistent chat history.

This project demonstrates backend + frontend integration, WebSockets for real-time communication, and deployment of a production-ready app.

⸻

## 🚀 Features

✅ Real-Time Messaging – chat instantly with multiple users  
✅ User Authentication – secure login/signup with password hashing  
✅ Multiple Chat Rooms – create and join different chatrooms  
✅ Persistent Chat History – messages are stored in SQLite and reload on refresh  
✅ Responsive UI – clean, minimal design with Bootstrap  
✅ Deployed Online – accessible anywhere with a shareable link  

⸻

## 🖼️ Screenshots

### 🔑 Login Page
(screenshot here)

### 💬 Chat Interface
(screenshot here)

### 📂 Chat Rooms
(screenshot here)

⸻

## 🛠️ Tech Stack

**Frontend:**
- HTML, CSS (Bootstrap)
- JavaScript (Socket.IO client)

**Backend:**
- Python (Flask)
- Flask-SocketIO
- Flask-Login (authentication)
- SQLite (database)

**Deployment:**
- Render / Heroku

⸻

## 📂 Project Structure

```
chat-app/
│
├── app.py                  # Main Flask app (server + routes + socket events)
├── requirements.txt        # Python dependencies
├── config.py               # Config (secret keys, DB config)
│
├── instance/
│   └── chat.db             # SQLite database
│
├── templates/              # HTML templates
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── chat.html
│   └── rooms.html
│
├── static/                 # CSS, JS, images
│   ├── css/
│   │   └── styles.css
│   ├── js/
│   │   └── chat.js
│   └── images/
│
├── models/                 # Database models
│   ├── user.py
│   └── message.py
│
├── utils/                  # Helper functions
│   └── auth.py
│
└── README.md               # Project documentation
```

⸻

## ⚡ Installation & Setup

### Prerequisites
- Python 3.7 or higher
- Git

### 1. Clone the Repository
```bash
git clone https://github.com/IsmailMahomed890/real-time-chat-app.git
cd real-time-chat-app
```

### 2. Create Virtual Environment (Recommended)
```bash
# Create virtual environment
python -m venv chat_env

# Activate virtual environment
# On macOS/Linux:
source chat_env/bin/activate
# On Windows:
chat_env\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Set Up Environment Variables
Create a `.env` file in the root directory:
```env
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///instance/chat.db
```

### 5. Initialize Database
```bash
python -c "from app import init_db; init_db()"
```

### 6. Run the Application
```bash
python app.py
```

The app will be available at `http://localhost:5000`

⸻

## 📖 Usage

1. Register a new account
2. Log in with your credentials  
3. Join/create a chatroom
4. Start chatting in real-time 🎉

⸻

## 🎯 Future Improvements

- ✅ Private messaging (DMs)
- ✅ File sharing (images, docs, etc.)
- ✅ Notifications for new messages
- ✅ Docker support

⸻

## 🤝 Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss what you'd like to change.

⸻

## 📜 License

This project is licensed under the MIT License.