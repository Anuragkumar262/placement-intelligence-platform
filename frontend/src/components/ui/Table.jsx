import React from 'react';

export const Table = ({ children }) => (
  <div className="w-full overflow-x-auto border border-slate-200 rounded-lg shadow-sm bg-white">
    <table className="w-full text-sm text-left whitespace-nowrap">
      {children}
    </table>
  </div>
);

export const Thead = ({ children }) => (
  <thead className="text-xs text-slate-600 uppercase bg-slate-50 border-b border-slate-200">
    {children}
  </thead>
);

export const Tbody = ({ children }) => (
  <tbody className="divide-y divide-slate-100">
    {children}
  </tbody>
);

export const Tr = ({ children, className }) => (
  <tr className={`hover:bg-slate-50 transition-colors ${className || ''}`}>
    {children}
  </tr>
);

export const Th = ({ children, className }) => (
  <th scope="col" className={`px-6 py-3 font-semibold ${className || ''}`}>
    {children}
  </th>
);

export const Td = ({ children, className }) => (
  <td className={`px-6 py-4 text-slate-700 ${className || ''}`}>
    {children}
  </td>
);
