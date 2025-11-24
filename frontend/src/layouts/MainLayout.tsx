import React from 'react'
import { Link } from 'react-router-dom'

const MainLayout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  return (
    <div className="app-root">
      <nav className="top-nav">
        <div className="nav-left">
          <Link to="/" className="brand">
            <strong>RAG</strong> Assistant
          </Link>
        </div>
        <div className="nav-right">
          <Link to="/" className="nav-link">Home</Link>
          <Link to="/chat" className="nav-link primary">Chat</Link>
        </div>
      </nav>
      <main className="app-main">{children}</main>
      <footer className="app-footer">Built with ❤️ — place your footer links here.</footer>
    </div>
  )
}

export default MainLayout
