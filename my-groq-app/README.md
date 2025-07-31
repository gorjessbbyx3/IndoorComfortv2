# Business Platform - Next.js + Groq AI Integration

This is a modern Next.js frontend for the Hawaiian Business Management Platform, featuring Groq AI integration for enhanced user interactions.

## Features

- 🚀 **Next.js 15** with TypeScript and Tailwind CSS
- 🤖 **Groq AI Integration** for fast AI inference
- 🔄 **Flask Backend Integration** via API rewrites
- 📱 **Responsive Design** optimized for all devices
- ⚡ **Real-time Chat** with AI business assistant

## Setup

1. **Install Dependencies**
   ```bash
   npm install
   ```

2. **Environment Variables**
   Create a `.env.local` file:
   ```
   GROQ_API_KEY=your_groq_api_key_here
   ```

3. **Start Development Server**
   ```bash
   npm run dev
   ```

4. **Build for Production**
   ```bash
   npm run build
   npm start
   ```

## API Integration

The application integrates with the Flask backend through:
- Health check endpoint: `/api/health`
- Groq AI endpoint: `/api/groq`
- Flask backend proxy: `/api/flask/*`

## Architecture

```
Frontend (Next.js) - Port 3000
├── AI Chat Interface (/chat)
├── Business Dashboard (/)
└── Health Monitoring (/api/health)

Backend (Flask) - Port 5000
├── Business Logic
├── DuckDB Database
└── API Endpoints
```

## Usage

1. **Home Page**: Overview of system status and quick actions
2. **AI Chat**: Interact with Groq-powered business assistant
3. **Flask Integration**: Seamless connection to business backend

Visit `http://localhost:3000` to access the modern frontend interface.