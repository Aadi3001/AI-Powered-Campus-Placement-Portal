import { Routes, Route, Link } from 'react-router-dom'
import { useAuth } from './AuthContext.jsx'
import ProtectedRoute from './components/ProtectedRoute.jsx'
import Home from './pages/Home.jsx'
import Login from './pages/Login.jsx'
import Register from './pages/Register.jsx'
import Jobs from './pages/student/Jobs.jsx'
import Applications from './pages/student/Applications.jsx'
import Profile from './pages/student/Profile.jsx'
import MyJobs from './pages/recruiter/MyJobs.jsx'
import Applicants from './pages/recruiter/Applicants.jsx'
import RecruiterProfile from './pages/recruiter/Profile.jsx'
import NewJob from './pages/recruiter/NewJob.jsx'
import TpoDashboard from './pages/tpo/Dashboard.jsx'
import NotificationBell from './components/NotificationBell.jsx'
import Notifications from './pages/Notifications.jsx'
import StudentInterviews from './pages/student/Interviews.jsx'
import TpoRecruiters from './pages/tpo/Recruiters.jsx'
import TpoJobs from './pages/tpo/Jobs.jsx'
import TpoStudents from './pages/tpo/Students.jsx'


export default function App() {
  const { user, loading, logout } = useAuth()

  if (loading) return null

  return (
    <>
      <nav className="navbar navbar-dark bg-dark px-3">
        <div className="d-flex align-items-center gap-3">
          <Link className="navbar-brand" to="/">Placement Portal</Link>
          {user?.role === 'STUDENT' && (
            <>
              <Link className="text-light text-decoration-none" to="/student/jobs">Jobs</Link>
              <Link className="text-light text-decoration-none" to="/student/applications">
                My applications
              </Link>
              <Link className="text-light text-decoration-none" to="/student/profile">Profile</Link>
              <Link className="text-light text-decoration-none" to="/student/interviews">Interviews</Link>
            </>
          )}
          {user?.role === 'RECRUITER' && (
            <>
              <Link className="text-light text-decoration-none" to="/recruiter/jobs">My jobs</Link>
              <Link className="text-light text-decoration-none" to="/recruiter/profile">Profile</Link>
            </>
          )}
          {(user?.role === 'TPO' || user?.role === 'ADMIN') && (
            <>
              <Link className="text-light text-decoration-none" to="/tpo/dashboard">Dashboard</Link>
              <Link className="text-light text-decoration-none" to="/tpo/recruiters">Recruiters</Link>
              <Link className="text-light text-decoration-none" to="/tpo/jobs">Jobs</Link>
              <Link className="text-light text-decoration-none" to="/tpo/students">Students</Link>
            </>
          )}
        </div>
        {user ? (
          <div className="d-flex align-items-center gap-3">
            <NotificationBell />
            <span className="text-light">{user.username} ({user.role})</span>
            <button className="btn btn-outline-light btn-sm" onClick={logout}>
              Logout
            </button>
          </div>
        ) : (
          <div className="d-flex gap-2">
            <Link className="btn btn-outline-light btn-sm" to="/login">Login</Link>
            <Link className="btn btn-light btn-sm" to="/register">Register</Link>
          </div>
        )}
      </nav>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route
          path="/student/jobs"
          element={
            <ProtectedRoute roles={['STUDENT']}>
              <Jobs />
            </ProtectedRoute>
          }
        />
        <Route
          path="/student/applications"
          element={
            <ProtectedRoute roles={['STUDENT']}>
              <Applications />
            </ProtectedRoute>
          }
        />
        <Route
          path="/student/profile"
          element={
            <ProtectedRoute roles={['STUDENT']}>
              <Profile />
            </ProtectedRoute>
          }
        />
        <Route
          path="/student/interviews"
          element={
            <ProtectedRoute roles={['STUDENT']}>
              <StudentInterviews />
            </ProtectedRoute>
          }
        />
        <Route
          path="/recruiter/jobs"
          element={
            <ProtectedRoute roles={['RECRUITER']}>
              <MyJobs />
            </ProtectedRoute>
          }
        />
        <Route
          path="/recruiter/jobs/:jobId/applicants"
          element={
            <ProtectedRoute roles={['RECRUITER']}>
              <Applicants />
            </ProtectedRoute>
          }
        />
        <Route
          path="/recruiter/profile"
          element={
            <ProtectedRoute roles={['RECRUITER']}>
              <RecruiterProfile />
            </ProtectedRoute>
          }
        />
        <Route
          path="/recruiter/jobs/new"
          element={
            <ProtectedRoute roles={['RECRUITER']}>
              <NewJob />
            </ProtectedRoute>
          }
        />
        <Route
          path="/tpo/dashboard"
          element={
            <ProtectedRoute roles={['TPO', 'ADMIN']}>
              <TpoDashboard />
            </ProtectedRoute>
          }
        />
        <Route
          path="/tpo/recruiters"
          element={
            <ProtectedRoute roles={['TPO', 'ADMIN']}>
              <TpoRecruiters />
            </ProtectedRoute>
          }
        />
        <Route
          path="/tpo/jobs"
          element={
            <ProtectedRoute roles={['TPO', 'ADMIN']}>
              <TpoJobs />
            </ProtectedRoute>
          }
        />
        <Route
          path="/tpo/students"
          element={
            <ProtectedRoute roles={['TPO', 'ADMIN']}>
              <TpoStudents />
            </ProtectedRoute>
          }
        />
        <Route
          path="/notifications"
          element={
            <ProtectedRoute>
              <Notifications />
            </ProtectedRoute>
          }
        />
      </Routes>
    </>
  )
}