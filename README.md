AI-Powered Intelligent Project Management Platform (ProjectHub)

A full-stack, AI-powered project management platform designed to simplify project planning, task management, team collaboration, and project monitoring. ProjectHub uses Google Gemini AI to assist managers in analyzing project requirements, generating suggested tasks, recommending priorities, and identifying potential risks.

📌 Project Overview

ProjectHub is a web-based project management application developed using React, Python, FastAPI, and MySQL.

The platform provides centralized project management with role-based access for administrators, managers, and employees.

Managers can create projects, manage requirements, generate AI-assisted task suggestions, assign tasks, organize sprints, manage team members, monitor project progress, review employee documents, and communicate with their teams.

Employees can access their assigned projects and tasks, update task progress, add comments, upload documents, and communicate with project members.

The application uses JWT-based authentication, bcrypt password hashing, and role-based authorization to protect user accounts and restrict access to authorized operations.

Google Gemini API is integrated through the Google Gen AI SDK to provide AI-assisted requirement analysis and project-planning recommendations.

✨ Key Features

👨‍💼 Manager Features

Manager login and authentication

Create, view, update, and delete projects

Add and analyze project requirements using Gemini AI

Generate AI-assisted task suggestions

View suggested priorities and potential project risks

Create, update, and delete tasks

Assign tasks to employees

Create and manage project sprints

Invite employees to projects

Manage project members

Create and manage project risks

Monitor task and project progress

View dashboard statistics

View task comments with actual sender names

Communicate with project team members

View and review employee-uploaded PDF documents

Approve or reject submitted documents

Schedule project meetings and share meeting links

👨‍💻 Employee Features

Employee login and authentication

View assigned tasks

View project information

Update assigned task status

Update permitted task information

Add comments to assigned tasks

View comments with actual employee names

Upload PDF documents for review

View document review status

Communicate with project team members

Access project meetings and shared meeting links

Restricted access to manager-only operations

🛡️ Administrator Features

Administrator authentication

Access to designated administrative operations

Role-based access restrictions

🤖 AI-Powered Requirement Analysis

ProjectHub integrates Google Gemini AI to assist managers with project planning.

The AI analysis can provide:

Requirement classification

Priority suggestions

Suggested development tasks

Potential project risks

Project-planning recommendations

Managers can review the AI-generated suggestions before using them in project planning.

🏗️ System Architecture

The application follows a layered full-stack architecture.

                    USERS
                      |
                      v
             +-------------------+
             |   React Frontend  |
             | JavaScript / CSS  |
             +---------+---------+
                       |
                   HTTP / JSON
                       |
                       v
             +-------------------+
             |  FastAPI Backend  |
             |      Python       |
             +---------+---------+
                       |
             +---------+----------+
             |         |          |
             v         v          v
          Security  Business    Gemini AI
           / JWT     Logic        API
             |         |          |
             +---------+----------+
                       |
                       v
             +-------------------+
             |   SQLAlchemy ORM  |
             +---------+---------+
                       |
                       v
             +-------------------+
             | MySQL / TiDB Cloud|
             +-------------------+

Request Flow

For example, when a manager creates a project:

Manager
   |
   v
React Frontend
   |
   | HTTP POST Request
   v
FastAPI Backend
   |
   v
JWT Authentication
   |
   v
Role Authorization
   |
   v
Pydantic Validation
   |
   v
SQLAlchemy ORM
   |
   v
MySQL Database
   |
   v
JSON Response
   |
   v
React Dashboard

🛠️ Technologies Used

Frontend

React

JavaScript

HTML

CSS

Vite

Backend

Python

FastAPI

Uvicorn

Pydantic

Database

MySQL

TiDB Cloud

SQLAlchemy

PyMySQL

Artificial Intelligence

Google Gemini API

Google Gen AI SDK

Authentication and Security

JWT Authentication

bcrypt Password Hashing

Passlib

Role-Based Access Control

Development Tools

Visual Studio Code

Git

GitHub

FastAPI Swagger UI

Deployment

Render

TiDB Cloud

📂 Project Structure

AI-Project-Management-Platform/
│
├── README.md
├── .gitignore
│
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── security.py
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   │
│   ├── package.json
│   ├── package-lock.json
│   └── ...
│
└── database/
    └── schema.sql

Note: This shows the main application files. Additional frontend components and backend files may exist in the repository.

Important Security Files

The following files and directories should not be committed to GitHub:

backend/.env

backend/.venv/

backend/__pycache__/

frontend/.env

frontend/node_modules/

Environment files may contain database credentials, Gemini API keys, and JWT secrets. Keep these values private.

📂 Backend File Responsibilities

main.py

The main FastAPI application.

It contains API endpoints for:

Authentication and user operations

Projects

Requirements

AI requirement analysis

Tasks and task assignment

Sprints

Project members

Employee invitations

Comments

Risks

Document uploads and reviews

Team messaging

Meeting management

Dashboard-related operations

It acts as the main controller between the frontend, database, and application services.

