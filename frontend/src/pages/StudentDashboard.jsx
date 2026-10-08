import React from 'react';
import { Outlet, NavLink } from 'react-router-dom';
import { cn } from '../lib/utils';

const StudentDashboard = () => {
  return (
    <div className="space-y-6">
      {/* Tab Navigation for Desktop (optional, as sidebar already has it, but good for sub-navigation if needed. Actually we'll just use the sidebar and let the Outlet take the full width) */}
      <Outlet />
    </div>
  );
};

export default StudentDashboard;
