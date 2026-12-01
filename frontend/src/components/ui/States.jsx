import React from 'react';
import { FileQuestion, AlertCircle } from 'lucide-react';

export const EmptyState = ({ 
  icon: Icon = FileQuestion, 
  title = "No data found", 
  description, 
  action 
}) => {
  const renderAction = () => {
    if (!action) return null;
    if (React.isValidElement(action)) {
      return action;
    }
    if (typeof action === 'object' && action.label) {
      return (
        <button
          type="button"
          onClick={action.onClick}
          className="px-4 py-2 bg-indigo-600 text-white rounded-lg text-sm font-medium hover:bg-indigo-700 transition-colors shadow-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:ring-offset-1"
        >
          {action.label}
        </button>
      );
    }
    return <div>{String(action)}</div>;
  };

  return (
    <div className="flex flex-col items-center justify-center p-12 text-center border-2 border-dashed border-slate-200 rounded-lg bg-slate-50">
      <div className="bg-white p-3 rounded-full shadow-sm mb-4">
        <Icon className="h-6 w-6 text-slate-400" />
      </div>
      <h3 className="text-sm font-semibold text-slate-900 mb-1">{title}</h3>
      {description && <p className="text-sm text-slate-500 max-w-sm mb-6">{description}</p>}
      {action && <div>{renderAction()}</div>}
    </div>
  );
};

export const ErrorState = ({ 
  title = "Something went wrong", 
  message, 
  onRetry 
}) => (
  <div className="flex flex-col items-center justify-center p-12 text-center rounded-lg bg-rose-50 border border-rose-100">
    <AlertCircle className="h-8 w-8 text-rose-500 mb-4" />
    <h3 className="text-sm font-semibold text-rose-900 mb-2">{title}</h3>
    {message && <p className="text-sm text-rose-700 max-w-md mb-6">{message}</p>}
    {onRetry && (
      <button 
        onClick={onRetry}
        className="px-4 py-2 bg-white text-rose-600 border border-rose-200 rounded-md shadow-sm text-sm font-medium hover:bg-rose-50 focus:outline-none focus:ring-2 focus:ring-rose-500 focus:ring-offset-1 transition-colors"
      >
        Try Again
      </button>
    )}
  </div>
);
