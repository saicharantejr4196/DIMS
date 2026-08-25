/**
 * Department Digital Twin - Frontend Application
 * Vaagdevi College of Engineering - CSE (AI & ML)
 */

const defaultWebUser = {
  id: 1,
  full_name: 'Dr. Thanveer Jahan',
  email: 'thanveerjhan@college.com',
  role: 'HOD',
  department: 'CSE (AI & ML)'
};

// Web Application State Management
const state = {
  token: localStorage.getItem('token') || 'demo-auth-token-2026',
  user: JSON.parse(localStorage.getItem('user') || 'null') || defaultWebUser,
  currentRoute: 'command-center',
  dashboardData: null,
  studentsData: [],
  selectedStudent: null,
  facultyData: [],
  infraData: null,
  selectedRoom: null,
  alertsData: [],
  insightsData: [],
  profileData: null,
  chatHistory: [],
  chatLoading: false,
  reportData: null,
  activeFilter: 'all',
  searchQuery: '',
  activeTab: 'overview',
  showHealthModal: false,
  showEditProfileModal: false,
  notificationCount: 7
};

function switchRole(role) {
  const users = {
    HOD: { id: 1, full_name: 'Dr. Thanveer Jahan', email: 'thanveerjhan@college.com', role: 'HOD', department: 'CSE (AI & ML)' },
    FACULTY: { id: 2, full_name: 'Dr. P. Ramesh Kumar', email: 'faculty@college.demo', role: 'FACULTY', department: 'CSE (AI & ML)' },
    STUDENT: { id: 3, full_name: 'Rahul Sharma', email: 'student@college.demo', role: 'STUDENT', department: 'CSE (AI & ML)' },
    MANAGEMENT: { id: 4, full_name: 'Academic Management', email: 'management@college.demo', role: 'MANAGEMENT', department: 'College Administration' }
  };
  state.user = users[role] || users.HOD;
  localStorage.setItem('user', JSON.stringify(state.user));
  if (role === 'STUDENT') state.currentRoute = 'my-profile';
  else if (role === 'FACULTY') state.currentRoute = 'faculty';
  else state.currentRoute = 'command-center';
  renderApp();
}

// API Base URL — configure BACKEND_URL for Vercel deployment
// When hosted on Vercel (static), API calls go to a separate backend deployment
// Replace 'YOUR_BACKEND_URL' below with your Railway/Render backend URL after deploying
const BACKEND_URL = ''; // e.g. 'https://dims-backend.railway.app'

const API_BASE = BACKEND_URL
  ? BACKEND_URL
  : (window.location.protocol === 'file:' || !window.location.origin || window.location.origin === 'null')
    ? 'http://127.0.0.1:8000'
    : window.location.origin;


// Helper: API Fetch with Auth Header
async function api(endpoint, options = {}) {
  const headers = {
    'Content-Type': 'application/json',
    ...(state.token ? { 'Authorization': `Bearer ${state.token}` } : {}),
    ...(options.headers || {})
  };

  try {
    const res = await fetch(`${API_BASE}${endpoint}`, { ...options, headers });
    if (res.status === 401) {
      logout();
      return null;
    }
    if (res.status === 403) {
      alert('Access Denied: You do not have permission to perform this action.');
      return null;
    }
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'API request failed');
    return data;
  } catch (err) {
    console.error(`API error on ${endpoint}:`, err);
    throw err;
  }
}

