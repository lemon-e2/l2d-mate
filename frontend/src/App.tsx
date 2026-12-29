import './App.css'
import { useState, useRef, useEffect } from 'react'

function App() {
  const [message, setMessage] = useState('')
  const [messages, setMessages] = useState<
    { role: 'user' | 'assistant'; text: string }[]>([])  
    // messages 배열에 role과 text를 가진 객체들이 들어감

  const [conversationId, setConversationId] = useState<string | null>(null)
  
  const chatMessagesRef = useRef<HTMLElement | null>(null)

  useEffect(() => {
    chatMessagesRef.current?.scrollTo({
      top: chatMessagesRef.current.scrollHeight,
      behavior: 'smooth'
    })
  }, [messages])

  return (
    <main className="chat-container">
      <header className="chat-header">
        <h1>l2d-mate</h1>
      </header>

      <section className="character-area">
        캐릭터가 표시될 영역
      </section>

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
            className={`message ${msg.role === 'user' ? 'user-message' : ''}`} /* msg.role === 'user'가 참이면 user-message를 적용 */
            key={index}
          >
            {msg.text}
          </div>
        ))}
      </section>

      <footer className="chat-input-area">
        <input
          type="text"
          placeholder="메시지를 입력하세요..."
          value={message}
          onChange={(event) => setMessage(event.target.value)} /* onChange에 등록한 함수는 입력값이 변경되는 이벤트가 발생할 때 실행 */
        />
        <button
          onClick={async () => {
            if (message.trim() !== '') {
              const currentMessage = message.trim()

              setMessages([
                ...messages,
                {role: 'user', text: currentMessage}
              ])

              setMessage('')

              // fastapi에 요청을 보냄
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
              
              // fastapi가 보내준 응답을 받음
              const data = await response.json()
              console.log(data)

              setConversationId(data.conversation_id)

              setMessages(prevMessages => [
                ...prevMessages,
                {role: 'assistant', text: data.answer}
              ])
            }
          }}
        >
          전송
        </button>
      </footer>
    </main>
  )
}

export default App