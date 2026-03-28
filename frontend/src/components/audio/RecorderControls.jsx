import { useEffect, useRef, useState } from 'react'
import { Mic, MicOff, PenLine, Radio } from 'lucide-react'

const SpeechRecognitionApi =
  window.SpeechRecognition || window.webkitSpeechRecognition || null

export default function RecorderControls({ onTranscript, disabled = false }) {
  const [recording, setRecording] = useState(false)
  const [permissionState, setPermissionState] = useState('idle')
  const [noteText, setNoteText] = useState('')
  const recognitionRef = useRef(null)
  const startedAtRef = useRef(Date.now())

  useEffect(() => {
    return () => {
      recognitionRef.current?.stop?.()
    }
  }, [])

  async function ensureMicrophone() {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
    stream.getTracks().forEach((track) => track.stop())
    setPermissionState('granted')
  }

  async function handleToggle() {
    if (disabled) return

    if (recording) {
      recognitionRef.current?.stop?.()
      setRecording(false)
      return
    }

    try {
      await ensureMicrophone()
      startedAtRef.current = Date.now()
      setRecording(true)

      if (!SpeechRecognitionApi) {
        return
      }

      const recognition = new SpeechRecognitionApi()
      recognition.lang = 'zh-CN'
      recognition.continuous = true
      recognition.interimResults = false
      recognition.onresult = (event) => {
        const result = event.results[event.results.length - 1]
        const text = result?.[0]?.transcript?.trim()
        if (!text) return
        const elapsed = (Date.now() - startedAtRef.current) / 1000
        onTranscript({
          text,
          start_time: Math.max(0, elapsed - 5),
          end_time: elapsed,
          confidence: result?.[0]?.confidence ?? 1,
        })
      }
      recognition.onerror = () => {
        setRecording(false)
      }
      recognition.onend = () => {
        setRecording(false)
      }
      recognition.start()
      recognitionRef.current = recognition
    } catch (error) {
      console.error('microphone access failed', error)
      setPermissionState('denied')
      setRecording(false)
    }
  }

  function submitNote() {
    const text = noteText.trim()
    if (!text) return
    const elapsed = (Date.now() - startedAtRef.current) / 1000
    onTranscript({
      text,
      start_time: Math.max(0, elapsed - 5),
      end_time: elapsed,
      confidence: 1,
    })
    setNoteText('')
  }

  return (
    <section className="panel recorder-panel">
      <div className="section-head">
        <div>
          <p className="eyebrow">录音控制</p>
          <h2>让推荐页始终跟着对话走</h2>
        </div>
        <button className={`record-button ${recording ? 'is-live' : ''}`} onClick={handleToggle} disabled={disabled}>
          {recording ? <MicOff size={18} /> : <Mic size={18} />}
          <span>{recording ? '暂停录音' : '开始录音'}</span>
        </button>
      </div>

      <div className="status-strip">
        <div className={`status-pill is-${permissionState}`}>
          <Radio size={14} />
          <span>
            {permissionState === 'granted' && '麦克风权限已获取'}
            {permissionState === 'denied' && '麦克风权限被拒绝'}
            {permissionState === 'idle' && '等待授权'}
          </span>
        </div>
        <div className="status-pill">
          <span>转写方式：</span>
          <strong>{SpeechRecognitionApi ? '浏览器语音识别回退' : '手动速记回退'}</strong>
        </div>
      </div>

      <div className="note-composer">
        <label htmlFor="quick-note">当前环境不稳定时，用速记直接补一段文本</label>
        <div className="note-row">
          <textarea
            id="quick-note"
            value={noteText}
            onChange={(event) => setNoteText(event.target.value)}
            placeholder="例如：我们刚刚聊到沟通、理解和表达边界。"
          />
          <button className="secondary-button" onClick={submitNote} disabled={!noteText.trim()}>
            <PenLine size={16} />
            <span>写入转写</span>
          </button>
        </div>
      </div>
    </section>
  )
}
