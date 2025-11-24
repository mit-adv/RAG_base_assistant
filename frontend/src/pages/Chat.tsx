import React, { useCallback, useState } from 'react'
import { v4 as uuidv4 } from 'uuid'
import ChatWindow, { Message } from '../components/ChatWindow'
import ChatInput from '../components/ChatInput'

function makeUserMessage(text: string): Message {
  return { id: uuidv4(), role: 'user', text }
}

function makeAssistantMessage(text?: string, audioUrl?: string): Message {
  return { id: uuidv4(), role: 'assistant', text, audioUrl }
}

export default function Chat() {
  const [messages, setMessages] = useState<Message[]>(() => [
    { id: 's1', role: 'system', text: 'Welcome to the RAG Assistant — try typing or hold the mic to speak.' }
  ])
  const [recording, setRecording] = useState(false)

  const pushMessage = useCallback((m: Message) => {
    setMessages((s) => [...s, m])
  }, [])

  const sendText = useCallback(async (text: string) => {
    pushMessage(makeUserMessage(text))
    // Try to send to backend chat endpoint
    try {
      const res = await fetch('/api/v1/assistant/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        // Backend expects `{ message: string }` (ChatMessage model)
        body: JSON.stringify({ message: text })
      })
      if (res.ok) {
        const data = await res.json()
        // Backend ChatResponse uses `answer` field; accept legacy `text` too
        const textResp = data?.answer ?? data?.text
        if (textResp) pushMessage(makeAssistantMessage(textResp))
        else pushMessage(makeAssistantMessage('Response received'))
      } else {
        // fallback: echo
        pushMessage(makeAssistantMessage(`(local) Echo: ${text}`))
      }
    } catch (err) {
      console.error(err)
      pushMessage(makeAssistantMessage(`(error) Could not reach server`))
    }
  }, [pushMessage])

  const handleAudioFile = useCallback(async (file: File) => {
    pushMessage(makeUserMessage('[voice message]'))
    setRecording(false)
    try {
      const fd = new FormData()
      fd.append('audio', file)
      // optional top_k
      const res = await fetch('/api/v1/assistant/voice', { method: 'POST', body: fd })
      if (!res.ok) {
        pushMessage(makeAssistantMessage('(error) Voice API returned error'))
        return
      }
      const ct = res.headers.get('content-type') || ''
      if (ct.startsWith('audio/')) {
        const blob = await res.blob()
        const url = URL.createObjectURL(blob)
        pushMessage(makeAssistantMessage(undefined, url))
      } else {
        // try parse json with ChatResponse { answer }
        const data = await res.json().catch(() => null)
        const textResp = data?.answer ?? data?.text
        if (textResp) pushMessage(makeAssistantMessage(textResp))
        else pushMessage(makeAssistantMessage('(voice) Response processed'))
      }
    } catch (err) {
      console.error(err)
      pushMessage(makeAssistantMessage('(error) Sending voice failed'))
    }
  }, [pushMessage])

  const onStartRecording = () => setRecording(true)
  const onStopRecording = () => setRecording(false)

  return (
    <div className="chat-page">
      <div className="chat-header">
        <h2>Assistant</h2>
        <p className="muted">Hold the mic to record — release to send.</p>
      </div>
      <ChatWindow messages={messages} />
      <ChatInput onSend={sendText} onStartRecording={onStartRecording} onStopRecording={onStopRecording} recording={recording} />
      {/* Hidden file input for recorded audio via MediaRecorder component: use a small inline recorder here */}
      <Recorder onRecorded={handleAudioFile} recording={recording} setRecording={setRecording} />
    </div>
  )
}

// Inline recorder component reused by ChatInput's mouse events
function Recorder({ onRecorded, recording, setRecording }: { onRecorded: (f: File) => Promise<void>; recording: boolean; setRecording: (b: boolean) => void }) {
  const mediaRef = React.useRef<MediaRecorder | null>(null)
  const chunksRef = React.useRef<Blob[]>([])

  React.useEffect(() => {
    let mounted = true
    async function start() {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
        const mr = new MediaRecorder(stream)
        mediaRef.current = mr
        chunksRef.current = []
        mr.ondataavailable = (e) => chunksRef.current.push(e.data)
        mr.onstop = async () => {
          if (!mounted) return
          const blob = new Blob(chunksRef.current, { type: 'audio/webm' })
          const file = new File([blob], 'recording.webm', { type: blob.type })
          await onRecorded(file)
          stream.getTracks().forEach((t) => t.stop())
          setRecording(false)
        }
        if (recording) mr.start()
      } catch (err) {
        console.error('recorder error', err)
        setRecording(false)
      }
    }
    if (recording) start()
    else {
      const mr = mediaRef.current
      if (mr && mr.state !== 'inactive') mr.stop()
    }
    return () => {
      mounted = false
      const mr = mediaRef.current
      if (mr && mr.state !== 'inactive') mr.stop()
    }
  }, [recording, onRecorded, setRecording])

  return null
}
