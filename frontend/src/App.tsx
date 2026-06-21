import { Routes, Route, Link } from 'react-router-dom'
import './App.css'
import Home from '@/pages/Home'
import SignIn from '@/pages/SignIn'
import SignUp from '@/pages/SignUp'

function App() {
  return (
    <div>
      <nav className="p-4 border-b">
        <Link to="/" className="mr-4 text-indigo-600">Home</Link>
        <Link to="/signin" className="mr-4">Sign in</Link>
        <Link to="/signup">Sign up</Link>
      </nav>

      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/signin" element={<SignIn />} />
        <Route path="/signup" element={<SignUp />} />
      </Routes>
    </div>
  )
}

export default App
