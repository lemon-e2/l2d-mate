import './App.css'

function App() {
  return (
    <main className="chat-container">
      <header className="chat-header">
        <h1>l2d-mate 🦈</h1>
      </header>

      <section className="character-area">
        캐릭터가 표시될 영역
      </section>

      <section className="chat-messages">
        <div className="message user-message">
          안녕! 반가워 🦈
        </div>

        <div className="message">
          오늘은 뭘 해볼까?
        </div>
      </section>

      <footer className="chat-input-area">
        메시지 입력 영역
      </footer>
    </main>
  )
}

export default App