import React, { useRef, useState } from 'react'

type Props = {
  onSend: (text: string) => Promise<void>
  onStartRecording: () => void
  onStopRecording: () => void
  recording: boolean
}

const ChatInput: React.FC<Props> = ({ onSend, recording, onStartRecording, onStopRecording }) => {
  const [text, setText] = useState('')
  const taRef = useRef<HTMLTextAreaElement | null>(null)

  const send = async () => {
    if (!text.trim()) return
    await onSend(text.trim())
    setText('')
    // reset height
    if (taRef.current) taRef.current.style.height = 'auto'
  }

  const onKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      void send()
    }
  }

  const onChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setText(e.target.value)
    const ta = taRef.current
    if (!ta) return
    ta.style.height = 'auto'
    ta.style.height = Math.min(200, ta.scrollHeight) + 'px'
  }

  return (
    <div className="chat-input">
      <div className="input-area">
        <textarea
          ref={taRef}
          value={text}
          onChange={onChange}
          onKeyDown={onKeyDown}
          placeholder="Type a message... (Shift+Enter for newline)"
          rows={1}
        />

        <div className="input-actions">
          <button
            className={`mic-btn ${recording ? 'recording' : ''}`}
            onMouseDown={onStartRecording}
            onMouseUp={onStopRecording}
            onTouchStart={onStartRecording}
            onTouchEnd={onStopRecording}
            aria-label="Hold to record"
            title="Hold to record"
          >
            {recording ? '●' : '🎤'}
          </button>

          <button className="send-btn" onClick={() => void send()} aria-label="Send message">
            Send
          </button>
        </div>
      </div>
    </div>
  )
}

export default ChatInput
