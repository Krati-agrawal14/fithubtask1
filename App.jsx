import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import Navbar from './components/Navbar';
import LandingPage from './pages/LandingPage';
import LoginPage from './pages/LoginPage';
import SignupPage from './pages/SignupPage';
import FeedPage from './pages/FeedPage';
import PlanDetailsPage from './pages/PlanDetailsPage';
import TrainerDashboard from './pages/TrainerDashboard';
import TrainersPage from './pages/TrainersPage';
import Chatbot from './pages/Chatbot';

const PrivateRoute = ({ children }) => {
  const { user, loading } = useAuth();
  
  if (loading) {
    return <div style={{ textAlign: 'center', padding: '4rem', color: '#e0e0e0' }}>Loading...</div>;
  }
  
  return user ? children : <Navigate to="/login" />;
};

const TrainerRoute = ({ children }) => {
  const { user, loading } = useAuth();
  
  if (loading) {
    return <div style={{ textAlign: 'center', padding: '4rem', color: '#e0e0e0' }}>Loading...</div>;
  }
  
  return user?.is_trainer ? children : <Navigate to="/feed" />;
};

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <div style={{ minHeight: '100vh', backgroundColor: '#0f0f1e' }}>
          <Navbar />
          <Routes>
            <Route path="/" element={<LandingPage />} />
            <Route path="/login" element={<LoginPage />} />
            <Route path="/signup" element={<SignupPage />} />
            <Route path="/chatbot" element={<Chatbot />} />
            <Route path="/plans/:id" element={<PlanDetailsPage />} />
            <Route
              path="/feed"
              element={
                <PrivateRoute>
                  <FeedPage />
                </PrivateRoute>
              }
            />
            <Route
              path="/trainers"
              element={
                <PrivateRoute>
                  <TrainersPage />
                </PrivateRoute>
              }
            />
            <Route
              path="/trainer/dashboard"
              element={
                <TrainerRoute>
                  <TrainerDashboard />
                </TrainerRoute>
              }
            />
          </Routes>
        </div>
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;