database.py

Responsible for configuring database connectivity using SQLAlchemy.

Main responsibilities:

SQLAlchemy engine configuration

Database session management

Declarative base configuration

Database connection settings

The application supports local MySQL development and TiDB Cloud production database connectivity.

models.py

Contains SQLAlchemy ORM models representing database tables.

The main models include:

User

Project

Requirement

Task

Sprint

ProjectMember

Comment

Risk

Invitation

Document

Message

Meeting

schemas.py

Contains Pydantic schemas used for:

Request validation

Response validation

API data structures

User and project information

Task and sprint operations

Comments and messaging

Document and meeting operations

security.py

Responsible for application security.

It handles:

Password hashing

Password verification

JWT creation

JWT verification

User authentication

Current-user identification

Role-based authorization

AI Requirement Analysis

The application integrates Google Gemini through the Google Gen AI SDK.

The backend communicates with Gemini to analyze submitted project requirements and generate project-planning suggestions.

🗄️ Database Design

The application uses the database:

ai_project_management

The main database tables are:

users

projects

requirements

tasks

sprints

project_members

comments

risks

invitations

documents

messages

meetings

Table Responsibilities

Table

Purpose

users

Stores user accounts and roles

projects

Stores project information

requirements

Stores project requirements and AI analysis

tasks

Stores development tasks and assignments

sprints

Stores sprint information

project_members

Connects users with projects

comments

Stores task-related comments

risks

Stores project risks and recommendations

invitations

Stores employee project invitations

documents

Stores uploaded documents and review information

messages

Stores project team messages

meetings

Stores meeting schedules and meeting links

Database Relationships

User
 |
 +---- Created Projects
 |
 +---- Assigned Tasks
 |
 +---- Project Memberships
 |
 +---- Comments
 |
 +---- Uploaded Documents
 |
 +---- Messages


Project
 |
 +---- Requirements
 |
 +---- Tasks
 |
 +---- Sprints
 |
 +---- Project Members
 |
 +---- Risks
 |
 +---- Invitations
 |
 +---- Documents
 |
 +---- Messages
 |
 +---- Meetings


Requirement
 |
 +---- Tasks


Task
 |
 +---- Comments
 |
 +---- Documents

These relationships connect users, projects, requirements, tasks, and collaboration activities.

🔐 Authentication and Authorization

JWT Authentication

The application uses JSON Web Tokens (JWT) for authentication.

Login Flow

User enters credentials
          |
          v
     POST /login
          |
          v
   Find user in database
          |
          v
    Verify password
          |
          v
    Verify user role
          |
          v
     Generate JWT
          |
          v
   Return access token
          |
          v
  Frontend stores token

Protected API requests include:

Authorization: Bearer <JWT>

Role-Based Access Control

The application restricts operations based on user roles.

Manager

Managers can manage projects, requirements, tasks, sprints, team members, risks, documents, meetings, and project communication.

Employee

Employees can access assigned work, update permitted task information, add comments, upload documents, and communicate with project members.

Administrator

Administrators have access to designated administrative operations.

Security Validation

The backend performs authorization checks instead of relying only on frontend restrictions.

Examples include:

Employees cannot perform manager-only project operations.

Employees cannot access or update tasks assigned to other employees.

Comments are associated with the authenticated user.

Passwords are hashed before database storage.

Protected endpoints require valid authentication.

🤖 AI Requirement Analysis Workflow

The AI-assisted requirement analysis follows this workflow:

Manager enters requirement
          |
          v
     FastAPI Backend
          |
          v
     Gemini AI Service
          |
          v
   Requirement Analysis
          |
    +-----+-----+------+
    |     |     |      |
    v     v     v      v
  Type Priority Tasks Risks
          |
          v
  Manager Reviews Results
          |
          v
   Project Planning

The AI helps managers understand requirements and prepare suggested development tasks, priorities, and potential risks.

The manager remains responsible for reviewing and approving the suggestions.

💬 Team Communication

ProjectHub includes a project messaging feature.

Managers and employees can:

Send messages to project teams.

View project messages.

Identify message senders by their actual names.

View message timestamps.

Messages are stored in the database and retrieved through backend APIs.

📄 Document Management

The platform supports PDF document submission and review.

Document Workflow

Employee uploads PDF
          |
          v
    Backend receives file
          |
          v
   Document stored in DB
          |
          v
   Manager views document
          |
          v
   Manager reviews document
          |
     +----+----+
     |         |
     v         v
  Approved  Rejected
     |         |
     +----+----+
          |
          v
   Employee views status

Document records include information such as the original filename, uploader, review status, reviewer, and review notes.

📅 Meeting Management

The application includes meeting management functionality.

Managers can:

Create project meetings.

Set meeting titles.

Schedule meeting dates and times.

Add meeting URLs.

Manage meeting status.

Employees can access shared meeting information.

The current feature supports meeting scheduling and meeting-link sharing rather than built-in video conferencing.

📊 Manager Dashboard