// Authentication Actions
async function login(email, password) {
  try {
    const res = await fetch(`${API_BASE}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Login failed');

    state.token = data.access_token;
    state.user = data.user;
    localStorage.setItem('token', data.access_token);
    localStorage.setItem('user', JSON.stringify(data.user));

    // Route based on role
    if (state.user.role === 'STUDENT') {
      state.currentRoute = 'my-profile';
    } else if (state.user.role === 'FACULTY') {
      state.currentRoute = 'faculty';
    } else {
      state.currentRoute = 'command-center';
    }

    renderApp();
  } catch (err) {
    alert(err.message || 'Invalid credentials');
  }
}

function logout() {
  state.token = null;
  state.user = null;
  localStorage.removeItem('token');
  localStorage.removeItem('user');
  state.currentRoute = 'login';
  renderApp();
}

function setRoute(route) {
  state.currentRoute = route;
  state.selectedStudent = null;
  state.selectedRoom = null;
  renderApp();
}

// ==========================================
// RENDER HELPERS & VIEWS
// ==========================================

function renderApp() {
  const appEl = document.getElementById('app');
  if (!state.token || !state.user) {
    appEl.innerHTML = renderLogin();
    lucide.createIcons();
    return;
  }

  appEl.innerHTML = `
    <div style="display: flex; flex-direction: column; min-height: 100vh;">
      ${renderHeader()}
      <div style="display: flex; flex: 1;">
        ${renderSidebar()}
        <main style="flex: 1; padding: 1.5rem; max-width: 1600px; margin: 0 auto; width: 100%; overflow-y: auto;">
          ${renderCurrentRoute()}
        </main>
      </div>
    </div>
    ${state.showHealthModal ? renderHealthModal() : ''}
    ${state.showEditProfileModal ? renderEditProfileModal() : ''}
  `;

  lucide.createIcons();
  initRouteCharts();
}

// ------------------------------------------
// 1. HEADER
// ------------------------------------------
function renderHeader() {
  return `
    <header style="background: var(--bg-header); border-bottom: 1px solid var(--border-color); padding: 0.75rem 1.5rem; display: flex; justify-content: space-between; align-items: center; position: sticky; top: 0; z-index: 40; box-shadow: 0 4px 20px rgba(0,0,0,0.3);">
      <!-- Top Left Logo & Title -->
      <div style="display: flex; align-items: center; gap: 1.25rem;">
        <div style="display: flex; align-items: center; gap: 0.85rem; cursor: pointer;" onclick="setRoute('command-center')">
          <img src="college-logo.png" alt="Vaagdevi Colleges Logo" style="width: 48px; height: 48px; object-fit: contain; filter: drop-shadow(0 2px 8px rgba(37,99,235,0.35));" onerror="this.src='/college-logo.png'">
          <div>
            <div style="font-weight: 800; font-size: 1.05rem; letter-spacing: -0.02em; color: #f8fafc; display: flex; align-items: center; gap: 0.5rem;">
              VAAGDEVI <span style="font-size: 0.72rem; font-weight: 700; padding: 2px 8px; border-radius: 4px; background: rgba(59, 130, 246, 0.2); color: #60a5fa; border: 1px solid rgba(59, 130, 246, 0.3);">CSE (AI & ML)</span>
            </div>
            <div style="font-size: 0.75rem; color: #94a3b8; font-weight: 500;">Department Digital Twin Web Portal • <span style="color: #60a5fa;">AY 2026–27</span></div>
          </div>
        </div>

        <div style="display: flex; align-items: center; gap: 0.5rem; background: rgba(16, 185, 129, 0.1); border: 1px solid rgba(16, 185, 129, 0.25); padding: 0.25rem 0.65rem; border-radius: 20px;">
          <span style="width: 7px; height: 7px; border-radius: 50%; background: #10b981; display: inline-block;" class="animate-pulse"></span>
          <span style="font-size: 0.72rem; font-weight: 600; color: #34d399;">Live Telemetry Active</span>
        </div>
      </div>

      <!-- Header Controls & User Info -->
      <div style="display: flex; align-items: center; gap: 0.85rem;">
        <!-- Role Switcher for Web Application -->
        <div style="display: flex; align-items: center; gap: 0.4rem; background: #1e293b; padding: 0.25rem 0.6rem; border-radius: 8px; border: 1px solid #334155;">
          <label style="font-size: 0.7rem; color: #94a3b8; font-weight: 600;">Role:</label>
          <select onchange="switchRole(this.value)" style="background: transparent; color: #60a5fa; border: none; font-size: 0.75rem; font-weight: 700; cursor: pointer; outline: none;">
            <option value="HOD" ${state.user.role === 'HOD' ? 'selected' : ''} style="background: #0f172a; color: white;">👑 HOD View</option>
            <option value="FACULTY" ${state.user.role === 'FACULTY' ? 'selected' : ''} style="background: #0f172a; color: white;">👨‍🏫 Faculty View</option>
            <option value="STUDENT" ${state.user.role === 'STUDENT' ? 'selected' : ''} style="background: #0f172a; color: white;">🎓 Student View</option>
            <option value="MANAGEMENT" ${state.user.role === 'MANAGEMENT' ? 'selected' : ''} style="background: #0f172a; color: white;">🏛️ Management View</option>
          </select>
        </div>

        <button onclick="setRoute('alerts')" class="btn btn-secondary" style="position: relative; padding: 0.5rem 0.75rem; border-radius: 8px;" title="Active Alerts">
          <i data-lucide="bell" style="width: 18px; height: 18px;"></i>
          <span style="position: absolute; top: -4px; right: -4px; background: #ef4444; color: white; font-size: 0.65rem; font-weight: 700; width: 18px; height: 18px; border-radius: 50%; display: flex; align-items: center; justify-content: center;">7</span>
        </button>

        <div style="display: flex; align-items: center; gap: 0.75rem; background: #1e293b; padding: 0.35rem 0.75rem; border-radius: 30px; border: 1px solid #334155;">
          <div style="width: 32px; height: 32px; border-radius: 50%; background: #3b82f6; display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 0.85rem; color: white;">
            ${state.user.full_name ? state.user.full_name.charAt(0) : 'U'}
          </div>
          <div style="line-height: 1.2;">
            <div style="font-weight: 600; font-size: 0.825rem;">${state.user.full_name}</div>
            <div style="font-size: 0.7rem; color: #60a5fa; font-weight: 600;">${state.user.role}</div>
          </div>
          <button onclick="logout()" title="Logout" style="background: none; border: none; color: #94a3b8; cursor: pointer; padding: 4px; margin-left: 4px;" onmouseover="this.style.color='#f87171'" onmouseout="this.style.color='#94a3b8'">
            <i data-lucide="log-out" style="width: 16px; height: 16px;"></i>
          </button>
        </div>
      </div>
    </header>
  `;
}

// ------------------------------------------
// 2. SIDEBAR
// ------------------------------------------
function renderSidebar() {
  const role = state.user.role;
  let links = [];

  if (role === 'HOD') {
    links = [
      { id: 'command-center', label: 'Command Center', icon: 'layout-dashboard' },
      { id: 'digital-twin', label: 'Digital Twin', icon: 'box' },
      { id: 'students', label: 'Students Intelligence', icon: 'users' },
      { id: 'faculty', label: 'Faculty Analytics', icon: 'graduation-cap' },
      { id: 'infrastructure', label: 'Infrastructure', icon: 'server' },
      { id: 'ai-insights', label: 'AI Insights', icon: 'sparkles' },
      { id: 'twin-ai', label: 'TwinAI Assistant', icon: 'bot' },
      { id: 'reports', label: 'Reports', icon: 'file-text' },
      { id: 'my-profile', label: 'My Profile', icon: 'user' }
    ];
  } else if (role === 'FACULTY') {
    links = [
      { id: 'faculty', label: 'Dashboard & Workload', icon: 'layout-dashboard' },
      { id: 'students', label: 'My Students', icon: 'users' },
      { id: 'digital-twin', label: 'Labs & Infrastructure', icon: 'box' },
      { id: 'ai-insights', label: 'AI Insights', icon: 'sparkles' },
      { id: 'twin-ai', label: 'TwinAI Assistant', icon: 'bot' },
      { id: 'my-profile', label: 'My Profile', icon: 'user' }
    ];
  } else if (role === 'STUDENT') {
    links = [
      { id: 'my-profile', label: 'My Profile', icon: 'user' },
      { id: 'digital-twin', label: 'Department Twin', icon: 'box' },
      { id: 'twin-ai', label: 'TwinAI Assistant', icon: 'bot' }
    ];
  } else {
    // Management / Admin
    links = [
      { id: 'command-center', label: 'Command Center', icon: 'layout-dashboard' },
      { id: 'digital-twin', label: 'Digital Twin', icon: 'box' },
      { id: 'students', label: 'Students', icon: 'users' },
      { id: 'faculty', label: 'Faculty', icon: 'graduation-cap' },
      { id: 'infrastructure', label: 'Infrastructure', icon: 'server' },
      { id: 'reports', label: 'Reports', icon: 'file-text' },
      { id: 'twin-ai', label: 'TwinAI Assistant', icon: 'bot' }
    ];
  }

  return `
    <aside style="width: 260px; background: var(--bg-sidebar); border-right: 1px solid var(--border-color); padding: 1.25rem 0.75rem; display: flex; flex-direction: column; gap: 0.35rem;">
      <div style="font-size: 0.68rem; font-weight: 700; text-transform: uppercase; color: var(--text-muted); padding: 0.5rem 0.75rem; letter-spacing: 0.05em;">
        Navigation
      </div>
      ${links.map(l => `
        <button onclick="setRoute('${l.id}')" style="display: flex; align-items: center; gap: 0.75rem; padding: 0.7rem 0.85rem; border-radius: 8px; border: 1px solid ${state.currentRoute === l.id ? 'rgba(59, 130, 246, 0.4)' : 'transparent'}; background: ${state.currentRoute === l.id ? 'rgba(37, 99, 235, 0.15)' : 'transparent'}; color: ${state.currentRoute === l.id ? '#60a5fa' : '#94a3b8'}; font-weight: 600; font-size: 0.875rem; cursor: pointer; text-align: left; transition: all 0.15s;" onmouseover="if(state.currentRoute !== '${l.id}') { this.style.background='#1e293b'; this.style.color='#f8fafc'; }" onmouseout="if(state.currentRoute !== '${l.id}') { this.style.background='transparent'; this.style.color='#94a3b8'; }">
          <i data-lucide="${l.icon}" style="width: 18px; height: 18px; color: ${state.currentRoute === l.id ? '#3b82f6' : '#64748b'};"></i>
          <span>${l.label}</span>
        </button>
      `).join('')}

      <div style="margin-top: auto; padding: 1rem 0.75rem; background: rgba(30, 41, 59, 0.5); border-radius: 12px; border: 1px solid rgba(255,255,255,0.05);">
        <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.5rem;">
          <span style="width: 8px; height: 8px; border-radius: 50%; background: #10b981; display: inline-block;"></span>
          <span style="font-size: 0.75rem; font-weight: 600; color: #e2e8f0;">Digital Twin Sync</span>
        </div>
        <div style="font-size: 0.7rem; color: #94a3b8; line-height: 1.4;">Live telemetry active for Block A, 5 Labs, 18 Classrooms.</div>
      </div>
    </aside>
  `;
}

// ------------------------------------------
// 3. ROUTE DISPATCHER
// ------------------------------------------
function renderCurrentRoute() {
  switch (state.currentRoute) {
    case 'command-center': return renderCommandCenter();
    case 'digital-twin': return renderDigitalTwin();
    case 'students': return state.selectedStudent ? renderStudentDetail() : renderStudentIntelligence();
    case 'faculty': return renderFacultyAnalytics();
    case 'infrastructure': return renderInfrastructure();
    case 'ai-insights': return renderAIInsights();
    case 'twin-ai': return renderTwinAI();
    case 'reports': return renderReports();
    case 'alerts': return renderAlerts();
    case 'my-profile': return renderMyProfile();
    default: return renderCommandCenter();
  }
}

// ------------------------------------------
// 4. LOGIN PAGE WITH 1-CLICK DEMO BUTTONS
// ------------------------------------------
function renderLogin() {
  return `
    <div style="min-height: 100vh; display: flex; align-items: center; justify-content: center; background: radial-gradient(circle at top, #1e293b 0%, #0b0f19 70%); padding: 1.5rem; position: relative;">
      <!-- Top Left College Logo Branding -->
      <div style="position: absolute; top: 1.5rem; left: 1.5rem; display: flex; align-items: center; gap: 0.85rem;">
        <img src="college-logo.png" alt="Vaagdevi Colleges Logo" style="width: 52px; height: 52px; object-fit: contain; filter: drop-shadow(0 4px 12px rgba(0,0,0,0.5));" onerror="this.src='/college-logo.png'">
        <div>
          <div style="font-weight: 800; font-size: 1.05rem; color: #f8fafc; letter-spacing: -0.01em;">VAAGDEVI COLLEGES</div>
          <div style="font-size: 0.72rem; color: #94a3b8; font-weight: 500;">Viswambhara Educational Society</div>
        </div>
      </div>

      <div class="glass-panel" style="width: 100%; max-width: 460px; padding: 2.5rem 2rem; border-radius: 20px;">
        <div style="text-align: center; margin-bottom: 2rem;">
          <img src="college-logo.png" alt="Vaagdevi College Emblem" style="width: 84px; height: 84px; object-fit: contain; margin: 0 auto 1rem; display: block; filter: drop-shadow(0 4px 16px rgba(37,99,235,0.4));" onerror="this.src='/college-logo.png'">
          <h1 style="font-size: 1.5rem; font-weight: 800; color: #ffffff; letter-spacing: -0.02em;">VAAGDEVI COLLEGE</h1>
          <div style="font-size: 0.85rem; font-weight: 700; color: #60a5fa; text-transform: uppercase; letter-spacing: 0.05em; margin-top: 2px;">CSE (AI & ML) Digital Twin</div>
          <p style="font-size: 0.8rem; color: #94a3b8; margin-top: 0.5rem;">See Your Department. Understand Health. Predict Future.</p>
        </div>

        <form onsubmit="event.preventDefault(); login(document.getElementById('email').value, document.getElementById('password').value);" style="display: flex; flex-direction: column; gap: 1rem;">
          <div>
            <label style="display: block; font-size: 0.8rem; font-weight: 600; color: #cbd5e1; margin-bottom: 0.4rem;">Email / User ID</label>
            <input id="email" type="email" required placeholder="hod@college.demo" value="hod@college.demo" style="width: 100%; background: #0f172a; border: 1px solid #334155; padding: 0.75rem 1rem; border-radius: 8px; color: white; font-size: 0.9rem;" />
          </div>
          <div>
            <label style="display: block; font-size: 0.8rem; font-weight: 600; color: #cbd5e1; margin-bottom: 0.4rem;">Password</label>
            <input id="password" type="password" required placeholder="••••••••" value="Demo@123" style="width: 100%; background: #0f172a; border: 1px solid #334155; padding: 0.75rem 1rem; border-radius: 8px; color: white; font-size: 0.9rem;" />
          </div>
          <button type="submit" class="btn btn-primary" style="width: 100%; padding: 0.8rem; margin-top: 0.5rem; font-size: 0.95rem;">
            Sign In to Digital Twin
          </button>
        </form>

        <div style="margin-top: 2rem; border-top: 1px solid #1e293b; padding-top: 1.5rem;">
          <div style="font-size: 0.75rem; font-weight: 700; color: #64748b; text-transform: uppercase; letter-spacing: 0.05em; text-align: center; margin-bottom: 0.75rem;">
            Quick Demo Accounts (1-Click Login)
          </div>
          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem;">
            <button onclick="login('hod@college.demo', 'Demo@123')" class="btn btn-secondary" style="font-size: 0.75rem; padding: 0.5rem; border-color: rgba(59, 130, 246, 0.4);">
              👑 HOD Login
            </button>
            <button onclick="login('faculty@college.demo', 'Demo@123')" class="btn btn-secondary" style="font-size: 0.75rem; padding: 0.5rem;">
              👨‍🏫 Faculty Login
            </button>
            <button onclick="login('student@college.demo', 'Demo@123')" class="btn btn-secondary" style="font-size: 0.75rem; padding: 0.5rem;">
              🎓 Rahul (Student)
            </button>
            <button onclick="login('management@college.demo', 'Demo@123')" class="btn btn-secondary" style="font-size: 0.75rem; padding: 0.5rem;">
              🏛️ Management
            </button>
          </div>
        </div>
      </div>
    </div>
  `;
}

// ------------------------------------------
// 5. HOD COMMAND CENTER
// ------------------------------------------
function renderCommandCenter() {
  if (!state.dashboardData) {
    loadDashboardData();
    return `<div style="padding: 3rem; text-align: center; color: #94a3b8;"><i data-lucide="loader-2" class="animate-spin" style="width: 36px; height: 36px; margin: 0 auto 1rem; color: #3b82f6;"></i>Loading Department Command Center...</div>`;
  }

  const d = state.dashboardData;
  const health = d.health;

  return `
    <div style="display: flex; flex-direction: column; gap: 1.5rem;">
      <!-- Title & Live Bar -->
      <div style="display: flex; justify-content: space-between; align-items: flex-end;">
        <div>
          <h1 style="font-size: 1.75rem; font-weight: 800; color: #f8fafc; letter-spacing: -0.02em;">Department Command Center</h1>
          <p style="color: #94a3b8; font-size: 0.875rem; margin-top: 2px;">Comprehensive operational, academic, and AI diagnostic telemetry.</p>
        </div>
        <button onclick="state.showHealthModal = true; renderApp();" class="btn btn-secondary" style="gap: 0.5rem;">
          <i data-lucide="help-circle" style="width: 16px; height: 16px; color: #60a5fa;"></i>
          How is Health Calculated?
        </button>
      </div>

      <!-- Top KPI Row (8 Metric Cards) -->
      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 1rem;">
        <!-- Health Score Primary Card -->
        <div class="card" style="background: linear-gradient(135deg, #1e293b, #0f172a); border-color: rgba(59, 130, 246, 0.4); grid-column: span 2;">
          <div style="display: flex; justify-content: space-between; align-items: flex-start;">
            <div>
              <div style="font-size: 0.75rem; font-weight: 700; text-transform: uppercase; color: #94a3b8; letter-spacing: 0.05em;">Department Health</div>
              <div style="font-size: 2.25rem; font-weight: 800; color: #38bdf8; margin: 0.25rem 0;">${health.overall}%</div>
              <div style="display: flex; align-items: center; gap: 0.35rem; font-size: 0.75rem; color: #34d399; font-weight: 600;">
                <i data-lucide="trending-up" style="width: 14px; height: 14px;"></i> +${health.trend}% vs last month
              </div>
            </div>
            <div style="text-align: right; font-size: 0.75rem; color: #94a3b8;">
              <div>Academics: <b style="color: #f8fafc;">${health.components.academics}%</b></div>
              <div>Attendance: <b style="color: #f8fafc;">${health.components.attendance}%</b></div>
              <div>Faculty: <b style="color: #f8fafc;">${health.components.faculty}%</b></div>
              <div>Placements: <b style="color: #f8fafc;">${health.components.placements}%</b></div>
            </div>
          </div>
        </div>

        <div class="card">
          <div style="font-size: 0.75rem; font-weight: 700; text-transform: uppercase; color: #94a3b8;">Students</div>
          <div style="font-size: 1.75rem; font-weight: 800; color: #f8fafc; margin: 0.25rem 0;">${d.kpis.total_students.value}</div>
          <div style="font-size: 0.75rem; color: #34d399; font-weight: 600;">+18 Enrolled</div>
        </div>

        <div class="card">
          <div style="font-size: 0.75rem; font-weight: 700; text-transform: uppercase; color: #94a3b8;">Avg Attendance</div>
          <div style="font-size: 1.75rem; font-weight: 800; color: #f8fafc; margin: 0.25rem 0;">${d.kpis.avg_attendance.value}%</div>
          <div style="font-size: 0.75rem; color: #fbbf24; font-weight: 600;">-2.1% (Sec B Alert)</div>
        </div>

        <div class="card">
          <div style="font-size: 0.75rem; font-weight: 700; text-transform: uppercase; color: #94a3b8;">Avg CGPA</div>
          <div style="font-size: 1.75rem; font-weight: 800; color: #f8fafc; margin: 0.25rem 0;">${d.kpis.avg_cgpa.value}</div>
          <div style="font-size: 0.75rem; color: #34d399; font-weight: 600;">+0.18 Trend</div>
        </div>

        <div class="card" style="border-color: rgba(239, 68, 68, 0.3);">
          <div style="font-size: 0.75rem; font-weight: 700; text-transform: uppercase; color: #f87171;">High Risk</div>
          <div style="font-size: 1.75rem; font-weight: 800; color: #ef4444; margin: 0.25rem 0;">${d.kpis.high_risk_students.value}</div>
          <div style="font-size: 0.75rem; color: #f87171; font-weight: 600;">Require Mentoring</div>
        </div>

        <div class="card">
          <div style="font-size: 0.75rem; font-weight: 700; text-transform: uppercase; color: #94a3b8;">Placements</div>
          <div style="font-size: 1.75rem; font-weight: 800; color: #f8fafc; margin: 0.25rem 0;">${d.kpis.placement_rate.value}%</div>
          <div style="font-size: 0.75rem; color: #34d399; font-weight: 600;">+8% YoY</div>
        </div>

        <div class="card" style="border-color: rgba(245, 158, 11, 0.3);">
          <div style="font-size: 0.75rem; font-weight: 700; text-transform: uppercase; color: #fbbf24;">Infra Issues</div>
          <div style="font-size: 1.75rem; font-weight: 800; color: #f59e0b; margin: 0.25rem 0;">${d.kpis.infra_issues.value}</div>
          <div style="font-size: 0.75rem; color: #fbbf24; font-weight: 600;">AI Lab 02 Faulty</div>
        </div>
      </div>

      <!-- Middle Charts Row -->
      <div style="display: grid; grid-template-columns: 2fr 1fr; gap: 1.5rem;">
        <div class="card">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
            <h3 style="font-size: 1rem; font-weight: 700; color: #f8fafc;">Attendance & Academic Performance Trend</h3>
            <span class="badge badge-info">Live Model</span>
          </div>
          <div style="height: 240px; position: relative;">
            <canvas id="trendChart"></canvas>
          </div>
        </div>

        <div class="card">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
            <h3 style="font-size: 1rem; font-weight: 700; color: #f8fafc;">Student Risk Matrix</h3>
            <span class="badge badge-warning">642 Students</span>
          </div>
          <div style="height: 240px; position: relative;">
            <canvas id="riskDonutChart"></canvas>
          </div>
        </div>
      </div>

      <!-- Bottom Row: Critical Alerts & AI Insights -->
      <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem;">
        <!-- Critical Alerts -->
        <div class="card">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
            <div style="display: flex; align-items: center; gap: 0.5rem;">
              <i data-lucide="alert-triangle" style="width: 18px; height: 18px; color: #ef4444;"></i>
              <h3 style="font-size: 1rem; font-weight: 700; color: #f8fafc;">Critical Alerts</h3>
            </div>
            <button onclick="setRoute('alerts')" style="background: none; border: none; color: #60a5fa; font-size: 0.8rem; font-weight: 600; cursor: pointer;">View All (7)</button>
          </div>
          <div style="display: flex; flex-direction: column; gap: 0.75rem;">
            ${d.critical_alerts.map(a => `
              <div style="background: rgba(239, 68, 68, 0.08); border: 1px solid rgba(239, 68, 68, 0.2); border-radius: 8px; padding: 0.85rem;">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.25rem;">
                  <div style="font-weight: 700; font-size: 0.875rem; color: #f87171;">${a.title}</div>
                  <span class="badge badge-critical">CRITICAL</span>
                </div>
                <div style="font-size: 0.8rem; color: #cbd5e1;">${a.description}</div>
              </div>
            `).join('')}
          </div>
        </div>

        <!-- AI Insights & Recommendations -->
        <div class="card">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
            <div style="display: flex; align-items: center; gap: 0.5rem;">
              <i data-lucide="sparkles" style="width: 18px; height: 18px; color: #38bdf8;"></i>
              <h3 style="font-size: 1rem; font-weight: 700; color: #f8fafc;">TwinAI Live Diagnostics</h3>
            </div>
            <button onclick="setRoute('twin-ai')" style="background: none; border: none; color: #60a5fa; font-size: 0.8rem; font-weight: 600; cursor: pointer;">Ask TwinAI</button>
          </div>
          <div style="display: flex; flex-direction: column; gap: 0.75rem;">
            ${d.insights.slice(0, 3).map(i => `
              <div style="background: #1e293b; border: 1px solid #334155; border-radius: 8px; padding: 0.85rem;">
                <div style="font-weight: 700; font-size: 0.85rem; color: #f1f5f9; margin-bottom: 0.25rem;">${i.title}</div>
                <div style="font-size: 0.8rem; color: #94a3b8; margin-bottom: 0.5rem;">${i.description}</div>
                <div style="font-size: 0.75rem; color: #60a5fa; font-weight: 600; background: rgba(59, 130, 246, 0.1); padding: 4px 8px; border-radius: 4px;">
                  💡 Action: ${i.recommendation}
                </div>
              </div>
            `).join('')}
          </div>
        </div>
      </div>
    </div>
  `;
}

async function loadDashboardData() {
  state.dashboardData = await api('/dashboard');
  renderApp();
}

function initRouteCharts() {
  if (state.currentRoute === 'command-center' && state.dashboardData) {
    const ctx1 = document.getElementById('trendChart');
    if (ctx1) {
      new Chart(ctx1, {
        type: 'line',
        data: {
          labels: ['Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug'],
          datasets: [
            {
              label: 'Attendance %',
              data: [76, 78, 74, 80, 82, 81.8],
              borderColor: '#3b82f6',
              backgroundColor: 'rgba(59, 130, 246, 0.1)',
              fill: true,
              tension: 0.4
            },
            {
              label: 'CGPA (scaled x10)',
              data: [75, 76, 77, 78, 78.2, 78.6],
              borderColor: '#10b981',
              borderDash: [5, 5],
              fill: false,
              tension: 0.3
            }
          ]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: { legend: { labels: { color: '#94a3b8' } } },
          scales: {
            y: { min: 50, max: 100, grid: { color: '#1e293b' }, ticks: { color: '#94a3b8' } },
            x: { grid: { color: '#1e293b' }, ticks: { color: '#94a3b8' } }
          }
        }
      });
    }

    const ctx2 = document.getElementById('riskDonutChart');
    if (ctx2) {
      new Chart(ctx2, {
        type: 'doughnut',
        data: {
          labels: ['Low Risk (Safe)', 'Medium Risk', 'High Risk (Critical)'],
          datasets: [{
            data: [585, 45, 12],
            backgroundColor: ['#10b981', '#f59e0b', '#ef4444'],
            borderWidth: 0
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: { legend: { position: 'bottom', labels: { color: '#94a3b8' } } }
        }
      });
    }
  }

  if (state.currentRoute === 'digital-twin' && digitalTwinMode === '3d') {
    setTimeout(initThreeJSDigitalTwin, 50);
  }
}

function initThreeJSDigitalTwin() {
  const container = document.getElementById('threeCanvasContainer');
  if (!container || typeof THREE === 'undefined') return;

  container.innerHTML = '';
  const width = container.clientWidth || 800;
  const height = container.clientHeight || 440;

  // Scene
  threeScene = new THREE.Scene();
  threeScene.background = new THREE.Color(0x0b0f19);

  // Camera
  threeCamera = new THREE.PerspectiveCamera(45, width / height, 0.1, 1000);
  threeCamera.position.set(22, 20, 24);

  // Renderer
  threeRenderer = new THREE.WebGLRenderer({ antialias: true });
  threeRenderer.setSize(width, height);
  threeRenderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  container.appendChild(threeRenderer.domElement);

  // OrbitControls
  if (typeof THREE.OrbitControls !== 'undefined') {
    threeControls = new THREE.OrbitControls(threeCamera, threeRenderer.domElement);
    threeControls.enableDamping = true;
    threeControls.dampingFactor = 0.05;
    threeControls.maxPolarAngle = Math.PI / 2.1;
  }

  // Lights
  const ambientLight = new THREE.AmbientLight(0xffffff, 0.7);
  threeScene.add(ambientLight);

  const dirLight = new THREE.DirectionalLight(0x38bdf8, 1.2);
  dirLight.position.set(15, 25, 15);
  threeScene.add(dirLight);

  const gridHelper = new THREE.GridHelper(30, 30, 0x1e293b, 0x111827);
  gridHelper.position.y = -0.1;
  threeScene.add(gridHelper);

  // Slabs (Floor 1 & Floor 2)
  const slabGeo = new THREE.BoxGeometry(18, 0.4, 14);
  const slabMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.8 });

  const floor1 = new THREE.Mesh(slabGeo, slabMat);
  floor1.position.set(0, 0, 0);
  threeScene.add(floor1);

  const floor2 = new THREE.Mesh(slabGeo, slabMat);
  floor2.position.set(0, 5, 0);
  threeScene.add(floor2);

  // Room Cubes Definition
  const rooms = [
    // Floor 1
    { name: 'AI Lab 01', id: 1, pos: [-4.5, 1.2, -3], size: [6, 2, 4.5], color: 0x10b981, status: 'NORMAL' },
    { name: 'AI Lab 02 (Faulty)', id: 2, pos: [4.5, 1.2, -3], size: [6, 2, 4.5], color: 0xf59e0b, status: 'ATTENTION' },
    { name: 'Classroom A101', id: 101, pos: [-4.5, 1.2, 3], size: [5, 2, 4], color: 0x3b82f6, status: 'NORMAL' },
    { name: 'Classroom A102', id: 102, pos: [4.5, 1.2, 3], size: [5, 2, 4], color: 0x3b82f6, status: 'NORMAL' },
    // Floor 2
    { name: 'ML Lab', id: 3, pos: [-4.5, 6.2, -3], size: [6, 2, 4.5], color: 0x10b981, status: 'NORMAL' },
    { name: 'Data Science Lab', id: 4, pos: [4.5, 6.2, -3], size: [6, 2, 4.5], color: 0x10b981, status: 'NORMAL' },
    { name: 'Seminar Hall A305', id: 305, pos: [0, 6.2, 3], size: [12, 2, 4.5], color: 0x6366f1, status: 'NORMAL' },
  ];

  const interactiveMeshes = [];

  rooms.forEach(r => {
    const geo = new THREE.BoxGeometry(...r.size);
    const mat = new THREE.MeshStandardMaterial({
      color: r.color,
      transparent: true,
      opacity: 0.85,
      roughness: 0.3,
      metalness: 0.1
    });
    const mesh = new THREE.Mesh(geo, mat);
    mesh.position.set(...r.pos);
    mesh.userData = r;
    threeScene.add(mesh);
    interactiveMeshes.push(mesh);

    // Edges
    const wireframe = new THREE.LineSegments(
      new THREE.EdgesGeometry(geo),
      new THREE.LineBasicMaterial({ color: 0xffffff, linewidth: 1.5 })
    );
    mesh.add(wireframe);
  });

  // Raycaster for click interaction
  const raycaster = new THREE.Raycaster();
  const mouse = new THREE.Vector2();

  function onCanvasClick(event) {
    const rect = threeRenderer.domElement.getBoundingClientRect();
    mouse.x = ((event.clientX - rect.left) / rect.width) * 2 - 1;
    mouse.y = -((event.clientY - rect.top) / rect.height) * 2 + 1;

    raycaster.setFromCamera(mouse, threeCamera);
    const intersects = raycaster.intersectObjects(interactiveMeshes);

    if (intersects.length > 0) {
      const hit = intersects[0].object.userData;
      if (hit.id <= 5) {
        openRoomDetail(hit.id, 'lab');
      } else {
        alert(`${hit.name} — Capacity: 60 seats. Status: Available with Smart Projector.`);
      }
    }
  }

  threeRenderer.domElement.addEventListener('click', onCanvasClick);

  // Animation Loop
  let reqId;
  function animate() {
    reqId = requestAnimationFrame(animate);
    if (threeControls) threeControls.update();
    threeRenderer.render(threeScene, threeCamera);
  }
  animate();

  window.addEventListener('resize', () => {
    if (!container) return;
    const w = container.clientWidth;
    const h = container.clientHeight;
    if (w && h && threeCamera && threeRenderer) {
      threeCamera.aspect = w / h;
      threeCamera.updateProjectionMatrix();
      threeRenderer.setSize(w, h);
    }
  });
}


// ------------------------------------------
// 6. DIGITAL TWIN (2.5D / 3D INTERACTIVE VISUALIZER)
// ------------------------------------------
let threeScene, threeCamera, threeRenderer, threeControls;
let digitalTwinMode = '3d'; // '3d' or 'grid'

function renderDigitalTwin() {
  if (!state.infraData) {
    loadInfraData();
    return `<div style="padding: 3rem; text-align: center; color: #94a3b8;">Loading Digital Twin Telemetry...</div>`;
  }

  const labs = state.infraData.labs || [];
  const classrooms = state.infraData.classrooms || [];

  return `
    <div style="display: flex; flex-direction: column; gap: 1.5rem;">
      <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 1rem;">
        <div>
          <h1 style="font-size: 1.75rem; font-weight: 800; color: #f8fafc; display: flex; align-items: center; gap: 0.5rem;">
            <i data-lucide="box" style="color: #3b82f6; width: 28px; height: 28px;"></i> Interactive Digital Twin — Block A
          </h1>
          <p style="color: #94a3b8; font-size: 0.875rem;">Real-time 3D spatial telemetry, equipment diagnostics, and environmental sensor monitoring.</p>
        </div>
        <div style="display: flex; align-items: center; gap: 0.75rem;">
          <div style="background: #1e293b; padding: 4px; border-radius: 8px; display: flex; gap: 4px; border: 1px solid #334155;">
            <button onclick="digitalTwinMode = '3d'; renderApp();" class="btn" style="padding: 0.35rem 0.75rem; font-size: 0.75rem; background: ${digitalTwinMode === '3d' ? '#2563eb' : 'transparent'}; color: ${digitalTwinMode === '3d' ? '#fff' : '#94a3b8'};">
              <i data-lucide="cuboid" style="width: 14px; height: 14px;"></i> 3D Orbit View
            </button>
            <button onclick="digitalTwinMode = 'grid'; renderApp();" class="btn" style="padding: 0.35rem 0.75rem; font-size: 0.75rem; background: ${digitalTwinMode === 'grid' ? '#2563eb' : 'transparent'}; color: ${digitalTwinMode === 'grid' ? '#fff' : '#94a3b8'};">
              <i data-lucide="grid" style="width: 14px; height: 14px;"></i> 2.5D Schematic
            </button>
          </div>
          <div style="display: flex; gap: 0.35rem;">
            <span class="badge badge-normal">● Normal</span>
            <span class="badge badge-warning">● Attention</span>
            <span class="badge badge-critical">● Fault</span>
          </div>
        </div>
      </div>

      ${digitalTwinMode === '3d' ? `
        <!-- 3D Three.js Interactive Viewport -->
        <div class="card" style="padding: 0; overflow: hidden; position: relative; height: 440px; border-color: rgba(59, 130, 246, 0.4);">
          <div id="threeCanvasContainer" style="width: 100%; height: 100%; cursor: grab;"></div>
          <div style="position: absolute; bottom: 1rem; left: 1rem; background: rgba(15, 23, 42, 0.85); backdrop-filter: blur(8px); padding: 0.6rem 1rem; border-radius: 8px; border: 1px solid #334155; font-size: 0.75rem; color: #94a3b8; display: flex; gap: 1rem; align-items: center;">
            <div><b style="color: #60a5fa;">Controls:</b> Left Click + Drag to Rotate • Scroll to Zoom • Right Click to Pan</div>
            <div>|</div>
            <div>Click any illuminated room box to inspect live diagnostics</div>
          </div>
        </div>
      ` : ''}

      <!-- Floor 1 Visualization -->
      <div>
        <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.75rem;">
          <i data-lucide="layers" style="width: 18px; height: 18px; color: #3b82f6;"></i>
          <h2 style="font-size: 1.15rem; font-weight: 700; color: #f8fafc;">Block A — Floor 1 (AI Labs & Core Classrooms)</h2>
        </div>

        <div class="twin-grid">
          ${labs.filter(l => l.floor === 1).map(l => `
            <div class="room-node status-${l.status}" onclick="openRoomDetail(${l.id}, 'lab')">
              <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 0.75rem;">
                <div style="font-weight: 700; font-size: 1.05rem; color: #f8fafc;">${l.name}</div>
                <span class="badge badge-${l.status === 'NORMAL' ? 'normal' : 'warning'}">${l.status}</span>
              </div>
              <div style="font-size: 0.8rem; color: #94a3b8; display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem;">
                <div>Occupancy: <b style="color: #f8fafc;">${l.current_occupancy} / ${l.capacity}</b></div>
                <div>Utilization: <b style="color: #f8fafc;">${l.utilization_percent}%</b></div>
                <div>Working PCs: <b style="color: #34d399;">${l.equipment_summary.working}</b></div>
                <div>Faulty PCs: <b style="color: ${l.equipment_summary.faulty > 0 ? '#f87171' : '#34d399'};">${l.equipment_summary.faulty}</b></div>
              </div>
              <div style="margin-top: 0.75rem; font-size: 0.75rem; color: #60a5fa; display: flex; align-items: center; gap: 0.25rem;">
                <i data-lucide="arrow-right" style="width: 14px; height: 14px;"></i> Click to inspect diagnostics
              </div>
            </div>
          `).join('')}

          ${classrooms.filter(c => c.floor === 1).slice(0, 2).map(c => `
            <div class="room-node status-${c.status}" onclick="openRoomDetail(${c.id}, 'classroom')">
              <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 0.75rem;">
                <div style="font-weight: 700; font-size: 1rem; color: #f8fafc;">${c.name}</div>
                <span class="badge badge-normal">AVAILABLE</span>
              </div>
              <div style="font-size: 0.8rem; color: #94a3b8;">
                <div>Capacity: <b style="color: #f8fafc;">${c.current_occupancy} / ${c.capacity}</b></div>
                <div style="margin-top: 0.25rem;">Amenities: Projector, AC, Wi-Fi</div>
              </div>
            </div>
          `).join('')}
        </div>
      </div>

      <!-- Floor 2 Visualization -->
      <div style="margin-top: 1rem;">
        <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.75rem;">
          <i data-lucide="layers" style="width: 18px; height: 18px; color: #3b82f6;"></i>
          <h2 style="font-size: 1.15rem; font-weight: 700; color: #f8fafc;">Block A — Floor 2 (ML Lab, DS Lab, Seminar Hall)</h2>
        </div>
        <div class="twin-grid">
          ${labs.filter(l => l.floor === 2).map(l => `
            <div class="room-node status-${l.status}" onclick="openRoomDetail(${l.id}, 'lab')">
              <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 0.75rem;">
                <div style="font-weight: 700; font-size: 1.05rem; color: #f8fafc;">${l.name}</div>
                <span class="badge badge-normal">${l.status}</span>
              </div>
              <div style="font-size: 0.8rem; color: #94a3b8; display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem;">
                <div>Occupancy: <b style="color: #f8fafc;">${l.current_occupancy} / ${l.capacity}</b></div>
                <div>Utilization: <b style="color: #f8fafc;">${l.utilization_percent}%</b></div>
                <div>Working PCs: <b style="color: #34d399;">${l.equipment_summary.working}</b></div>
                <div>Faulty PCs: <b style="color: #34d399;">${l.equipment_summary.faulty}</b></div>
              </div>
              <div style="margin-top: 0.75rem; font-size: 0.75rem; color: #60a5fa; display: flex; align-items: center; gap: 0.25rem;">
                <i data-lucide="arrow-right" style="width: 14px; height: 14px;"></i> Click to inspect diagnostics
              </div>
            </div>
          `).join('')}

          <div class="room-node status-NORMAL" style="border-color: #3b82f6;">
            <div style="font-weight: 700; font-size: 1rem; color: #f8fafc; margin-bottom: 0.5rem;">Seminar Hall A305</div>
            <div style="font-size: 0.8rem; color: #94a3b8;">
              <div>Capacity: <b style="color: #f8fafc;">120 seats</b></div>
              <div>Smart Podium, Dual 4K Projectors, Surround Audio</div>
            </div>
          </div>
        </div>
      </div>

      <!-- Selected Room Detail Drawer / Modal -->
      ${state.selectedRoom ? renderRoomDrawer() : ''}
    </div>
  `;
}

async function loadInfraData() {
  state.infraData = await api('/infrastructure');
  renderApp();
}

async function openRoomDetail(id, type) {
  if (type === 'lab') {
    state.selectedRoom = await api(`/infrastructure/labs/${id}`);
    renderApp();
  }
}

function renderRoomDrawer() {
  const r = state.selectedRoom;
  return `
    <div style="position: fixed; inset: 0; background: rgba(0,0,0,0.7); backdrop-filter: blur(4px); display: flex; justify-content: flex-end; z-index: 50;">
      <div class="glass-panel" style="width: 100%; max-width: 500px; height: 100%; border-radius: 0; padding: 2rem; overflow-y: auto; display: flex; flex-direction: column; gap: 1.5rem;">
        <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #334155; padding-bottom: 1rem;">
          <div>
            <h2 style="font-size: 1.35rem; font-weight: 800; color: #f8fafc;">${r.name}</h2>
            <div style="font-size: 0.8rem; color: #94a3b8;">Block A • Floor ${r.floor} • Capacity: ${r.capacity}</div>
          </div>
          <button onclick="state.selectedRoom = null; renderApp();" style="background: #1e293b; border: 1px solid #334155; color: #94a3b8; width: 32px; height: 32px; border-radius: 8px; cursor: pointer;">✕</button>
        </div>

        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem;">
          <div class="card">
            <div style="font-size: 0.75rem; color: #94a3b8;">Occupancy</div>
            <div style="font-size: 1.35rem; font-weight: 800; color: #f8fafc;">${r.current_occupancy} <span style="font-size: 0.85rem; font-weight: 500; color: #94a3b8;">/ ${r.capacity}</span></div>
          </div>
          <div class="card">
            <div style="font-size: 0.75rem; color: #94a3b8;">Utilization</div>
            <div style="font-size: 1.35rem; font-weight: 800; color: #38bdf8;">${r.utilization_percent}%</div>
          </div>
        </div>

        <!-- Equipment Breakdown Table -->
        <div>
          <h3 style="font-size: 0.95rem; font-weight: 700; color: #f8fafc; margin-bottom: 0.75rem;">Equipment Inventory & Health</h3>
          <div style="display: flex; flex-direction: column; gap: 0.5rem;">
            ${r.equipment.map(e => `
              <div style="background: #1e293b; border: 1px solid #334155; border-radius: 8px; padding: 0.75rem; display: flex; justify-content: space-between; align-items: center;">
                <div>
                  <div style="font-weight: 600; font-size: 0.85rem; color: #f8fafc;">${e.name}</div>
                  <div style="font-size: 0.75rem; color: #94a3b8;">Total: ${e.total} | Working: <b style="color: #34d399;">${e.working}</b> | Faulty: <b style="color: ${e.faulty > 0 ? '#f87171' : '#34d399'};">${e.faulty}</b></div>
                </div>
                <span class="badge badge-${e.status === 'NORMAL' ? 'normal' : 'warning'}">${e.status}</span>
              </div>
            `).join('')}
          </div>
        </div>

        <!-- Maintenance Schedule -->
        <div>
          <h3 style="font-size: 0.95rem; font-weight: 700; color: #f8fafc; margin-bottom: 0.75rem;">Maintenance & Actions</h3>
          <div class="card">
            <div style="font-size: 0.8rem; color: #cbd5e1; margin-bottom: 0.5rem;">Last Maintenance: <b style="color: #f8fafc;">${r.last_maintenance}</b></div>
            <div style="font-size: 0.8rem; color: #cbd5e1; margin-bottom: 1rem;">Next Maintenance: <b style="color: #fbbf24;">${r.next_maintenance}</b></div>
            <button class="btn btn-primary" style="width: 100%; font-size: 0.85rem;" onclick="alert('Priority Maintenance Ticket scheduled for ' + '${r.name}'); state.selectedRoom = null; renderApp();">
              Schedule Emergency Maintenance Ticket
            </button>
          </div>
        </div>
      </div>
    </div>
  `;
}

// ------------------------------------------
// 7. STUDENT INTELLIGENCE & RISK ENGINE VIEW
// ------------------------------------------
function renderStudentIntelligence() {
  if (state.studentsData.length === 0) {
    loadStudents();
    return `<div style="padding: 3rem; text-align: center; color: #94a3b8;">Loading Student Intelligence Data...</div>`;
  }

  let filtered = state.studentsData;
  if (state.activeFilter !== 'all') {
    filtered = filtered.filter(s => s.risk_level.toLowerCase() === state.activeFilter);
  }
  if (state.searchQuery) {
    const q = state.searchQuery.toLowerCase();
    filtered = filtered.filter(s => s.name.toLowerCase().includes(q) || s.roll_number.toLowerCase().includes(q));
  }

  return `
    <div style="display: flex; flex-direction: column; gap: 1.5rem;">
      <div style="display: flex; justify-content: space-between; align-items: center;">
        <div>
          <h1 style="font-size: 1.75rem; font-weight: 800; color: #f8fafc;">Student Intelligence & Risk Analytics</h1>
          <p style="color: #94a3b8; font-size: 0.875rem;">Real-time multi-factor risk estimation, attendance telemetry, and academic profiling.</p>
        </div>
        <div style="display: flex; gap: 0.5rem;">
          <button onclick="state.activeFilter = 'all'; renderApp();" class="btn ${state.activeFilter === 'all' ? 'btn-primary' : 'btn-secondary'}">All</button>
          <button onclick="state.activeFilter = 'high'; renderApp();" class="btn ${state.activeFilter === 'high' ? 'btn-danger' : 'btn-secondary'}">High Risk (12)</button>
          <button onclick="state.activeFilter = 'medium'; renderApp();" class="btn ${state.activeFilter === 'medium' ? 'btn-secondary' : 'btn-secondary'}">Medium Risk</button>
          <button onclick="state.activeFilter = 'low'; renderApp();" class="btn ${state.activeFilter === 'low' ? 'btn-secondary' : 'btn-secondary'}">Low Risk</button>
        </div>
      </div>

      <!-- Search Input -->
      <div style="display: flex; gap: 1rem; align-items: center;">
        <div style="position: relative; flex: 1;">
          <input type="text" placeholder="Search by student name or roll number (e.g. Rahul Kumar, 22A61A6701)..." value="${state.searchQuery}" oninput="state.searchQuery = this.value; renderApp();" style="width: 100%; background: #111827; border: 1px solid #334155; padding: 0.75rem 1rem; border-radius: 8px; color: white;" />
        </div>
      </div>

      <!-- Students Table -->
      <div class="card" style="padding: 0; overflow-x: auto;">
        <table style="width: 100%; border-collapse: collapse; font-size: 0.875rem; text-align: left;">
          <thead>
            <tr style="border-bottom: 1px solid #334155; color: #94a3b8; background: #0f172a;">
              <th style="padding: 0.85rem 1rem;">Student</th>
              <th style="padding: 0.85rem 1rem;">Roll No</th>
              <th style="padding: 0.85rem 1rem;">Year / Sec</th>
              <th style="padding: 0.85rem 1rem;">Attendance</th>
              <th style="padding: 0.85rem 1rem;">CGPA</th>
              <th style="padding: 0.85rem 1rem;">Internal Marks</th>
              <th style="padding: 0.85rem 1rem;">Risk Score</th>
              <th style="padding: 0.85rem 1rem;">Risk Level</th>
              <th style="padding: 0.85rem 1rem;">Action</th>
            </tr>
          </thead>
          <tbody>
            ${filtered.slice(0, 30).map(s => `
              <tr style="border-bottom: 1px solid #1e293b; cursor: pointer;" onclick="openStudentDetail(${s.id})" onmouseover="this.style.background='#1e293b'" onmouseout="this.style.background='transparent'">
                <td style="padding: 0.85rem 1rem; font-weight: 600; color: #f8fafc;">${s.name}</td>
                <td style="padding: 0.85rem 1rem; font-family: monospace; color: #60a5fa;">${s.roll_number}</td>
                <td style="padding: 0.85rem 1rem; color: #cbd5e1;">Year ${s.year} • Sec ${s.section}</td>
                <td style="padding: 0.85rem 1rem; color: ${s.attendance < 75 ? '#f87171' : '#34d399'}; font-weight: 600;">${s.attendance}%</td>
                <td style="padding: 0.85rem 1rem; font-weight: 600;">${s.cgpa}</td>
                <td style="padding: 0.85rem 1rem;">${s.internal_marks}%</td>
                <td style="padding: 0.85rem 1rem; font-weight: 700; color: ${s.risk_score >= 70 ? '#f87171' : s.risk_score >= 40 ? '#fbbf24' : '#34d399'};">${s.risk_score} / 100</td>
                <td style="padding: 0.85rem 1rem;">
                  <span class="badge badge-${s.risk_level.toLowerCase()}">${s.risk_level}</span>
                </td>
                <td style="padding: 0.85rem 1rem;">
                  <button class="btn btn-secondary" style="padding: 0.35rem 0.65rem; font-size: 0.75rem;">Inspect</button>
                </td>
              </tr>
            `).join('')}
          </tbody>
        </table>
      </div>
    </div>
  `;
}

async function loadStudents() {
  const res = await api('/students?limit=100');
  state.studentsData = res.students || [];
  renderApp();
}

async function openStudentDetail(id) {
  state.selectedStudent = await api(`/students/${id}`);
  renderApp();
}

// ------------------------------------------
// 8. STUDENT DETAIL & RISK FACTOR VIEW
// ------------------------------------------
function renderStudentDetail() {
  const s = state.selectedStudent;
  const r = s.risk;

  return `
    <div style="display: flex; flex-direction: column; gap: 1.5rem;">
      <button onclick="state.selectedStudent = null; renderApp();" class="btn btn-secondary" style="align-self: flex-start;">
        <i data-lucide="arrow-left" style="width: 16px; height: 16px;"></i> Back to Students List
      </button>

      <div class="card" style="display: flex; justify-content: space-between; align-items: center; background: linear-gradient(135deg, #1e293b, #111827); border-color: rgba(59, 130, 246, 0.3);">
        <div>
          <h1 style="font-size: 1.6rem; font-weight: 800; color: #f8fafc;">${s.name}</h1>
          <div style="font-size: 0.85rem; color: #94a3b8; margin-top: 0.25rem;">
            Roll: <b style="color: #60a5fa; font-family: monospace;">${s.roll_number}</b> • ${s.department} • Year ${s.year}, Section ${s.section}
          </div>
        </div>
        <div style="text-align: right;">
          <div style="font-size: 0.75rem; color: #94a3b8; font-weight: 700; text-transform: uppercase;">Risk Classification</div>
          <div style="font-size: 1.75rem; font-weight: 800; color: ${r.risk_score >= 70 ? '#ef4444' : '#34d399'};">${r.risk_score} <span style="font-size: 0.85rem; color: #94a3b8;">/ 100</span></div>
          <span class="badge badge-${r.risk_level.toLowerCase()}">${r.risk_level} RISK</span>
        </div>
      </div>

      <!-- Risk Factors & Explanations -->
      <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem;">
        <div class="card">
          <h3 style="font-size: 1.05rem; font-weight: 700; color: #f8fafc; margin-bottom: 1rem;">Why is this student at risk? (Data-Driven Factors)</h3>
          <div style="display: flex; flex-direction: column; gap: 0.75rem;">
            ${r.factors.map(f => `
              <div style="background: rgba(239, 68, 68, 0.08); border: 1px solid rgba(239, 68, 68, 0.2); border-radius: 8px; padding: 0.75rem; display: flex; justify-content: space-between; align-items: center;">
                <div style="font-weight: 600; font-size: 0.85rem; color: #f87171;">${f.factor}</div>
                <div style="font-weight: 800; color: #f87171;">${f.value}</div>
              </div>
            `).join('')}
          </div>
          <p style="font-size: 0.8rem; color: #94a3b8; margin-top: 1rem; line-height: 1.5;">${r.explanation}</p>
        </div>

        <div class="card">
          <h3 style="font-size: 1.05rem; font-weight: 700; color: #f8fafc; margin-bottom: 1rem;">Recommended Interventions</h3>
          <div style="display: flex; flex-direction: column; gap: 0.75rem;">
            ${r.actions.map((act, idx) => `
              <div style="background: #1e293b; border: 1px solid #334155; border-radius: 8px; padding: 0.75rem; display: flex; align-items: center; gap: 0.75rem;">
                <span style="width: 24px; height: 24px; border-radius: 50%; background: #3b82f6; color: white; display: flex; align-items: center; justify-content: center; font-size: 0.75rem; font-weight: 700;">${idx + 1}</span>
                <span style="font-size: 0.85rem; color: #f1f5f9; font-weight: 500;">${act}</span>
              </div>
            `).join('')}
          </div>
        </div>
      </div>
    </div>
  `;
}

// ------------------------------------------
// 9. FACULTY ANALYTICS VIEW
// ------------------------------------------
function renderFacultyAnalytics() {
  if (state.facultyData.length === 0) {
    loadFaculty();
    return `<div style="padding: 3rem; text-align: center; color: #94a3b8;">Loading Faculty Workload Telemetry...</div>`;
  }

  return `
    <div style="display: flex; flex-direction: column; gap: 1.5rem;">
      <div>
        <h1 style="font-size: 1.75rem; font-weight: 800; color: #f8fafc;">Faculty Workload & Teaching Analytics</h1>
        <p style="color: #94a3b8; font-size: 0.875rem;">Workload index calculations, teaching hour distributions, and assigned courses.</p>
      </div>

      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 1.25rem;">
        ${state.facultyData.map(f => `
          <div class="card">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 0.75rem;">
              <div>
                <div style="font-weight: 700; font-size: 1rem; color: #f8fafc;">${f.name}</div>
                <div style="font-size: 0.75rem; color: #60a5fa; font-weight: 600;">${f.designation}</div>
              </div>
              <span class="badge badge-${f.workload_status === 'HIGH' ? 'critical' : 'normal'}">${f.workload_status} WORKLOAD</span>
            </div>

            <div style="font-size: 0.8rem; color: #94a3b8; margin-bottom: 1rem;">
              <div>Specialization: <b style="color: #cbd5e1;">${f.specialization || 'N/A'}</b></div>
              <div>Classes / Week: <b style="color: #f8fafc;">${f.classes_per_week}</b></div>
              <div>Experience: <b style="color: #f8fafc;">${f.experience_years} years</b></div>
            </div>

            <div>
              <div style="display: flex; justify-content: space-between; font-size: 0.75rem; margin-bottom: 0.25rem;">
                <span>Workload Index</span>
                <span style="font-weight: 700; color: ${f.workload_index > 85 ? '#f87171' : '#34d399'};">${f.workload_index}%</span>
              </div>
              <div style="width: 100%; height: 6px; background: #334155; border-radius: 4px; overflow: hidden;">
                <div style="width: ${f.workload_index}%; height: 100%; background: ${f.workload_index > 85 ? '#ef4444' : '#3b82f6'};"></div>
              </div>
            </div>
          </div>
        `).join('')}
      </div>
    </div>
  `;
}

async function loadFaculty() {
  state.facultyData = await api('/faculty') || [];
  renderApp();
}

// ------------------------------------------
// 10. INFRASTRUCTURE DASHBOARD
// ------------------------------------------
function renderInfrastructure() {
  return renderDigitalTwin();
}

// ------------------------------------------
// 11. AI INSIGHTS ENGINE
// ------------------------------------------
function renderAIInsights() {
  if (state.insightsData.length === 0) {
    loadInsights();
    return `<div style="padding: 3rem; text-align: center; color: #94a3b8;">Loading AI Insights Engine...</div>`;
  }

  return `
    <div style="display: flex; flex-direction: column; gap: 1.5rem;">
      <div>
        <h1 style="font-size: 1.75rem; font-weight: 800; color: #f8fafc;">AI Insights & Diagnostic Telemetry</h1>
        <p style="color: #94a3b8; font-size: 0.875rem;">Autonomous anomaly detection, trend predictions, and prescriptive actions.</p>
      </div>

      <div style="display: flex; flex-direction: column; gap: 1rem;">
        ${state.insightsData.map(i => `
          <div class="card" style="border-left: 4px solid ${i.severity === 'CRITICAL' ? '#ef4444' : i.severity === 'WARNING' ? '#f59e0b' : '#3b82f6'};">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
              <h3 style="font-size: 1.05rem; font-weight: 700; color: #f8fafc;">${i.title}</h3>
              <span class="badge badge-${i.severity.toLowerCase()}">${i.severity}</span>
            </div>
            <p style="font-size: 0.875rem; color: #cbd5e1; margin-bottom: 0.75rem;">${i.description}</p>
            <div style="background: #1e293b; padding: 0.75rem; border-radius: 8px; font-size: 0.8rem; display: flex; flex-direction: column; gap: 0.35rem;">
              <div><b>Evidence:</b> <span style="color: #94a3b8;">${i.evidence}</span></div>
              <div><b>AI Prediction:</b> <span style="color: #fbbf24;">${i.prediction}</span></div>
              <div><b>Recommended Action:</b> <span style="color: #38bdf8;">${i.recommendation}</span></div>
            </div>
          </div>
        `).join('')}
      </div>
    </div>
  `;
}

async function loadInsights() {
  state.insightsData = await api('/ai/insights') || [];
  renderApp();
}

// ------------------------------------------
// 12. TWINAI ASSISTANT (CHATBOT WITH HOD-ONLY LOOKUPS)
// ------------------------------------------
function renderTwinAI() {
  const isHOD = state.user.role === 'HOD';

  const suggestedPrompts = isHOD ? [
    "What is Rahul Kumar's LinkedIn URL?",
    "Show Rahul Kumar's professional profile",
    "Which students are at high risk?",
    "Which labs need attention?",
    "What are the biggest problems in my department?",
    "What should we do?"
  ] : [
    "What is our department health score?",
    "Which labs need attention?",
    "What are the upcoming events?",
    "Explain the health calculation"
  ];

  return `
    <div style="display: flex; flex-direction: column; height: calc(100vh - 120px); gap: 1rem;">
      <div style="display: flex; justify-content: space-between; align-items: center;">
        <div>
          <h1 style="font-size: 1.5rem; font-weight: 800; color: #f8fafc; display: flex; align-items: center; gap: 0.5rem;">
            <i data-lucide="bot" style="color: #38bdf8; width: 26px; height: 26px;"></i> TwinAI — Department Intelligence Assistant
          </h1>
          <p style="color: #94a3b8; font-size: 0.8rem;">Real-time departmental query answering, risk diagnostic queries, and HOD intelligence.</p>
        </div>
      </div>

      <!-- Suggested Prompt Pills -->
      <div style="display: flex; gap: 0.5rem; flex-wrap: wrap;">
        ${suggestedPrompts.map(p => `
          <button onclick="sendChatMessage('${p.replace(/'/g, "\\'")}')" class="btn btn-secondary" style="font-size: 0.75rem; padding: 0.4rem 0.75rem; border-radius: 20px;">
            ${p}
          </button>
        `).join('')}
      </div>

      <!-- Messages Container -->
      <div id="chatMessages" class="card" style="flex: 1; overflow-y: auto; display: flex; flex-direction: column; gap: 1rem; padding: 1.25rem;">
        <div class="chat-bubble-ai">
          👋 Hello <b>${state.user.full_name}</b>! I am <b>TwinAI</b>, the digital intelligence assistant for the CSE (AI & ML) Department at Vaagdevi College of Engineering. Ask me anything about department health, high-risk students, labs, faculty workload, or predictions!
        </div>

        ${state.chatHistory.map(m => `
          <div class="${m.role === 'user' ? 'chat-bubble-user' : 'chat-bubble-ai'}">
            ${m.content.replace(/\n/g, '<br/>').replace(/\*\*(.*?)\*\*/g, '<b>$1</b>')}
          </div>
        `).join('')}

        ${state.chatLoading ? `
          <div class="chat-bubble-ai" style="display: flex; align-items: center; gap: 0.5rem;">
            <i data-lucide="loader-2" class="animate-spin" style="width: 16px; height: 16px; color: #38bdf8;"></i> TwinAI is analyzing department telemetry...
          </div>
        ` : ''}
      </div>

      <!-- Input Box -->
      <form onsubmit="event.preventDefault(); const inp = document.getElementById('chatInput'); if(inp.value.trim()){ sendChatMessage(inp.value); inp.value=''; }" style="display: flex; gap: 0.75rem;">
        <input id="chatInput" type="text" placeholder="Ask TwinAI anything (e.g. 'What is Rahul Kumar's LinkedIn URL?')..." style="flex: 1; background: #111827; border: 1px solid #334155; padding: 0.75rem 1rem; border-radius: 8px; color: white;" />
        <button type="submit" class="btn btn-primary" style="padding: 0.75rem 1.5rem;">
          <i data-lucide="send" style="width: 16px; height: 16px;"></i> Send
        </button>
      </form>
    </div>
  `;
}

async function sendChatMessage(msg) {
  state.chatHistory.push({ role: 'user', content: msg });
  state.chatLoading = true;
  renderApp();

  try {
    const res = await api('/ai/chat', {
      method: 'POST',
      body: JSON.stringify({ message: msg })
    });
    state.chatHistory.push({ role: 'assistant', content: res.response });
  } catch (err) {
    state.chatHistory.push({ role: 'assistant', content: 'TwinAI is temporarily unavailable. Please retry.' });
  } finally {
    state.chatLoading = false;
    renderApp();
    setTimeout(() => {
      const el = document.getElementById('chatMessages');
      if (el) el.scrollTop = el.scrollHeight;
    }, 100);
  }
}

// ------------------------------------------
// 13. PROFESSIONAL PROFILE VIEW & EDITING
// ------------------------------------------
function renderMyProfile() {
  if (!state.profileData) {
    loadProfile();
    return `<div style="padding: 3rem; text-align: center; color: #94a3b8;">Loading Professional Profile...</div>`;
  }

  const p = state.profileData;
  const inst = p.institution_data || {};

  return `
    <div style="display: flex; flex-direction: column; gap: 1.5rem; max-width: 1000px; margin: 0 auto;">
      <!-- Profile Header Card -->
      <div class="card" style="background: linear-gradient(135deg, #1e293b, #111827); border-color: rgba(59, 130, 246, 0.4); padding: 2rem;">
        <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 1.5rem;">
          <div style="display: flex; gap: 1.5rem; align-items: center;">
            <div style="width: 80px; height: 80px; border-radius: 50%; background: linear-gradient(135deg, #3b82f6, #1d4ed8); display: flex; align-items: center; justify-content: center; font-size: 2rem; font-weight: 800; color: white; box-shadow: 0 4px 16px rgba(37,99,235,0.4);">
              ${p.full_name.charAt(0)}
            </div>
            <div>
              <h1 style="font-size: 1.6rem; font-weight: 800; color: #f8fafc;">${p.full_name}</h1>
              <div style="font-size: 0.9rem; color: #60a5fa; font-weight: 600;">
                ${inst.roll_number ? `Roll: ${inst.roll_number} • CSE (AI & ML) • Year ${inst.year}` : `${inst.designation || p.role} • CSE (AI & ML)`}
              </div>
              <div style="font-size: 0.8rem; color: #94a3b8; margin-top: 0.25rem;">Vaagdevi College of Engineering</div>
            </div>
          </div>
          <button onclick="state.showEditProfileModal = true; renderApp();" class="btn btn-primary">
            <i data-lucide="edit-3" style="width: 16px; height: 16px;"></i> Edit Profile
          </button>
        </div>
      </div>

      <!-- About Section -->
      <div class="card">
        <h3 style="font-size: 1rem; font-weight: 700; color: #f8fafc; margin-bottom: 0.5rem;">About</h3>
        <p style="font-size: 0.875rem; color: #cbd5e1; line-height: 1.6;">${p.bio || 'No bio added yet.'}</p>
      </div>

      <!-- Skills Section -->
      <div class="card">
        <h3 style="font-size: 1rem; font-weight: 700; color: #f8fafc; margin-bottom: 0.75rem;">Skills & Competencies</h3>
        <div style="display: flex; gap: 0.5rem; flex-wrap: wrap;">
          ${(p.skills || []).map(s => `
            <span style="background: rgba(59, 130, 246, 0.15); color: #60a5fa; border: 1px solid rgba(59, 130, 246, 0.3); padding: 0.35rem 0.75rem; border-radius: 20px; font-size: 0.8rem; font-weight: 600;">${s.skill_name}</span>
          `).join('')}
        </div>
      </div>

      <!-- Professional Links -->
      <div class="card">
        <h3 style="font-size: 1rem; font-weight: 700; color: #f8fafc; margin-bottom: 0.75rem;">Professional Links</h3>
        <div style="display: flex; gap: 1rem; flex-wrap: wrap;">
          ${(p.links || []).map(l => `
            <a href="${l.url}" target="_blank" class="btn btn-secondary" style="font-size: 0.8rem;">
              <i data-lucide="external-link" style="width: 14px; height: 14px;"></i> ${l.platform}: ${l.url}
            </a>
          `).join('')}
        </div>
      </div>

      <!-- Certificates Section -->
      <div class="card">
        <h3 style="font-size: 1rem; font-weight: 700; color: #f8fafc; margin-bottom: 1rem;">Certificates (${(p.certificates || []).length})</h3>
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 1rem;">
          ${(p.certificates || []).map(c => `
            <div style="background: #1e293b; border: 1px solid #334155; border-radius: 8px; padding: 1rem;">
              <div style="font-weight: 700; font-size: 0.9rem; color: #f8fafc;">${c.title}</div>
              <div style="font-size: 0.8rem; color: #94a3b8; margin: 0.25rem 0;">${c.issuer || 'Self Verified'}</div>
              <span class="badge badge-normal" style="font-size: 0.65rem;">Self Added</span>
            </div>
          `).join('')}
        </div>
      </div>

      <!-- Projects Section -->
      <div class="card">
        <h3 style="font-size: 1rem; font-weight: 700; color: #f8fafc; margin-bottom: 1rem;">Projects (${(p.projects || []).length})</h3>
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 1rem;">
          ${(p.projects || []).map(pr => `
            <div style="background: #1e293b; border: 1px solid #334155; border-radius: 8px; padding: 1rem;">
              <div style="font-weight: 700; font-size: 0.95rem; color: #f8fafc;">${pr.name}</div>
              <div style="font-size: 0.8rem; color: #cbd5e1; margin: 0.5rem 0;">${pr.description || ''}</div>
              <div style="font-size: 0.75rem; color: #60a5fa;">Tech: ${pr.technologies || ''}</div>
            </div>
          `).join('')}
        </div>
      </div>
    </div>
  `;
}

async function loadProfile() {
  state.profileData = await api('/profile');
  renderApp();
}

function renderEditProfileModal() {
  const p = state.profileData;
  return `
    <div style="position: fixed; inset: 0; background: rgba(0,0,0,0.8); backdrop-filter: blur(4px); display: flex; align-items: center; justify-content: center; z-index: 60; padding: 1rem;">
      <div class="glass-panel" style="width: 100%; max-width: 600px; padding: 2rem; max-height: 90vh; overflow-y: auto;">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.5rem;">
          <h2 style="font-size: 1.25rem; font-weight: 800; color: #f8fafc;">Edit Professional Profile</h2>
          <button onclick="state.showEditProfileModal = false; renderApp();" style="background: none; border: none; color: #94a3b8; font-size: 1.25rem; cursor: pointer;">✕</button>
        </div>

        <form onsubmit="event.preventDefault(); saveProfile();" style="display: flex; flex-direction: column; gap: 1rem;">
          <div>
            <label style="display: block; font-size: 0.8rem; font-weight: 600; color: #cbd5e1; margin-bottom: 0.35rem;">About / Bio</label>
            <textarea id="editBio" rows="3" style="width: 100%; background: #0f172a; border: 1px solid #334155; padding: 0.75rem; border-radius: 8px; color: white;">${p.bio || ''}</textarea>
          </div>

          <div>
            <label style="display: block; font-size: 0.8rem; font-weight: 600; color: #cbd5e1; margin-bottom: 0.35rem;">Add New Skill</label>
            <div style="display: flex; gap: 0.5rem;">
              <input id="newSkill" type="text" placeholder="e.g. PyTorch, MLOps..." style="flex: 1; background: #0f172a; border: 1px solid #334155; padding: 0.6rem; border-radius: 8px; color: white;" />
              <button type="button" onclick="addNewSkill()" class="btn btn-secondary">Add</button>
            </div>
          </div>

          <div>
            <label style="display: block; font-size: 0.8rem; font-weight: 600; color: #cbd5e1; margin-bottom: 0.35rem;">Add Professional Link</label>
            <div style="display: flex; gap: 0.5rem; margin-bottom: 0.5rem;">
              <select id="linkPlatform" style="background: #0f172a; border: 1px solid #334155; color: white; padding: 0.6rem; border-radius: 8px;">
                <option>LinkedIn</option>
                <option>GitHub</option>
                <option>Portfolio</option>
              </select>
              <input id="linkUrl" type="url" placeholder="https://..." style="flex: 1; background: #0f172a; border: 1px solid #334155; padding: 0.6rem; border-radius: 8px; color: white;" />
              <button type="button" onclick="addNewLink()" class="btn btn-secondary">Save Link</button>
            </div>
          </div>

          <div style="display: flex; justify-content: flex-end; gap: 0.75rem; margin-top: 1rem;">
            <button type="button" onclick="state.showEditProfileModal = false; renderApp();" class="btn btn-secondary">Cancel</button>
            <button type="submit" class="btn btn-primary">Save Changes</button>
          </div>
        </form>
      </div>
    </div>
  `;
}

async function saveProfile() {
  const bio = document.getElementById('editBio').value;
  await api('/profile', {
    method: 'PUT',
    body: JSON.stringify({ bio })
  });
  state.showEditProfileModal = false;
  state.profileData = null;
  loadProfile();
}

async function addNewSkill() {
  const inp = document.getElementById('newSkill');
  if (inp && inp.value.trim()) {
    await api('/profile/skills', {
      method: 'POST',
      body: JSON.stringify({ skill_name: inp.value.trim() })
    });
    inp.value = '';
    loadProfile();
  }
}

async function addNewLink() {
  const platform = document.getElementById('linkPlatform').value;
  const url = document.getElementById('linkUrl').value;
  if (url && url.trim()) {
    await api('/profile/links', {
      method: 'POST',
      body: JSON.stringify({ platform, url })
    });
    loadProfile();
  }
}

// ------------------------------------------
// 14. REPORTS GENERATOR
// ------------------------------------------
function renderReports() {
  return `
    <div style="display: flex; flex-direction: column; gap: 1.5rem;">
      <div style="display: flex; justify-content: space-between; align-items: center;">
        <div>
          <h1 style="font-size: 1.75rem; font-weight: 800; color: #f8fafc;">Department Digital Twin Report Generator</h1>
          <p style="color: #94a3b8; font-size: 0.875rem;">Generate official academic, infrastructure, and health audit reports ready for HOD & accreditation review.</p>
        </div>
        <button onclick="generateReport()" class="btn btn-primary">
          <i data-lucide="file-down" style="width: 16px; height: 16px;"></i> Generate Monthly Report
        </button>
      </div>

      <div id="reportPreview" class="card" style="padding: 2rem;">
        <div style="text-align: center; color: #94a3b8; padding: 2rem;">
          <i data-lucide="file-text" style="width: 48px; height: 48px; margin: 0 auto 1rem; color: #3b82f6;"></i>
          <p>Click "Generate Monthly Report" to produce an official audit summary.</p>
        </div>
      </div>
    </div>
  `;
}

async function generateReport() {
  const res = await api('/reports/generate', {
    method: 'POST',
    body: JSON.stringify({ report_type: 'monthly', academic_year: '2026–27' })
  });

  const preview = document.getElementById('reportPreview');
  if (preview && res) {
    preview.innerHTML = `
      <div style="border-bottom: 2px solid #334155; padding-bottom: 1.5rem; margin-bottom: 1.5rem;">
        <div style="display: flex; justify-content: space-between; align-items: flex-start;">
          <div style="display: flex; align-items: center; gap: 1rem;">
            <img src="college-logo.png" alt="Vaagdevi College Logo" style="width: 56px; height: 56px; object-fit: contain;" onerror="this.src='/college-logo.png'">
            <div>
              <h2 style="font-size: 1.4rem; font-weight: 800; color: #f8fafc;">${res.institution}</h2>
              <div style="font-size: 1rem; font-weight: 700; color: #60a5fa;">${res.department}</div>
              <div style="font-size: 0.8rem; color: #94a3b8;">${res.title} • Generated on ${res.generated_at}</div>
            </div>
          </div>
          <button onclick="window.print()" class="btn btn-secondary">Print / Save as PDF</button>
        </div>
      </div>

      <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 1rem; margin-bottom: 1.5rem;">
        <div class="card" style="background: #1e293b;">
          <div style="font-size: 0.75rem; color: #94a3b8;">Department Health</div>
          <div style="font-size: 1.75rem; font-weight: 800; color: #38bdf8;">${res.health_summary.overall_score}%</div>
        </div>
        <div class="card" style="background: #1e293b;">
          <div style="font-size: 0.75rem; color: #94a3b8;">Total Enrolled Students</div>
          <div style="font-size: 1.75rem; font-weight: 800; color: #f8fafc;">${res.academic_metrics.total_students}</div>
        </div>
        <div class="card" style="background: #1e293b;">
          <div style="font-size: 0.75rem; color: #94a3b8;">Average Attendance</div>
          <div style="font-size: 1.75rem; font-weight: 800; color: #f8fafc;">${res.academic_metrics.average_attendance}</div>
        </div>
      </div>

      <div>
        <h3 style="font-size: 1rem; font-weight: 700; color: #f8fafc; margin-bottom: 0.75rem;">Key Recommendations</h3>
        <div style="display: flex; flex-direction: column; gap: 0.5rem;">
          ${res.recommended_actions.map(r => `
            <div style="background: #1e293b; padding: 0.75rem; border-radius: 8px; font-size: 0.85rem;">
              <b>[${r.priority.toUpperCase()}] ${r.title}:</b> <span style="color: #94a3b8;">${r.description}</span>
            </div>
          `).join('')}
        </div>
      </div>
    `;
    lucide.createIcons();
  }
}

// ------------------------------------------
// 15. ALERTS VIEW
// ------------------------------------------
function renderAlerts() {
  return `
    <div style="display: flex; flex-direction: column; gap: 1.5rem;">
      <div style="display: flex; justify-content: space-between; align-items: center;">
        <div>
          <h1 style="font-size: 1.75rem; font-weight: 800; color: #f8fafc;">System Alerts & Notifications</h1>
          <p style="color: #94a3b8; font-size: 0.875rem;">Real-time automated department alerts and operational notifications.</p>
        </div>
      </div>

      <div style="display: flex; flex-direction: column; gap: 1rem;">
        <div class="card" style="border-left: 4px solid #ef4444;">
          <div style="display: flex; justify-content: space-between; margin-bottom: 0.25rem;">
            <b style="color: #f87171;">12 Students at High Risk</b>
            <span class="badge badge-critical">CRITICAL</span>
          </div>
          <p style="font-size: 0.85rem; color: #cbd5e1;">12 students have risk scores above 70. Immediate mentor intervention recommended.</p>
        </div>

        <div class="card" style="border-left: 4px solid #f59e0b;">
          <div style="display: flex; justify-content: space-between; margin-bottom: 0.25rem;">
            <b style="color: #fbbf24;">AI Lab 02 - Equipment Issues</b>
            <span class="badge badge-warning">WARNING</span>
          </div>
          <p style="font-size: 0.85rem; color: #cbd5e1;">4 computers and 1 GPU workstation faulty in AI Lab 02. 1 UPS needs replacement.</p>
        </div>

        <div class="card" style="border-left: 4px solid #f59e0b;">
          <div style="display: flex; justify-content: space-between; margin-bottom: 0.25rem;">
            <b style="color: #fbbf24;">Section B Attendance Declining</b>
            <span class="badge badge-warning">WARNING</span>
          </div>
          <p style="font-size: 0.85rem; color: #cbd5e1;">Average attendance in Section B has dropped from 84% to 76% over the last 2 weeks.</p>
        </div>
      </div>
    </div>
  `;
}

// ------------------------------------------
// 16. HEALTH SCORE EXPLANATION MODAL
// ------------------------------------------
function renderHealthModal() {
  return `
    <div style="position: fixed; inset: 0; background: rgba(0,0,0,0.8); backdrop-filter: blur(4px); display: flex; align-items: center; justify-content: center; z-index: 60; padding: 1.5rem;">
      <div class="glass-panel" style="width: 100%; max-width: 580px; padding: 2rem;">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.25rem;">
          <h2 style="font-size: 1.25rem; font-weight: 800; color: #f8fafc;">How is Department Health Calculated?</h2>
          <button onclick="state.showHealthModal = false; renderApp();" style="background: none; border: none; color: #94a3b8; font-size: 1.25rem; cursor: pointer;">✕</button>
        </div>

        <p style="font-size: 0.85rem; color: #cbd5e1; margin-bottom: 1.25rem; line-height: 1.5;">
          The Department Health Score is an automated weighted composite index computed directly from live academic, attendance, faculty, and infrastructure databases:
        </p>

        <div style="display: flex; flex-direction: column; gap: 0.65rem; margin-bottom: 1.5rem;">
          <div style="display: flex; justify-content: space-between; font-size: 0.85rem; background: #1e293b; padding: 0.6rem 0.85rem; border-radius: 6px;">
            <span>Academic Performance (CGPA & Marks)</span>
            <b style="color: #38bdf8;">25% Weight</b>
          </div>
          <div style="display: flex; justify-content: space-between; font-size: 0.85rem; background: #1e293b; padding: 0.6rem 0.85rem; border-radius: 6px;">
            <span>Student Attendance Patterns</span>
            <b style="color: #38bdf8;">20% Weight</b>
          </div>
          <div style="display: flex; justify-content: space-between; font-size: 0.85rem; background: #1e293b; padding: 0.6rem 0.85rem; border-radius: 6px;">
            <span>Faculty Workload Balance</span>
            <b style="color: #38bdf8;">15% Weight</b>
          </div>
          <div style="display: flex; justify-content: space-between; font-size: 0.85rem; background: #1e293b; padding: 0.6rem 0.85rem; border-radius: 6px;">
            <span>Infrastructure & Lab Health</span>
            <b style="color: #38bdf8;">15% Weight</b>
          </div>
          <div style="display: flex; justify-content: space-between; font-size: 0.85rem; background: #1e293b; padding: 0.6rem 0.85rem; border-radius: 6px;">
            <span>Placement & Career Outcomes</span>
            <b style="color: #38bdf8;">15% Weight</b>
          </div>
          <div style="display: flex; justify-content: space-between; font-size: 0.85rem; background: #1e293b; padding: 0.6rem 0.85rem; border-radius: 6px;">
            <span>Student Assignment Engagement</span>
            <b style="color: #38bdf8;">10% Weight</b>
          </div>
        </div>

        <button onclick="state.showHealthModal = false; renderApp();" class="btn btn-primary" style="width: 100%;">
          Got it
        </button>
      </div>
    </div>
  `;
}

// Initial App Boot
window.addEventListener('DOMContentLoaded', () => {
  renderApp();
});
