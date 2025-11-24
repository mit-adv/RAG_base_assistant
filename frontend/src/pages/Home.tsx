import React from 'react'
import { Link } from 'react-router-dom'

export default function Home() {
  return (
    <div className="home-hero">
      <div className="hero-inner">
        <h1 className="hero-title">RAG Assistant</h1>
        <p className="hero-sub">A speech-to-speech assistant that answers questions from your knowledge base.</p>
        <div className="hero-actions">
          <Link to="/chat" className="btn btn-primary">Open Chat</Link>
          <a className="btn btn-ghost" href="#features">Learn more</a>
        </div>
      </div>
      <div id="features" className="features">
        <h3>Features</h3>
        <ul>
          <li>Speech-to-Text (Whisper)</li>
          <li>RAG retrieval with FAISS</li>
          <li>LLM generation + TTS</li>
        </ul>
      </div>
    </div>
  )
}