The manager dashboard provides an overview of project activities.

It includes statistics such as:

Total Projects

Total Tasks

Completed Tasks

In-Progress Tasks

Overall Project Progress

The dashboard retrieves information from the backend and displays project statistics.

👨‍💻 Employee Workflow

Employee Login
      |
      v
JWT Authentication
      |
      v
Employee Dashboard
      |
      v
View Assigned Tasks
      |
      v
Update Task Status
      |
      v
Add Task Comments
      |
      v
Upload Documents
      |
      v
Team Communication
      |
      v
View Updated Progress

The backend verifies the authenticated employee's permissions before allowing task-related operations.

🧪 Testing

The application can be tested through the frontend and FastAPI Swagger UI.

Swagger documentation is available during local development at:

http://127.0.0.1:8000/docs

Testing areas include:

User registration and login

JWT authentication

Role mismatch handling

Manager authorization

Employee task access

Project creation and management

Requirement management

AI requirement analysis

Task creation and assignment

Task status updates

Sprint management

Project member management

Employee invitations

Comment creation and authorization

Sender-name display

Project risks

Team messaging

Document upload and review

Meeting management

Dashboard statistics

Security Testing

The backend includes authorization checks to prevent employees from accessing manager-only operations.

Examples of expected behavior:

Operation

Expected result

Employee creates project

403 Forbidden

Employee updates project

403 Forbidden

Employee deletes project

403 Forbidden

Employee creates requirement

403 Forbidden

Employee creates task

403 Forbidden

Employee comments on assigned task

Success

Employee comments on unassigned task

403 Forbidden

⚙️ Installation and Setup

Prerequisites

Install the following:

Python

Node.js

npm

MySQL

Git

🐍 Backend Setup

Open a terminal inside the backend directory.

1. Create virtual environment

python -m venv .venv

2. Activate virtual environment

Windows PowerShell:

.\.venv\Scripts\Activate.ps1

3. Install dependencies

pip install -r requirements.txt

4. Configure environment variables

Create a .env file inside the backend directory.

Example:

MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_DATABASE=ai_project_management

SECRET_KEY=your_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

GEMINI_API_KEY=your_gemini_api_key

Use your own local database credentials and API key. Never upload this file to GitHub.

5. Create the database

Use the SQL script available in:

database/schema.sql

Make sure the database tables match the application's SQLAlchemy models.

6. Start FastAPI

uvicorn main:app --reload

Backend server:

http://127.0.0.1:8000

Swagger documentation:

http://127.0.0.1:8000/docs

⚛️ Frontend Setup

Open another terminal inside the frontend directory.

1. Install dependencies

npm install

2. Start React development server

npm run dev

Vite will display a local URL, usually:

http://localhost:5173

3. Build frontend

npm run build

The production build is generated in the dist/ directory.

☁️ Deployment Architecture

ProjectHub is configured for cloud deployment.

Component

Platform

Frontend

Render

Backend

Render

Production Database

TiDB Cloud

Source Code

GitHub

AI Provider

Google Gemini

The deployed frontend communicates with the deployed FastAPI backend through HTTP requests.

The backend connects to TiDB Cloud using environment variables configured in Render.

Sensitive credentials are stored in deployment environment settings rather than committed to the source-code repository.

🔮 Future Enhancements

Possible future improvements include:

Improve AI analysis accuracy using structured outputs, validation, and evaluation.

Implement email notifications and automated task reminders.

Enhance team messaging and collaboration.

Develop advanced project reports and analytics.

Strengthen application security and role-based access control.

Integrate built-in video conferencing into the existing meeting management feature.

Implement AI-powered task estimation and sprint planning.

Introduce automated backend and frontend testing.

Improve project visualization with advanced charts and Kanban boards.

📌 Project Status

The core ProjectHub application includes the following major components:

React Frontend

FastAPI Backend

MySQL / TiDB Cloud Database

SQLAlchemy ORM

JWT Authentication

bcrypt Password Hashing

Role-Based Authorization

Administrator, Manager, and Employee Roles

Project Management

Requirement Management

Gemini AI Integration

AI-Assisted Task Suggestions

Task Assignment and Tracking

Sprint Management

Project Member Management

Employee Invitations

Task Comments with Sender Names

Project Team Messaging

PDF Document Upload and Review

Meeting Scheduling and Link Sharing

Project Risks

Manager Dashboard

Cloud Deployment Configuration

🧠 Learning Outcomes

This project provides practical experience with:

Full-stack web development

React and JavaScript

Python and FastAPI

REST API development

MySQL and SQLAlchemy ORM

Database design and relationships

Pydantic validation

JWT authentication

Password hashing

Role-Based Access Control

Frontend-backend integration

Google Gemini API integration

AI-assisted project planning

File upload and document management

Git and GitHub

Cloud deployment

👨‍💻 Author

Chakri Pavuluri

B.Tech – Computer Science and Engineering (AI & ML)

AI/ML and Full-Stack Development Project