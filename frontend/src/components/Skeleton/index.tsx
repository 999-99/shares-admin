import './Skeleton.css';

interface KPISkeletonProps {
  count?: number;
}

export function KPISkeleton({ count = 5 }: KPISkeletonProps) {
  return (
    <div style={{ display: 'flex', gap: 16, flexWrap: 'wrap' }}>
      {Array.from({ length: count }).map((_, i) => (
        <div
          key={i}
          className="skeleton-card kpi-skeleton"
          style={{
            flex: '1 1 0',
            minWidth: 170,
            display: 'flex',
            alignItems: 'center',
            gap: 16,
          }}
        >
          <div className="skeleton skeleton-avatar" />
          <div style={{ flex: 1 }}>
            <div className="skeleton skeleton-text" style={{ width: '60%' }} />
            <div className="skeleton" style={{ height: 28, width: '80%' }} />
          </div>
        </div>
      ))}
    </div>
  );
}

interface TableSkeletonProps {
  columns?: number;
  rows?: number;
}

export function TableSkeleton({ columns = 6, rows = 5 }: TableSkeletonProps) {
  return (
    <div className="table-skeleton">
      {/* Header */}
      <div className="table-skeleton-header">
        {Array.from({ length: columns }).map((_, i) => (
          <div key={i} className="skeleton" style={{ height: 20, width: `${80 / columns}%` }} />
        ))}
      </div>
      {/* Rows */}
      {Array.from({ length: rows }).map((_, rowIndex) => (
        <div key={rowIndex} className="table-skeleton-row">
          {Array.from({ length: columns }).map((_, colIndex) => (
            <div
              key={colIndex}
              className="skeleton"
              style={{
                height: 16,
                width: `${70 + Math.random() * 30}%`,
                animationDelay: `${rowIndex * 50}ms`,
              }}
            />
          ))}
        </div>
      ))}
    </div>
  );
}

interface ChartSkeletonProps {
  height?: number;
  title?: boolean;
}

export function ChartSkeleton({ height = 320, title = true }: ChartSkeletonProps) {
  return (
    <div className="chart-skeleton-wrapper">
      {title && <div className="skeleton skeleton-title" style={{ marginBottom: 16 }} />}
      <div
        className="skeleton skeleton-chart"
        style={{ height, background: 'linear-gradient(180deg, #f8fafc 0%, #e2e8f0 100%)' }}
      >
        {/* Chart placeholder visual */}
        <svg width="100%" height="100%" preserveAspectRatio="none">
          <defs>
            <linearGradient id="chartGradient" x1="0%" y1="0%" x2="0%" y2="100%">
              <stop offset="0%" stopColor="#e2e8f0" stopOpacity="0.8" />
              <stop offset="100%" stopColor="#f1f5f9" stopOpacity="0.3" />
            </linearGradient>
          </defs>
          <rect x="0" y="0" width="100%" height="100%" fill="url(#chartGradient)" />
        </svg>
      </div>
    </div>
  );
}

interface CardSkeletonProps {
  count?: number;
  height?: number;
}

export function CardSkeleton({ count = 1, height = 200 }: CardSkeletonProps) {
  return (
    <>
      {Array.from({ length: count }).map((_, i) => (
        <div
          key={i}
          className="skeleton-card"
          style={{ height }}
        >
          <div className="skeleton skeleton-title" />
          <div className="skeleton skeleton-text" style={{ width: '90%' }} />
          <div className="skeleton skeleton-text" style={{ width: '75%' }} />
        </div>
      ))}
    </>
  );
}

interface DashboardSkeletonProps {
  kpiCount?: number;
}

export function DashboardSkeleton({ kpiCount = 5 }: DashboardSkeletonProps) {
  return (
    <div className="dashboard-skeleton">
      {/* Title */}
      <div className="skeleton" style={{ height: 28, width: 120, marginBottom: 24 }} />

      {/* KPI Cards */}
      <KPISkeleton count={kpiCount} />

      {/* Charts Row 1 */}
      <div style={{ display: 'flex', gap: 16, marginTop: 24 }}>
        <div style={{ flex: 1.4 }}>
          <ChartSkeleton height={340} />
        </div>
        <div style={{ flex: 1 }}>
          <ChartSkeleton height={340} />
        </div>
      </div>

      {/* Charts Row 2 */}
      <div style={{ display: 'flex', gap: 16, marginTop: 16 }}>
        <div style={{ flex: 1 }}>
          <ChartSkeleton height={320} />
        </div>
        <div style={{ flex: 1 }}>
          <ChartSkeleton height={320} />
        </div>
      </div>
    </div>
  );
}

export function ListPageSkeleton() {
  return (
    <div className="list-page-skeleton">
      {/* Title */}
      <div className="skeleton" style={{ height: 28, width: 100, marginBottom: 24 }} />

      {/* Filter Bar */}
      <div
        className="skeleton-card"
        style={{
          marginBottom: 16,
          display: 'flex',
          gap: 12,
          padding: '16px 20px',
        }}
      >
        <div className="skeleton" style={{ height: 32, width: 200 }} />
        <div className="skeleton" style={{ height: 32, width: 120 }} />
        <div className="skeleton" style={{ height: 32, width: 120 }} />
      </div>

      {/* Table */}
      <div className="skeleton-card" style={{ padding: 0, overflow: 'hidden' }}>
        <TableSkeleton columns={6} rows={8} />
      </div>
    </div>
  );
}
