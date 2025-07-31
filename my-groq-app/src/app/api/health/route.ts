import { NextResponse } from 'next/server'

interface FlaskHealthData {
  message: string
  status: string
  contacts_count?: number
}

export async function GET() {
  try {
    // Test connection to Flask backend
    const flaskResponse = await fetch('http://localhost:5000/api/health', {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
      },
    })

    if (flaskResponse.ok) {
      const flaskData: FlaskHealthData = await flaskResponse.json()
      return NextResponse.json({
        status: 'healthy',
        nextjs: 'running',
        flask: 'connected',
        groq: process.env.GROQ_API_KEY ? 'configured' : 'not configured',
        flask_data: flaskData
      })
    } else {
      return NextResponse.json({
        status: 'partial',
        nextjs: 'running',
        flask: 'disconnected',
        groq: process.env.GROQ_API_KEY ? 'configured' : 'not configured',
        message: 'Flask backend not available'
      })
    }
  } catch (error: unknown) {
    return NextResponse.json({
      status: 'partial',
      nextjs: 'running',
      flask: 'error',
      groq: process.env.GROQ_API_KEY ? 'configured' : 'not configured',
      error: error instanceof Error ? error.message : 'Failed to connect to Flask backend'
    })
  }
}