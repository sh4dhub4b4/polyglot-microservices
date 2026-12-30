import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '../../store/authStore';
import { GoogleIcon } from './GoogleIcon';

interface GoogleNavBarProps {
  activeTab?: 'stream' | 'classwork' | 'people' | 'grades';
  onTabChange?: (tab: 'stream' | 'classwork' | 'people' | 'grades') => void;
  showClassroomTabs?: boolean;
  breadcrumbs?: { label: string; href?: string }[];
}

export const GoogleNavBar: React.FC<GoogleNavBarProps> = ({
  activeTab = 'stream',
  onTabChange,
  showClassroomTabs = false,
  breadcrumbs,
}) => {
  const navigate = useNavigate();
  const { user, logout } = useAuthStore();
  const [showWaffle, setShowWaffle] = useState(false);
  const [showUserMenu, setShowUserMenu] = useState(false);

  return (
    <header className="sticky top-0 z-50 bg-slate-900 border-b border-slate-800 select-none">
      {/* Top Bar - Compact Academic 44px Height */}
      <div className="h-11 px-3 md:px-4 flex items-center justify-between gap-3">
        {/* Left: Hamburger & Brand */}
        <div className="flex items-center gap-2.5">
          <button
            onClick={() => navigate('/')}
            className="p-1 rounded text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
            title="Dashboard"
          >
            <GoogleIcon name="menu" className="w-4 h-4" />
          </button>

          <div
            onClick={() => navigate('/')}
            className="flex items-center gap-2 cursor-pointer group"
          >
            <div className="w-6 h-6 rounded bg-blue-700 flex items-center justify-center text-white shadow-sm">
              <GoogleIcon name="academic-cap" className="w-3.5 h-3.5 text-white" />
            </div>
            <div className="flex items-center gap-2">
              <span className="text-xs font-serif font-bold text-slate-100 tracking-tight flex items-center gap-1.5">
                Ace Classroom
                <span className="text-[9px] font-mono px-1 py-0.2 rounded bg-blue-900/60 text-blue-300 border border-blue-700">
                  Cloud 2.0
                </span>
              </span>
              <span className="hidden sm:inline text-[10px] text-slate-400 font-sans border-l border-slate-800 pl-2">
                MIT EECS · Academic Cloud
              </span>
            </div>
          </div>

          {/* Breadcrumbs if provided */}
          {breadcrumbs && breadcrumbs.length > 0 && (
            <div className="hidden lg:flex items-center gap-1.5 pl-3 border-l border-slate-800 text-[11px]">
              {breadcrumbs.map((b, idx) => (
                <React.Fragment key={idx}>
                  {idx > 0 && <span className="text-slate-600">/</span>}
                  {b.href ? (
                    <button
                      onClick={() => navigate(b.href!)}
                      className="text-slate-400 hover:text-white transition-colors"
                    >
                      {b.label}
                    </button>
                  ) : (
                    <span className="text-slate-300 font-medium truncate max-w-[200px]">{b.label}</span>
                  )}
                </React.Fragment>
              ))}
            </div>
          )}
        </div>

        {/* Center: Search Bar */}
        <div className="hidden md:flex items-center flex-1 max-w-sm mx-2">
          <div className="w-full flex items-center bg-slate-950/90 rounded px-2.5 py-1 border border-slate-800 focus-within:border-blue-600 transition-all">
            <GoogleIcon name="search" className="w-3 h-3 text-slate-500 mr-2 shrink-0" />
            <input
              type="text"
              placeholder="Search courses, modules, exams..."
              className="bg-transparent text-[11px] text-slate-200 placeholder-slate-500 outline-none w-full"
            />
          </div>
        </div>

        {/* Right Actions: Compute Status, Waffle Launcher, User Avatar */}
        <div className="flex items-center gap-1.5">
          {/* Compute Engine Live Status Chip */}
          <div className="hidden sm:flex items-center gap-1 px-2 py-0.5 rounded bg-emerald-950/50 border border-emerald-800/60 text-emerald-300 text-[10px] font-mono">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-400"></span>
            <span>Pods: 100% Ready</span>
          </div>

          {/* 9-Dot Waffle App Launcher */}
          <div className="relative">
            <button
              onClick={() => {
                setShowWaffle(!showWaffle);
                setShowUserMenu(false);
              }}
              className="p-1.5 rounded text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
              title="Google Workspace Apps / Ace Pillars"
            >
              <GoogleIcon name="waffle" className="w-4 h-4" />
            </button>

            {/* Waffle Dropdown */}
            {showWaffle && (
              <div className="absolute right-0 mt-1 w-72 bg-slate-900 border border-slate-700 rounded-lg p-3 shadow-xl z-50">
                <div className="flex items-center justify-between px-1 pb-1.5 mb-2 border-b border-slate-800">
                  <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400">
                    The 3 Core Pillars
                  </span>
                  <span className="text-[9px] font-mono text-blue-300 bg-blue-950 px-1.5 py-0.5 rounded border border-blue-800">
                    Academic Suite
                  </span>
                </div>

                <div className="grid grid-cols-3 gap-1.5 text-center text-xs">
                  {/* Pillar 1 */}
                  <button
                    onClick={() => {
                      navigate('/');
                      setShowWaffle(false);
                    }}
                    className="p-2 rounded-md hover:bg-slate-800 flex flex-col items-center gap-1 transition-all"
                  >
                    <div className="w-8 h-8 rounded bg-blue-950 border border-blue-800 text-blue-300 flex items-center justify-center">
                      <GoogleIcon name="academic-cap" className="w-4 h-4" />
                    </div>
                    <span className="font-medium text-slate-200 text-[11px]">Classroom</span>
                  </button>

                  {/* Pillar 2 */}
                  <button
                    onClick={() => {
                      navigate('/workspace');
                      setShowWaffle(false);
                    }}
                    className="p-2 rounded-md hover:bg-slate-800 flex flex-col items-center gap-1 transition-all"
                  >
                    <div className="w-8 h-8 rounded bg-emerald-950 border border-emerald-800 text-emerald-300 flex items-center justify-center">
                      <GoogleIcon name="code" className="w-4 h-4" />
                    </div>
                    <span className="font-medium text-slate-200 text-[11px]">Workspace</span>
                  </button>

                  {/* Pillar 3 */}
                  <button
                    onClick={() => {
                      navigate('/arena');
                      setShowWaffle(false);
                    }}
                    className="p-2 rounded-md hover:bg-slate-800 flex flex-col items-center gap-1 transition-all"
                  >
                    <div className="w-8 h-8 rounded bg-indigo-950 border border-indigo-800 text-indigo-300 flex items-center justify-center">
                      <GoogleIcon name="shield" className="w-4 h-4" />
                    </div>
                    <span className="font-medium text-slate-200 text-[11px]">Arena</span>
                  </button>
                </div>

                {/* Sub Features Quick Links */}
                <div className="pt-2 mt-2 border-t border-slate-800 space-y-0.5 text-left text-xs">
                  <button
                    onClick={() => {
                      navigate('/exams');
                      setShowWaffle(false);
                    }}
                    className="w-full flex items-center gap-2 px-2 py-1 rounded text-slate-300 hover:bg-slate-800 text-[11px]"
                  >
                    <GoogleIcon name="clipboard-check" className="w-3.5 h-3.5 text-blue-400" />
                    <span>Proctored Exam Center</span>
                  </button>
                  <button
                    onClick={() => {
                      navigate('/admin/monitoring');
                      setShowWaffle(false);
                    }}
                    className="w-full flex items-center gap-2 px-2 py-1 rounded text-slate-300 hover:bg-slate-800 text-[11px]"
                  >
                    <GoogleIcon name="cpu" className="w-3.5 h-3.5 text-amber-400" />
                    <span>HPC & Audit Observatory</span>
                  </button>
                </div>
              </div>
            )}
          </div>

          {/* User Profile Avatar Menu */}
          <div className="relative">
            <button
              onClick={() => {
                setShowUserMenu(!showUserMenu);
                setShowWaffle(false);
              }}
              className="w-6 h-6 rounded bg-slate-800 border border-slate-700 text-white flex items-center justify-center text-[10px] font-bold shadow-sm hover:border-blue-500 transition-all"
            >
              {user?.displayName?.charAt(0).toUpperCase() || 'U'}
            </button>

            {showUserMenu && (
              <div className="absolute right-0 mt-1 w-56 bg-slate-900 border border-slate-700 rounded-lg p-3 shadow-xl z-50">
                <div className="pb-2 border-b border-slate-800">
                  <div className="text-xs font-semibold text-slate-100 truncate">{user?.displayName || 'User'}</div>
                  <div className="text-[10px] text-slate-400 truncate font-mono">{user?.userId || 'Unknown'}</div>
                  <span className="inline-block mt-1 text-[9px] font-mono uppercase px-1.5 py-0.5 rounded bg-blue-950 text-blue-300 border border-blue-800">
                    Role: {user?.role || 'student'}
                  </span>
                </div>
                <div className="pt-1.5 space-y-0.5 text-xs">
                  {user?.role === 'admin' && (
                    <button
                      onClick={() => {
                        navigate('/admin');
                        setShowUserMenu(false);
                      }}
                      className="w-full text-left px-2 py-1 rounded hover:bg-slate-800 text-slate-200 text-[11px] transition-colors"
                    >
                      University Admin Console
                    </button>
                  )}
                  <button
                    onClick={() => {
                      logout();
                      navigate('/login');
                    }}
                    className="w-full text-left px-2 py-1 rounded hover:bg-rose-950/50 text-rose-300 text-[11px] transition-colors"
                  >
                    Sign Out
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Sub Bar: Google Classroom 4-Tab Navigation */}
      {showClassroomTabs && onTabChange && (
        <div className="px-4 border-t border-slate-800 flex items-center gap-4 overflow-x-auto text-xs font-medium">
          <button
            onClick={() => onTabChange('stream')}
            className={`py-2 px-1 border-b-2 flex items-center gap-1.5 transition-all text-xs ${
              activeTab === 'stream'
                ? 'border-blue-500 text-blue-400 font-semibold'
                : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            <GoogleIcon name="terminal" className="w-3.5 h-3.5" />
            <span>Stream</span>
          </button>
          <button
            onClick={() => onTabChange('classwork')}
            className={`py-2 px-1 border-b-2 flex items-center gap-1.5 transition-all text-xs ${
              activeTab === 'classwork'
                ? 'border-blue-500 text-blue-400 font-semibold'
                : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            <GoogleIcon name="folder" className="w-3.5 h-3.5" />
            <span>Classwork</span>
          </button>
          <button
            onClick={() => onTabChange('people')}
            className={`py-2 px-1 border-b-2 flex items-center gap-1.5 transition-all text-xs ${
              activeTab === 'people'
                ? 'border-blue-500 text-blue-400 font-semibold'
                : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            <GoogleIcon name="academic-cap" className="w-3.5 h-3.5" />
            <span>Roster</span>
          </button>
          <button
            onClick={() => onTabChange('grades')}
            className={`py-2 px-1 border-b-2 flex items-center gap-1.5 transition-all text-xs ${
              activeTab === 'grades'
                ? 'border-blue-500 text-blue-400 font-semibold'
                : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            <GoogleIcon name="clipboard-check" className="w-3.5 h-3.5" />
            <span>Gradebook</span>
          </button>
        </div>
      )}
    </header>
  );
};
