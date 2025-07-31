import { NextRequest, NextResponse } from 'next/server'
import Groq from 'groq-sdk'

const groq = new Groq({
  apiKey: process.env.GROQ_API_KEY || ''
})

interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
  timestamp: Date
}

interface RequestBody {
  message: string
  history: ChatMessage[]
}

export async function POST(request: NextRequest) {
  try {
    const { message, history }: RequestBody = await request.json()

    if (!process.env.GROQ_API_KEY) {
      return NextResponse.json(
        { error: 'GROQ_API_KEY environment variable is not set' },
        { status: 500 }
      )
    }

    // Convert history to Groq format
    const messages = [
      {
        role: 'system' as const,
        content: `You are a helpful AI assistant for a business management platform. The platform uses DuckDB for data storage and has features for contact management, service booking, and business analytics. 

        You can help with:
        - General business questions and advice
        - Explaining platform features
        - Business analysis and insights
        - Customer service best practices
        - Data interpretation

        Keep responses professional, helpful, and concise. If asked about technical details, explain them in simple terms.`
      },
      ...history.map((msg: ChatMessage) => ({
        role: msg.role as 'user' | 'assistant',
        content: msg.content
      })),
      {
        role: 'user' as const,
        content: message
      }
    ]

    const completion = await groq.chat.completions.create({
      messages,
      model: 'llama-3.1-70b-versatile',
      temperature: 0.7,
      max_tokens: 1000,
    })

    const response = completion.choices[0]?.message?.content || 'Sorry, I could not generate a response.'

    return NextResponse.json({ response })
  } catch (error) {
    console.error('Groq API error:', error)
    
    if (error instanceof Error && error.message.includes('API key')) {
      return NextResponse.json(
        { error: 'Invalid or missing Groq API key' },
        { status: 401 }
      )
    }

    return NextResponse.json(
      { error: 'Failed to get AI response' },
      { status: 500 }
    )
  }
}