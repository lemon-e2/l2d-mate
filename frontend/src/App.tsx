import './App.css'
import { useState, useRef, useEffect } from 'react'

function App() {
  const [message, setMessage] = useState('')
  const [messages, setMessages] = useState<
    { role: 'user' | 'assistant'; text: string; isNew: boolean }[]>([])
  // messages 배열에 role과 text를 가진 객체들이 들어감

  const [conversationId, setConversationId] = useState<string | null>(
    localStorage.getItem('conversationId')
  )

  // 새 메지시에 따라 자동 스크롤 되기 위함
  const chatMessagesRef = useRef<HTMLElement | null>(null)

  // 챗봇이 메시지 작성중임을 표시하기 위함
  const [isLoading, setIsLoading] = useState(false)

  // 텍스트가 길어짐에 따라 텍스트칸 높이가 자동으로 조절되기 위함
  const chatInputRef = useRef<HTMLTextAreaElement | null>(null)

  // messages가 바뀔때마다 컨텐츠 최대 높이만큼 스크롤
  useEffect(() => {
    chatMessagesRef.current?.scrollTo({
      top: chatMessagesRef.current.scrollHeight,
      behavior: 'smooth'
    })
  }, [messages])

  // 기존 채팅 기록을 화면에 표시
  useEffect(() => {
    console.log('conversationId:', conversationId)

    if (conversationId === null) {
      return
    }

    async function loadMessages() {
      try {
        const response = await fetch(
          `http://localhost:8000/conversations/${conversationId}/messages`
        )

        if (!response.ok) {
          throw new Error('채팅 기록 조회 실패')
        }

        const data: {
          role: 'user' | 'assistant'
          content: string
        }[] = await response.json()

        setMessages(
          data.map(record => ({
            role: record.role,
            text: record.content,
            isNew: false
          }))
        )

      } catch (error) {
        console.error(error)
      }
    }

    loadMessages()
  }, [conversationId])

  // 메시지 전송 함수
  const sendMessage = async () => {
    if (message.trim() !== '') {
      const currentMessage = message.trim()

      setMessages([
        ...messages,
        { role: 'user', text: currentMessage, isNew: true }
      ])

      setMessage('')

      // 1. fastapi에 요청을 보냄 
      setIsLoading(true)

      try {
        const response = await fetch('http://localhost:8000/chat', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            message: currentMessage,
            conversation_id: conversationId
          })
        })

        // 2. fastapi가 보내준 응답을 받음
        if (!response.ok) {
          throw new Error('서버 응답 오류')
        }
        const data = await response.json()
        console.log(data)

        setConversationId(data.conversation_id)
        // React의 상태 업데이트는 다음 렌더링에 반영되기 때문에, 바로 다음 줄에서 conversationId를 읽으면 이전 값일 수 있음
        localStorage.setItem('conversationId', data.conversation_id)

        setMessages(prevMessages => [
          ...prevMessages,
          { role: 'assistant', text: data.answer, isNew: true }
        ])

      } catch (error) {
        console.error(error)

        setMessages(prevMessages => [
          ...prevMessages,
          {
            role: 'assistant',
            text: '서버와 통신하는 데 문제가 생겼어. 잠시 후 다시 시도해 줘!',
            isNew: true
          }
        ])
      } finally {
        setIsLoading(false)

      }
    }
  }

  return (
    <main className="chat-container">
      <header className="chat-header">
        <h1>l2d-mate</h1>
      </header>

      <div className="main-content">
        <section className="character-area">
          캐릭터가 표시될 영역
        </section>

        <div className="chat-area">
          <section className="chat-messages" ref={chatMessagesRef}>
            <div className="message user-message">
              안녕! 반가워 🦈
            </div>

            <div className="message">
              오늘은 뭘 해볼까?
            </div>

            {/* user 채팅인지 assistant 채팅인지에 따라 구별하여 출력 */}
            {messages.map((msg, index) => (
              <div
                /* msg.role === 'user'가 참이면 user-message를 적용 */
                className={`message ${msg.role === 'user' ? 'user-message' : ''} ${msg.isNew ? 'new-message' : ''}`}
                key={index}
              >
                {msg.text}
              </div>
            ))}

            {isLoading && (
              <div>답변 작성 중...</div>
            )}
          </section>

          <footer className="chat-input-area">
            <textarea
              placeholder="메시지를 입력하세요..."
              value={message}
              onChange={(event) => {
                setMessage(event.target.value)
              
                const textarea = chatInputRef.current

                if (textarea) {
                  textarea.style.height = 'auto'
                  textarea.style.height = `${textarea.scrollHeight}px`
                }
              }}
              onKeyDown={(event) =>  {
                if (event.key === 'Enter' && !event.shiftKey) {
                  // enter만 눌렀을때는 줄바꿈이 아니라 전송만 되게
                  event.preventDefault()
                  sendMessage()
                }
              }}
              ref={chatInputRef}
            />
            <button
              onClick={sendMessage}
              disabled={isLoading || message.trim() === ''}
            >
              전송
            </button>
          </footer>
        </div>

      </div>

    </main>
  )
}

export default App