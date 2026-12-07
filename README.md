# AI-Powered Code Review Bot

An AI-powered GitHub Pull Request review assistant that analyzes code changes using Groq AI and automatically posts review feedback on GitHub.

## Features

- Automatically detects GitHub Pull Request events.
- Fetches changed files from Pull Requests.
- Uses Groq AI to analyze code changes.
- Identifies potential bugs, security concerns, performance issues, and code-quality problems.
- Automatically posts AI-generated feedback as a GitHub Pull Request comment.
- Verifies GitHub webhook signatures for request security.

## Technologies Used

- Python
- FastAPI
- Groq API
- GitHub REST API
- GitHub Webhooks
- Uvicorn
- Ngrok

## Project Structure

```text
AI-Code-Review-Bot/
│
├── app/
│   ├── main.py
│   ├── reviewer.py
│   └── server.py
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup Instructions

1. Clone the repository:

   `git clone https://github.com/gvinita2967-hub/ai-code-review-bot.git`

2. Open the project folder:

   `cd ai-code-review-bot`

3. Create a virtual environment:

   `python -m venv venv`

4. Activate it on Windows:

   `venv\Scripts\activate`

5. Install dependencies:

   `pip install -r requirements.txt`

6. Create a `.env` file in the project root and configure:

   - `GROQ_API_KEY`
   - `GITHUB_TOKEN`
   - `WEBHOOK_SECRET`

   Never commit your `.env` file or share its secrets.

7. Start the FastAPI server:

   `uvicorn app.server:app --reload`

8. Configure your GitHub webhook to send Pull Request events to your publicly accessible server URL followed by `/webhook`.

## How It Works

1. A developer opens or updates a GitHub Pull Request.
2. GitHub sends a webhook event to the FastAPI application.
3. The application verifies the webhook signature.
4. The bot fetches the Pull Request's changed code.
5. Groq AI analyzes the code.
6. The bot posts the generated review as a GitHub comment.

## Project Status

Core MVP successfully tested with a GitHub Pull Request. AI-generated review comments are being posted automatically.

## Author

Developed as a Python and AI integration project.