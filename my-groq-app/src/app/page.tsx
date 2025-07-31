'use client'

import { useState, useEffect } from 'react'
import Link from 'next/link'

interface FlaskData {
  message: string
  status: string
  contacts_count: number
}

export default function Home() {
  const [flaskData, setFlaskData] = useState<FlaskData | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    // Test connection to Flask backend
    fetch('/api/flask/api/health')
      .then(res => res.json())
      .then((data: FlaskData) => {
        setFlaskData(data)
        setLoading(false)
      })
      .catch((err: Error) => {
        console.error('Flask connection failed:', err)
        setFlaskData({
          message: 'Flask backend not available',
          status: 'disconnected',
          contacts_count: 0
        })
        setLoading(false)
      })
  }, [])

  return (
    <div className="px-4 py-8">
      <div className="text-center mb-8">
        <h1 className="text-4xl font-bold text-gray-900 mb-4">
          Business Platform with Groq AI
        </h1>
        <p className="text-lg text-gray-600 max-w-2xl mx-auto">
          A modern business management platform powered by DuckDB and enhanced with Groq AI capabilities.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-2">
            Flask Backend Status
          </h3>
          {loading ? (
            <p className="text-gray-600">Checking connection...</p>
          ) : (
            <div>
              <p className={`text-sm ${flaskData?.status === 'connected' ? 'text-green-600' : 'text-red-600'}`}>
                Status: {flaskData?.status || 'unknown'}
              </p>
              <p className="text-sm text-gray-600">
                Contacts: {flaskData?.contacts_count || 0}
              </p>
              <p className="text-sm text-gray-600">
                {flaskData?.message}
              </p>
            </div>
          )}
        </div>

        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-2">
            DuckDB Database
          </h3>
          <p className="text-sm text-gray-600">
            Local file-based database for business data storage
          </p>
          <p className="text-sm text-green-600 mt-2">
            ✓ Clean empty database ready for real data
          </p>
        </div>

        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-2">
            Groq AI Integration
          </h3>
          <p className="text-sm text-gray-600">
            Fast AI inference for business intelligence
          </p>
          <Link 
            href="/chat" 
            className="inline-block mt-2 text-blue-600 hover:text-blue-800"
          >
            Try AI Chat →
          </Link>
        </div>
      </div>

      <div className="bg-white rounded-lg shadow-md p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">
          Quick Actions
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <Link 
            href="/chat" 
            className="block p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
          >
            <h4 className="font-medium text-gray-900">AI Assistant</h4>
            <p className="text-sm text-gray-600">Chat with Groq AI about your business</p>
          </Link>
          
          <a 
            href="http://localhost:5000" 
            target="_blank" 
            rel="noopener noreferrer"
            className="block p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
          >
            <h4 className="font-medium text-gray-900">Flask Dashboard</h4>
            <p className="text-sm text-gray-600">Access the business management portal</p>
          </a>
          
          <a 
            href="http://localhost:5000/admin" 
            target="_blank" 
            rel="noopener noreferrer"
            className="block p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
          >
            <h4 className="font-medium text-gray-900">Admin Panel</h4>
            <p className="text-sm text-gray-600">Manage business operations</p>
          </a>
        </div>
      </div>
    </div>
  )
}