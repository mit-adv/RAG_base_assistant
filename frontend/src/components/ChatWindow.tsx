import React, { useEffect, useRef } from 'react'

export type Message = {
  id: string
  role: 'user' | 'assistant' | 'system'
  text?: string
  audioUrl?: string
}

const Bubble: React.FC<{ m: Message }> = ({ m }) => {
  const isUser = m.role === 'user'
  return (
    <div className={`bubble ${isUser ? 'user' : 'assistant'}`}>
      {m.text && <div className="bubble-text">{m.text}</div>}
      {m.audioUrl && (
        <audio controls src={m.audioUrl} className="bubble-audio" />
      )}
    </div>
  )
}

const ChatWindow: React.FC<{ messages: Message[] }> = ({ messages }) => {
  const ref = useRef<HTMLDivElement | null>(null)

  useEffect(() => {
    if (!ref.current) return
    ref.current.scrollTop = ref.current.scrollHeight
  }, [messages])

  return (
    <div className="chat-window" ref={ref}>
      <div className="messages">
        {messages.map((m) => (
          <Bubble key={m.id} m={m} />
        ))}
      </div>
    </div>
  )
}

export default ChatWindow
