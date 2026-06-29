import React, { useState } from 'react';
import { Database, ChevronDown, ChevronRight, RefreshCw, Layers } from 'lucide-react';

interface ColumnInfo {
  name: string;
  type: string;
  primary_key: boolean;
  nullable: boolean;
}

interface SidebarProps {
  schema: Record<string, ColumnInfo[]>;
  loadingSchema: boolean;
  onRefreshSchema: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({
  schema,
  loadingSchema,
  onRefreshSchema,
}) => {
  const [expandedTables, setExpandedTables] = useState<Record<string, boolean>>({
    sales: true,
  });

  const toggleTable = (tableName: string) => {
    setExpandedTables((prev) => ({
      ...prev,
      [tableName]: !prev[tableName],
    }));
  };

  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <div className="logo-icon">EA</div>
        <span className="logo-text">Enterprise Agent</span>
      </div>

      <div className="sidebar-content">
        <div className="section-title" style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <span style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Database size={14} className="text-cyan-400" style={{ color: '#06b6d4' }} /> Schema Explorer
          </span>
          <button
            onClick={onRefreshSchema}
            disabled={loadingSchema}
            className="refresh-btn"
            style={{
              background: 'transparent',
              border: 'none',
              cursor: 'pointer',
              color: loadingSchema ? '#6b7280' : '#06b6d4',
              display: 'flex',
              alignItems: 'center',
            }}
            title="Refresh database connection and schema"
          >
            <RefreshCw size={12} className={loadingSchema ? 'spin-anim' : ''} style={{ animation: loadingSchema ? 'spin 1.5s linear infinite' : 'none' }} />
          </button>
        </div>

        {loadingSchema ? (
          <div style={{ fontStyle: 'italic', fontSize: '0.8rem', color: '#6b7280', padding: '10px 0' }}>
            Loading database schema...
          </div>
        ) : Object.keys(schema).length === 0 ? (
          <div style={{ fontSize: '0.8rem', color: '#ef4444', padding: '10px 0' }}>
            No connection to database.
          </div>
        ) : (
          <div className="schema-list">
            {Object.entries(schema).map(([tableName, columns]) => (
              <div key={tableName} className="table-item">
                <div className="table-header" onClick={() => toggleTable(tableName)}>
                  {expandedTables[tableName] ? <ChevronDown size={14} /> : <ChevronRight size={14} />}
                  <Layers size={14} style={{ color: expandedTables[tableName] ? '#06b6d4' : '#9ca3af' }} />
                  <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.85rem' }}>{tableName}</span>
                </div>
                
                {expandedTables[tableName] && (
                  <div className="table-columns">
                    {columns.map((col) => (
                      <div key={col.name} className="column-item">
                        <span style={{ fontWeight: col.primary_key ? 'bold' : 'normal', color: col.primary_key ? '#f59e0b' : '#d1d5db' }}>
                          {col.name} {col.primary_key && '*'}
                        </span>
                        <span className="column-type">{col.type.toLowerCase()}</span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </aside>
  );
};
