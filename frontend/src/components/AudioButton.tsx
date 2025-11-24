import React, { useRef, useState } from 'react'

type Props = {
  onAudioRecorded: (file: File) => Promise<void>
}

export default function AudioButton({ onAudioRecorded }: Props) {
  const mediaRecorderRef = useRef<MediaRecorder | null>(null)
  const chunksRef = useRef<Blob[]>([])
  const [recording, setRecording] = useState(false)

  async function start() {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      const mr = new MediaRecorder(stream)
      mediaRecorderRef.current = mr
      chunksRef.current = []
      mr.ondataavailable = (e) => chunksRef.current.push(e.data)
      mr.onstop = async () => {
        const blob = new Blob(chunksRef.current, { type: 'audio/webm' })
        const file = new File([blob], 'recording.webm', { type: blob.type })
        await onAudioRecorded(file)
        stream.getTracks().forEach((t) => t.stop())
      }
      mr.start()
      setRecording(true)
    } catch (err) {
      console.error('microphone error', err)
      alert('Unable to access microphone')
    }
  }

  function stop() {
    const mr = mediaRecorderRef.current
    if (!mr) return
    mr.stop()
    mediaRecorderRef.current = null
    setRecording(false)
  }

  return (
    <button
      className={`audio-btn ${recording ? 'recording' : ''}`}
      onMouseDown={start}
      onMouseUp={stop}
      onTouchStart={start}
      onTouchEnd={stop}
      title="Hold to record"
    >
      {recording ? 'Recording…' : 'Hold to talk'}
    </button>
  )
}
