import { Navigate, Route, Routes } from 'react-router-dom';
import Layout from './components/Layout';
import ProtectedRoute from './components/ProtectedRoute';
import AuthPage from './pages/AuthPage';
import LobbyPage from './pages/LobbyPage';
import QuestionsPage from './pages/QuestionsPage';
import BattlePage from './pages/BattlePage';
import LeaderboardPage from './pages/LeaderboardPage';
import { useAuth } from './context/AuthContext';

function Home() { const { user } = useAuth(); return <Navigate to={user ? '/lobby' : '/login'} replace />; }
export default function App() {
  return <Routes><Route element={<Layout />}><Route path="/" element={<Home />} /><Route path="/login" element={<AuthPage />} /><Route path="/signup" element={<AuthPage mode="signup" />} /><Route path="/leaderboard" element={<LeaderboardPage />} /><Route element={<ProtectedRoute />}><Route path="/lobby" element={<LobbyPage />} /><Route path="/questions" element={<QuestionsPage />} /><Route path="/battle/:id" element={<BattlePage />} /></Route><Route path="*" element={<Home />} /></Route></Routes>;
}
